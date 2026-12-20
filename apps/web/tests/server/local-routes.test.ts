import { expect, it, vi } from "vitest";
import { format } from "node:util";
import { createLocalRouteAdapter, localRouteConfiguration } from "../../src/lib/auth/local-route-adapter.server";
import { localRouteEnvironment } from "../../src/lib/auth/local-route-entry.server";
import { sessionEncryptionKey } from "../../src/lib/auth/config.server";
import { fixture, opaque } from "./fixtures/oidc-provider";

async function candidate() {
  const f = await fixture({ origin: "http://127.0.0.1:3173" });
  const raw = JSON.stringify({ profile: "local-single-owner", origin: f.context.origin, issuer: f.context.issuer,
    clientId: f.context.clientId, clientSecret: f.secret, sessionKey: Buffer.from(sessionEncryptionKey(f.sessionConfiguration)).toString("base64url"), metadata: f.metadata });
  let proposed: string | undefined = raw, calls = 0;
  const adapter = createLocalRouteAdapter(() => proposed, () => { calls++; return f.runtime; });
  const request = () => new Request(f.context.origin + "/auth/login", { headers: { Host: new URL(f.context.origin).host } });
  return { f, raw, adapter, request, calls: () => calls, change: (value: string | undefined) => { proposed = value; } };
}
it("local route adapter constructs exactly one explicit owner for repeated requests", async () => {
  const c = await candidate(); expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(200);
  expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(200); expect(c.calls()).toBe(1);
});
it.each(["metadata", "key", "whitespace", "missing"])("configuration change %s closes, poisons and never replaces an owner", async (kind) => {
  const c = await candidate(); expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(200); const pending = c.f.runtime.manager.begin();
  const parsed = JSON.parse(c.raw);
  if (kind === "metadata") parsed.metadata.token_endpoint += "/changed";
  if (kind === "key") parsed.sessionKey = opaque();
  c.change(kind === "missing" ? undefined : kind === "whitespace" ? c.raw + " " : JSON.stringify(parsed));
  const response = await c.adapter.dispatch(c.request(), "login"); expect(response.status).toBe(503); expect(response.headers.has("set-cookie")).toBe(false);
  expect(c.f.runtime.store.statistics()).toEqual({ records: 0, pending: 0, closed: true });
  c.change(c.raw); expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(503); expect(c.calls()).toBe(1);
  expect(() => c.f.runtime.manager.consume({ state: pending.state, browserBinding: pending.browserBinding })).toThrow();
});
it.each(["profile", "origin", "metadata", "key", "oversize", "json"])("local configuration rejects only invalid %s", async (kind) => {
  const c = await candidate(); expect(() => localRouteConfiguration(c.raw)).not.toThrow(); const parsed = JSON.parse(c.raw);
  if (kind === "profile") parsed.profile = "serverless";
  if (kind === "origin") parsed.origin = "http://foreign.invalid";
  if (kind === "metadata") parsed.metadata.issuer = "https://foreign.invalid";
  if (kind === "key") parsed.sessionKey = "invalid";
  expect(() => localRouteConfiguration(kind === "oversize" ? " ".repeat(16385) : kind === "json" ? "{" : JSON.stringify(parsed))).toThrow();
});
it.each(["VERCEL", "AWS_LAMBDA_FUNCTION_NAME", "NODE_APP_INSTANCE", "PM2_HOME", "NODE_UNIQUE_ID", "worker"])("rejects unsupported launch marker %s", (marker) => {
  const environment = { TC_AUTH_LOCAL_CONFIGURATION: "opaque-fixture" };
  expect(localRouteEnvironment(environment, false)).toBe("opaque-fixture");
  expect(localRouteEnvironment({ ...environment, ...(marker === "worker" ? {} : { [marker]: "1" }) }, marker === "worker")).toBeUndefined();
});
it("adapter errors never serialize a callback URL or cookies to logs or responses", async () => {
  const c = await candidate(); const canary = opaque(); const spy = vi.spyOn(console, "error").mockImplementation(() => {});
  const adapter = createLocalRouteAdapter(() => { throw new Error("http://127.0.0.1/auth/callback?code=" + canary); });
  const response = await adapter.dispatch(new Request(c.f.context.origin + "/auth/callback?code=" + canary, { headers: { Cookie: "private=" + canary } }), "callback");
  expect(response.status).toBe(503); expect(response.headers.get("cache-control")).toBe("no-store"); expect(response.headers.has("set-cookie")).toBe(false);
  // Console formatting exposes non-enumerable Error.message; JSON.stringify
  // alone would hide it and let an unsafe console.error(error) mutation pass.
  expect(spy.mock.calls.map((args) => format(...args)).join("\n") + await response.text()).not.toContain(canary);
  expect(spy).toHaveBeenCalledTimes(1);
});
it("unconfigured and unknown-action requests never construct an owner", async () => {
  const factory = vi.fn(); const adapter = createLocalRouteAdapter(() => undefined, factory);
  const request = new Request("http://127.0.0.1:3173/auth/login");
  const missing = await adapter.dispatch(request, "login");
  expect(missing.status).toBe(503); expect(missing.headers.has("set-cookie")).toBe(false);
  expect((await adapter.dispatch(request, "unknown")).status).toBe(404); expect(factory).not.toHaveBeenCalled();
});
it("unsupported methods retain the controller's sanitized no-store contract", async () => {
  const c = await candidate();
  const response = await c.adapter.dispatch(new Request(c.f.context.origin + "/auth/login", { method: "DELETE", headers: { Host: new URL(c.f.context.origin).host } }), "login");
  expect(response.status).toBe(405); expect(response.headers.get("allow")).toBe("GET, POST");
  expect(response.headers.get("cache-control")).toBe("no-store"); expect(response.headers.has("set-cookie")).toBe(false);
});
it("bridge failures are sanitized and do not invalidate an unrelated transaction", async () => {
  const c = await candidate(); expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(200); const pending = c.f.runtime.manager.begin();
  const bad = await c.adapter.dispatch(new Request("http://foreign.invalid/auth/login", { headers: { Host: "foreign.invalid" } }), "login");
  expect(bad.status).toBe(400); expect(bad.headers.has("set-cookie")).toBe(false);
  expect(c.f.runtime.manager.consume({ state: pending.state, browserBinding: pending.browserBinding }).nonce).toBe(pending.nonce);
});
it("a closed adapter cannot reopen through a fresh request", async () => {
  const c = await candidate(); expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(200); c.adapter.close();
  expect((await c.adapter.dispatch(c.request(), "login")).status).toBe(503); expect(c.calls()).toBe(1);
});
