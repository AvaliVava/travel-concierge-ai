import "server-only";
import crypto from "node:crypto";
import { canonicalSecret } from "./config.server";
import type { TransactionContext } from "./transaction-store.server";

export class AuthHttpError extends Error {
  constructor(readonly status: number, readonly code: string) { super("Authentication request rejected."); }
}
export function authHeaders(requestId: string): Headers {
  return new Headers({ "Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff", "X-Request-ID": requestId });
}
export function responseId(): string { return crypto.randomUUID(); }
/** Explicit local Next.js bridge, not automatic Host/forwarded-header origin discovery.
 * Next 16.5.0 reconstructs loopback request.url with localhost even when bound to
 * 127.0.0.1. Only the observed representation and exact configured Host are allowed.
 * Origin/CSRF and route validation still run in the handler after this bridge.
 */
export function canonicalLocalNextRequest(request: Request, context: TransactionContext): Request {
  if (context.deploymentProfile !== "local-loopback-http") throw new AuthHttpError(400, "invalid_request");
  const configured = new URL(context.origin), received = new URL(request.url);
  if (configured.protocol !== "http:" || !["127.0.0.1", "[::1]"].includes(configured.hostname)
    || request.headers.get("host") !== configured.host || request.url.length > 8192 || received.hash
    || (received.origin !== context.origin && received.origin !== `http://localhost${configured.port ? ":" + configured.port : ""}`)) {
    throw new AuthHttpError(400, "invalid_request");
  }
  const trusted = new URL(context.origin); trusted.pathname = received.pathname; trusted.search = received.search;
  const init = { method: request.method, headers: request.headers, signal: request.signal,
    ...(request.body ? { body: request.body, duplex: "half" as const } : {}) };
  return new Request(trusted, init);
}
export function target(request: Request, context: TransactionContext, path: string): URL {
  if (request.url.length > 8192) throw new AuthHttpError(400, "invalid_request");
  const url = new URL(request.url);
  const host = request.headers.get("host");
  if (url.origin !== context.origin || url.pathname !== path || url.hash
    || (host !== null && host !== new URL(context.origin).host)) throw new AuthHttpError(400, "invalid_request");
  return url;
}
export function requireOrigin(request: Request, context: TransactionContext): void {
  const site = request.headers.get("sec-fetch-site");
  if (request.headers.get("origin") !== context.origin || (site !== null && site !== "same-origin")) {
    throw new AuthHttpError(403, "request_forbidden");
  }
}
export function cookie(request: Request, name: string): string | undefined {
  const raw = request.headers.get("cookie") ?? "";
  if (Buffer.byteLength(raw) > 8192) throw new AuthHttpError(400, "invalid_request");
  const values = raw.split(";").map((p) => p.trim()).filter((p) => p.split("=", 1)[0] === name);
  if (values.length > 1) throw new AuthHttpError(400, "invalid_request");
  if (!values.length) return undefined;
  const entry = values[0]!;
  if (!entry.startsWith(name + "=") || !entry.slice(name.length + 1)) throw new AuthHttpError(400, "invalid_request");
  return entry.slice(name.length + 1);
}
export async function form(request: Request, names: readonly string[]): Promise<URLSearchParams> {
  if (!/^application\/x-www-form-urlencoded(?:;\s*charset=utf-8)?$/i.test(request.headers.get("content-type") ?? "")) {
    throw new AuthHttpError(415, "unsupported_content_type");
  }
  const reader = request.body?.getReader(); const chunks: Uint8Array[] = []; let size = 0;
  try {
    if (reader) for (;;) {
      const { value, done } = await reader.read(); if (done) break;
      size += value.byteLength; if (size > 1024) { await reader.cancel(); throw new AuthHttpError(413, "request_too_large"); }
      chunks.push(value);
    }
  } finally { reader?.releaseLock(); }
  let text: string;
  try { text = new TextDecoder("utf-8", { fatal: true }).decode(Buffer.concat(chunks)); }
  catch { throw new AuthHttpError(400, "invalid_request"); }
  if (/%(?![0-9a-f]{2})/i.test(text)) throw new AuthHttpError(400, "invalid_request");
  const result = new URLSearchParams(text);
  for (const key of result.keys()) if (!names.includes(key) || result.getAll(key).length !== 1) throw new AuthHttpError(400, "invalid_request");
  return result;
}
export function callbackParameters(url: URL): URLSearchParams {
  if (url.search.length > 8192 || /%(?![0-9a-f]{2})/i.test(url.search)) throw new AuthHttpError(400, "invalid_callback");
  const p = url.searchParams;
  const allowed = ["state", "iss", "code", "error", "error_description", "error_uri", "session_state"];
  for (const key of p.keys()) if (!allowed.includes(key) || p.getAll(key).length !== 1) throw new AuthHttpError(400, "invalid_callback");
  for (const key of ["state", "iss"]) if (!p.get(key)) throw new AuthHttpError(400, "invalid_callback");
  if (p.has("code") === p.has("error") || !(p.get("code") ?? p.get("error"))) throw new AuthHttpError(400, "invalid_callback");
  if (p.has("code") && (p.has("error_description") || p.has("error_uri"))) throw new AuthHttpError(400, "invalid_callback");
  for (const [key, value] of p) if (!value || value.length > (key === "code" ? 2048 : 2048) || /[^\x20-\x7e]/.test(value)) throw new AuthHttpError(400, "invalid_callback");
  return p;
}
export function csrf(expected: string, received: unknown): void {
  const a = canonicalSecret(expected), b = canonicalSecret(received);
  if (!a || !b || !crypto.timingSafeEqual(a, b)) throw new AuthHttpError(403, "request_forbidden");
}
type CookieMetadata = Readonly<{ name: string; httpOnly: true; sameSite: "lax"; path: "/"; secure: boolean; maxAge: number; expires?: Date }>;
export function serializeCookie(value: string, policy: CookieMetadata): string {
  if (!/^[A-Za-z0-9_.-]*$/.test(value)) throw new AuthHttpError(500, "internal_error");
  return `${policy.name}=${value}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${policy.maxAge}`
    + (policy.secure ? "; Secure" : "") + (policy.expires ? `; Expires=${policy.expires.toUTCString()}` : "");
}
