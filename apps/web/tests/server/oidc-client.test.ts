import { expect, it, vi } from "vitest";
import crypto from "node:crypto";
import { importJWK, jwtVerify } from "jose";
import { createOidcConfiguration, OidcConfigurationError } from "../../src/lib/auth/oidc-config.server";
import { createAuthenticationHandlers } from "../../src/lib/auth/auth-handlers.server";
import { callbackParameters } from "../../src/lib/auth/auth-http.server";
import { fixture, takeCookie, ISSUER, CLIENT, NOW, opaque, type Fixture } from "./fixtures/oidc-provider";
import { transactionDigest } from "../../src/lib/auth/transaction-store.server";

async function positive(f: Fixture) {
  const flow = await f.start(); const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(303); expect(response.headers.get("location")).toBe("/account");
  const value = takeCookie(response).split("=")[1]!;
  const session = await f.runtime.codec.open(value);
  expect(session.identity).toEqual({ issuer: ISSUER, subject: "synthetic-subject", clientId: CLIENT });
  expect(session.exp - session.iat).toBe(300);
  expect(Object.keys(session).sort()).toEqual(["csrf", "exp", "iat", "identity", "sid", "v"]);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  return response;
}
it("verifies a real code flow, signature, PKCE and identity-only JWE without retaining provider credentials", async () => {
  const f = await fixture(); const response = await positive(f);
  expect(f.tokenCalls()).toBe(1); expect(f.requests).toHaveLength(2);
  expect(f.requests[0]!.redirect).toBe("error"); expect(f.requests[0]!.headers.get("authorization")).toMatch(/^Basic /);
  expect(response.headers.get("set-cookie")).toContain("HttpOnly; SameSite=Lax");
  const serialized = JSON.stringify({ headers: [...response.headers], body: await response.text() });
  for (const forbidden of [f.secret, "synthetic-discard-only", "synthetic-discard-only-refresh", "code_verifier"]) expect(serialized.includes(forbidden)).toBe(false);
  const flow = await f.start();
  expect(flow.authorization.searchParams.get("scope")).toBe("openid");
  expect(flow.authorization.searchParams.get("response_type")).toBe("code");
  expect(flow.authorization.searchParams.get("code_challenge_method")).toBe("S256");
});

const claimCases: [string, Record<string, unknown>][] = [
  ["nonce", { nonce: opaque() }], ["issuer", { iss: "https://foreign.example.invalid" }],
  ["audience", { aud: "foreign" }], ["additional audience", { aud: [CLIENT, "foreign"] }],
  ["authorized party", { azp: "foreign" }], ["authorized-party type", { azp: 42 }],
  ["empty subject", { sub: "" }], ["subject type", { sub: 42 }], ["subject size", { sub: "s".repeat(256) }],
  ["expiry equality", { exp: NOW }], ["expired", { exp: NOW - 1 }], ["future iat", { iat: NOW + 1 }],
  ["future nbf", { nbf: NOW + 1 }], ["iat string", { iat: String(NOW) }], ["exp string", { exp: String(NOW + 300) }],
  ["fractional iat", { iat: NOW - 0.5 }], ["fractional expiry", { exp: NOW + 299.5 }],
];
it.each(claimCases)("rejects only invalid signed %s after a valid control", async (_, change) => {
  const f = await fixture(); await positive(f); const flow = await f.start(); const control = await f.start();
  f.controls.claims = change; const before = f.tokenCalls();
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(502); expect((await response.json()).error.code).toBe("authentication_failed");
  expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before + 1);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  f.controls.claims = {};
  expect((await f.handlers.callback(f.callbackRequest(control))).status).toBe(303);
});
it.each(["iss", "sub", "aud", "exp", "iat", "nonce"])("requires signed claim %s", async (claim) => {
  const f = await fixture(); await positive(f); const flow = await f.start(); f.controls.omit = [claim];
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(502); expect(response.headers.has("set-cookie")).toBe(false);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  f.controls.omit = []; await positive(f);
});
it.each(["signature", "unknown key", "missing ID token", "client authentication", "provider failure"])("rejects isolated %s", async (kind) => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  const originalControls = { ...f.controls };
  if (kind === "signature") f.controls.wrongKey = true;
  if (kind === "unknown key") f.controls.kid = "foreign";
  if (kind === "missing ID token") f.controls.missingIdToken = true;
  if (kind === "client authentication") f.controls.wrongClientSecret = true;
  if (kind === "provider failure") f.controls.status = 500;
  const before = f.tokenCalls(); const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(502); expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before + 1);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(400); expect(f.tokenCalls()).toBe(before + 1);
  Object.assign(f.controls, originalControls); await positive(f);
});
it("checks actual PKCE against the provider's valid challenge without changing other claims", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  f.codes.get(flow.code)!.challenge = opaque();
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(502); expect(response.headers.has("set-cookie")).toBe(false);
  await positive(f);
});
it("rejects provider response malformed JSON", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  const before = f.tokenCalls();
  f.controls.custom = async () => new Response("{", { headers: { "Content-Type": "application/json" } });
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(502); expect(response.headers.has("set-cookie")).toBe(false);
  expect(f.tokenCalls()).toBe(before + 1);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  f.controls.custom = undefined; await positive(f);
});

