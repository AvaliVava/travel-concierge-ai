import "server-only";
import crypto from "node:crypto";
import { createAuthConfiguration, exactRecord } from "./config.server";
import { createOidcConfiguration } from "./oidc-config.server";
import { createAuthRuntime, type AuthRuntime } from "./auth-runtime.server";
import { createAuthenticationHandlers } from "./auth-handlers.server";
import { AuthHttpError, authHeaders, canonicalLocalNextRequest, responseId } from "./auth-http.server";

export function localRouteConfiguration(raw: string) {
  if (Buffer.byteLength(raw) > 16384) throw new Error("Invalid local authentication profile.");
  const value: unknown = JSON.parse(raw);
  if (!exactRecord(value, ["profile", "origin", "issuer", "clientId", "clientSecret", "sessionKey", "metadata"])
    || value.profile !== "local-single-owner" || typeof value.origin !== "string") throw new Error("Invalid local authentication profile.");
  const origin = new URL(value.origin);
  if (origin.protocol !== "http:" || !["127.0.0.1", "[::1]"].includes(origin.hostname)) throw new Error("Invalid local authentication profile.");
  const protocol = createOidcConfiguration({ context: { origin: value.origin, issuer: value.issuer, clientId: value.clientId,
    redirectUri: value.origin + "/auth/callback", deploymentProfile: "local-loopback-http" }, metadata: value.metadata, clientSecret: value.clientSecret });
  const session = createAuthConfiguration({ origin: value.origin, issuer: value.issuer, clientId: value.clientId,
    deploymentProfile: "local-loopback-http", sessionKey: value.sessionKey, sessionLifetimeSeconds: 300, cookieValueMaxBytes: 3800 });
  return Object.freeze({ protocol, session });
}
type Configuration = ReturnType<typeof localRouteConfiguration>;
export type LocalOwnerFactory = (configuration: Configuration) => AuthRuntime;
function nativeOwner(configuration: Configuration): AuthRuntime {
  return createAuthRuntime({ ...configuration, monotonicClock: () => Math.floor(performance.now()), sessionClock: () => Math.floor(Date.now() / 1000),
    transport: (url, init) => fetch(url, { ...init, cache: "no-store" }) });
}
export function localRouteFailure(status: number, id = "unavailable"): Response {
  const headers = authHeaders(id); headers.set("Content-Type", "application/json");
  return new Response(JSON.stringify({ error: { code: status === 400 ? "invalid_request" : status === 404 ? "not_found" : "authentication_unavailable",
    message: "Authentication request could not be completed." }, request_id: id }), { status, headers });
}

/** Explicit local owner, not distributed storage. No configuration or I/O on import. */
export function createLocalRouteAdapter(readConfiguration: () => string | undefined, factory: LocalOwnerFactory = nativeOwner) {
  let runtime: AuthRuntime | undefined;
  let handlers: ReturnType<typeof createAuthenticationHandlers> | undefined;
  let fingerprint: Buffer | undefined;
  let poisoned = false;
  const pid = process.pid;
  return Object.freeze({
    async dispatch(request: Request, action: string): Promise<Response> {
      let id = "unavailable";
      try {
        id = responseId();
        if (!["login", "callback", "logout"].includes(action)) return localRouteFailure(404, id);
        if (poisoned || process.pid !== pid) return localRouteFailure(503, id);
        const raw = readConfiguration();
        if (typeof raw !== "string" || Buffer.byteLength(raw) > 16384) {
          if (runtime) { runtime.close(); poisoned = true; }
          return localRouteFailure(503, id);
        }
        const proposed = crypto.createHash("sha256").update(raw).digest();
        if (fingerprint && !crypto.timingSafeEqual(fingerprint, proposed)) {
          runtime?.close(); poisoned = true; return localRouteFailure(503, id);
        }
        if (!runtime) {
          const configuration = localRouteConfiguration(raw);
          const created = factory(configuration); runtime = created;
          if (Object.entries(configuration.protocol.context).some(([key, value]) => created.context[key as keyof typeof created.context] !== value)) {
            runtime.close(); poisoned = true; return localRouteFailure(503, id);
          }
          handlers = createAuthenticationHandlers(runtime); fingerprint = proposed;
        }
        const canonical = canonicalLocalNextRequest(request, runtime.context);
        const handler = action === "login" ? handlers!.login : action === "callback" ? handlers!.callback : handlers!.logout;
        return await handler(canonical);
      } catch (error) {
        if (error instanceof AuthHttpError) return localRouteFailure(error.status, id);
        // Never pass errors, requests, URLs, cookies or configuration to a logger.
        console.error("Local authentication adapter unavailable; request_id=" + id);
        return localRouteFailure(503, id);
      }
    },
    close() { poisoned = true; runtime?.close(); },
  });
}