// Qualification A1/A2: retain a valid signed token response, observing actual
// stream cleanup. Zero high-water mark prevents an unrelated eager body read.
function observedResponse(text: string, headers: Record<string, string> = {}, status = 200, failure?: "sync" | "async") {
  let reads = 0, cancellations = 0;
  const bytes = new TextEncoder().encode(text);
  const response = new Response(new ReadableStream<Uint8Array>({
    pull(controller) { if (reads++ === 0) controller.enqueue(bytes); else controller.close(); },
    cancel() {
      cancellations++;
      if (failure === "sync") throw new Error("synthetic-private-cleanup-error");
      if (failure === "async") return Promise.reject(new Error("synthetic-private-cleanup-error"));
    },
  }, { highWaterMark: 0 }), { status, headers: { "Content-Type": "application/json", ...headers } });
  return { response, reads: () => reads, cancellations: () => cancellations };
}
async function rejectedFlow(f: Fixture, flow: Awaited<ReturnType<Fixture["start"]>>, before: number, status = 502) {
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(status); expect((await response.json()).error.code).toBe("authentication_failed");
  expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before + 1);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(400); expect(f.tokenCalls()).toBe(before + 1);
}
it.each(["65537", "invalid", "-1", "1.5", "Infinity", ""])("A1 cleans an unread response with Content-Length %j", async (length) => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  let observed: ReturnType<typeof observedResponse> | undefined;
  f.controls.tokenResponse = async (response) => {
    observed = observedResponse(await response.text(), { "Content-Length": length }); return observed.response;
  };
  await rejectedFlow(f, flow, f.tokenCalls());
  expect(observed?.cancellations()).toBe(1); expect(observed?.reads()).toBe(0);
  f.controls.tokenResponse = undefined; await positive(f);
});
it.each(["status", "redirected flag"])("A1 cleans an unread response rejected for redirect %s", async (kind) => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  let observed: ReturnType<typeof observedResponse> | undefined;
  f.controls.tokenResponse = async (response) => {
    observed = observedResponse(await response.text(), {}, kind === "status" ? 302 : 200);
    if (kind === "redirected flag") Object.defineProperty(observed.response, "redirected", { value: true });
    return observed.response;
  };
  await rejectedFlow(f, flow, f.tokenCalls());
  expect(observed?.cancellations()).toBe(1); expect(observed?.reads()).toBe(0);
  f.controls.tokenResponse = undefined; await positive(f);
});
it.each(["sync", "async"] as const)("A1 preserves rejection if cleanup fails %s", async (failure) => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  let observed: ReturnType<typeof observedResponse> | undefined;
  f.controls.tokenResponse = async (response) => {
    observed = observedResponse(await response.text(), { "Content-Length": "65537" }, 200, failure); return observed.response;
  };
  await rejectedFlow(f, flow, f.tokenCalls()); await Promise.resolve();
  expect(observed?.cancellations()).toBe(1); expect(observed?.reads()).toBe(0);
  f.controls.tokenResponse = undefined; await positive(f);
});
it("A1 cancels a response arriving after the operation deadline without reading it", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  let observed: ReturnType<typeof observedResponse> | undefined;
  let entered: () => void = () => {}, release: () => void = () => {};
  const available = new Promise<void>((resolve) => { entered = resolve; });
  const delayed = new Promise<void>((resolve) => { release = resolve; });
  f.controls.tokenResponse = async (response) => {
    observed = observedResponse(await response.text()); entered(); await delayed; return observed.response;
  };
  vi.useFakeTimers();
  try {
    const pending = rejectedFlow(f, flow, f.tokenCalls(), 504);
    await available; await vi.advanceTimersByTimeAsync(5001); await pending;
    release(); await vi.advanceTimersByTimeAsync(0);
    expect(observed?.cancellations()).toBe(1); expect(observed?.reads()).toBe(0);
  } finally { release(); vi.useRealTimers(); }
  f.controls.tokenResponse = undefined; await positive(f);
});
it.each(["declared", "streamed"])("A2 rejects only excessive %s size of a valid signed response", async (kind) => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  let observed: ReturnType<typeof observedResponse> | undefined;
  f.controls.tokenResponse = async (response) => {
    const text = await response.text(); expect(Buffer.byteLength(text)).toBeLessThan(65536);
    observed = observedResponse(kind === "streamed" ? text + " ".repeat(65537 - Buffer.byteLength(text)) : text,
      kind === "declared" ? { "Content-Length": "65537" } : {});
    return observed.response;
  };
  await rejectedFlow(f, flow, f.tokenCalls());
  expect(observed?.cancellations()).toBe(1); expect(observed?.reads()).toBe(kind === "declared" ? 0 : 1);
  f.controls.tokenResponse = undefined; await positive(f);
});
it("A2 accepts exactly 65536 bytes of otherwise-valid signed JSON", async () => {
  const f = await fixture(); await positive(f);
  let observed: ReturnType<typeof observedResponse> | undefined;
  f.controls.tokenResponse = async (response) => {
    const text = await response.text(); expect(Buffer.byteLength(text)).toBeLessThan(65536);
    observed = observedResponse(text + " ".repeat(65536 - Buffer.byteLength(text)), { "Content-Length": "65536" }); return observed.response;
  };
  await positive(f); expect(observed?.reads()).toBe(2); expect(observed?.cancellations()).toBe(0);
});
it("A3 rejects an independently verified RS512 token with matching JWK metadata", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start(); let independentChecks = 0;
  f.controls.algorithm = "RS512";
  expect(f.verificationJwk().alg).toBe("RS512");
  f.controls.tokenResponse = async (response) => {
    const json = await response.clone().json(); const key = await importJWK(f.verificationJwk(), "RS512");
    const verified = await jwtVerify(json.id_token, key, { algorithms: ["RS512"], issuer: ISSUER, audience: CLIENT, currentDate: new Date(NOW * 1000) });
    expect(verified.protectedHeader).toEqual({ alg: "RS512", kid: "synthetic-key", typ: "JWT" });
    expect(verified.payload).toEqual({ iss: ISSUER, sub: "synthetic-subject", aud: CLIENT, azp: CLIENT, iat: NOW, exp: NOW + 300, nonce: flow.authorization.searchParams.get("nonce") });
    independentChecks++; return response;
  };
  await rejectedFlow(f, flow, f.tokenCalls()); expect(independentChecks).toBe(1);
  f.controls.algorithm = "RS256"; f.controls.tokenResponse = undefined; await positive(f);
});
it("enforces a five-second operation deadline even if an injected transport ignores cancellation", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  vi.useFakeTimers();
  try {
    f.controls.custom = () => new Promise(() => {});
    const pending = f.handlers.callback(f.callbackRequest(flow));
    await vi.advanceTimersByTimeAsync(5001);
    const response = await pending; expect(response.status).toBe(504); expect(response.headers.has("set-cookie")).toBe(false);
    expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  } finally { vi.useRealTimers(); }
});
it("enforces the ten-second overall deadline while real signature verification is delayed", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  const original = crypto.webcrypto.subtle.verify.bind(crypto.webcrypto.subtle);
  let entered: () => void = () => {}; const verifying = new Promise<void>((resolve) => { entered = resolve; });
  vi.useFakeTimers();
  const spy = vi.spyOn(crypto.webcrypto.subtle, "verify").mockImplementationOnce(async (...args) => {
    const valid = await original(...args); entered();
    await new Promise((resolve) => setTimeout(resolve, 11000)); return valid;
  });
  try {
    let response: Response | undefined;
    const pending = f.handlers.callback(f.callbackRequest(flow)).then((r) => { response = r; });
    await verifying; await vi.advanceTimersByTimeAsync(10001);
    expect(response?.status).toBe(504); expect(response?.headers.has("set-cookie")).toBe(false);
    await pending; await vi.advanceTimersByTimeAsync(1000);
  } finally { spy.mockRestore(); vi.useRealTimers(); }
});
it.each(["issuer", "authorization_endpoint", "token_endpoint", "jwks_uri", "capability", "secret"])("rejects only invalid trusted metadata/config %s", async (kind) => {
  const f = await fixture(); await positive(f);
  const metadata = { ...f.metadata };
  if (["issuer", "authorization_endpoint", "token_endpoint", "jwks_uri"].includes(kind)) Object.assign(metadata, { [kind]: "https://foreign.example.invalid/path" });
  if (kind === "capability") metadata.authorization_response_iss_parameter_supported = false;
  expect(() => createOidcConfiguration({ context: f.context, metadata, clientSecret: kind === "secret" ? "" : f.secret })).toThrow(OidcConfigurationError);
});
it("keeps provider errors and credentials out of HTTP responses and logs", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  const spies = [vi.spyOn(console, "log"), vi.spyOn(console, "error"), vi.spyOn(console, "warn")]; f.controls.status = 500;
  const response = await f.handlers.callback(f.callbackRequest(flow)); const text = JSON.stringify([...response.headers]) + await response.text();
  for (const secret of [f.secret, flow.code, flow.cookie, "synthetic-private-provider-diagnostic"]) expect(text.includes(secret)).toBe(false);
  for (const spy of spies) expect(spy).not.toHaveBeenCalled();
});
it("does not trust ID tokens from callback parameters", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start(); flow.callback.searchParams.set("id_token", "untrusted");
  expect(() => callbackParameters(flow.callback)).toThrow("Authentication request rejected.");
  const count = f.tokenCalls(); const response = await createAuthenticationHandlers(f.runtime).callback(f.callbackRequest(flow));
  expect(response.status).toBe(400); expect(f.tokenCalls()).toBe(count); expect(response.headers.has("set-cookie")).toBe(false);
});
it("accepts a single audience array and optional absent azp without inventing API-token lifetime policy", async () => {
  const f = await fixture(); await positive(f);
  f.controls.claims = { aud: [CLIENT], exp: NOW + 600 }; f.controls.omit = ["azp"];
  const flow = await f.start(); const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(303);
  const session = await f.runtime.codec.open(takeCookie(response).split("=")[1]!);
  expect(session.exp - session.iat).toBe(300);
});
it("keeps unexpected trusted-adapter programming errors as sanitized 500 rather than invalid identity", async () => {
  const f = await fixture(); await positive(f); const flow = await f.start();
  f.controls.custom = async () => { throw new Error("synthetic-private-programming-diagnostic"); };
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(500); expect(response.headers.has("set-cookie")).toBe(false);
  expect(await response.text()).not.toContain("synthetic-private-programming-diagnostic");
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  f.controls.custom = undefined; await positive(f);
});
