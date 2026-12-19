import { expect, it } from "vitest";
import { createAuthenticationHandlers } from "../../src/lib/auth/auth-handlers.server";
import { transactionDigest } from "../../src/lib/auth/transaction-store.server";
import { fixture, ORIGIN, opaque, takeCookie, NOW, type Fixture } from "./fixtures/oidc-provider";

async function valid(f: Fixture) {
  const flow = await f.start(); const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(303); return { flow, response, cookie: takeCookie(response) };
}
it.each(["state", "binding", "missing state", "missing binding", "issuer"])("rejects only callback %s without consuming a valid flow", async (kind) => {
  const f = await fixture(); await valid(f); const flow = await f.start(), control = await f.start();
  const original = new URL(flow.callback); let binding = flow.cookie;
  if (kind === "state") flow.callback.searchParams.set("state", opaque());
  if (kind === "missing state") flow.callback.searchParams.delete("state");
  if (kind === "binding") binding = binding.split("=")[0] + "=" + opaque();
  if (kind === "missing binding") binding = "";
  if (kind === "issuer") flow.callback.searchParams.set("iss", "https://foreign.example.invalid");
  const before = f.tokenCalls(); const response = await f.handlers.callback(new Request(flow.callback, { headers: { Cookie: binding } }));
  expect(response.status).toBe(400); expect((await response.json()).error.code).toBe("invalid_callback");
  expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before);
  expect(f.runtime.store.inspect(transactionDigest(original.searchParams.get("state")!))).toBe("pending");
  flow.callback = original; expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(303);
  expect((await f.handlers.callback(f.callbackRequest(control))).status).toBe(303);
});
it.each(["state", "iss", "code", "encoded state", "outcome", "cookie"])("rejects duplicate/ambiguous %s before exchange", async (kind) => {
  const f = await fixture(); await valid(f); const flow = await f.start(); const original = new URL(flow.callback);
  let binding = flow.cookie;
  if (["state", "iss", "code"].includes(kind)) flow.callback.searchParams.append(kind, flow.callback.searchParams.get(kind)!);
  if (kind === "encoded state") flow.callback.search += "&%73tate=" + flow.callback.searchParams.get("state");
  if (kind === "outcome") flow.callback.searchParams.set("error", "access_denied");
  if (kind === "cookie") binding += "; " + binding;
  const before = f.tokenCalls(); const response = await f.handlers.callback(new Request(flow.callback, { headers: { Cookie: binding } }));
  expect(response.status).toBe(400); expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before);
  expect(f.runtime.store.inspect(transactionDigest(original.searchParams.get("state")!))).toBe("pending");
  flow.callback = original; expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(303);
});
it.each([299999, 300000, 300001])("honors transaction deadline %i without session issuance after expiry", async (millis) => {
  const f = await fixture(); await valid(f); const flow = await f.start();
  f.time(NOW + Math.floor(millis / 1000), millis); const before = f.tokenCalls();
  const response = await f.handlers.callback(f.callbackRequest(flow));
  if (millis < 300000) { expect(response.status).toBe(303); expect(f.tokenCalls()).toBe(before + 1); }
  else { expect(response.status).toBe(400); expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before); }
});
it("concurrent callbacks share one owner: precisely one winner and one exchange", async () => {
  const f = await fixture(); await valid(f); const flow = await f.start(); const before = f.tokenCalls();
  const otherHandlers = createAuthenticationHandlers(f.runtime);
  const responses = await Promise.all([f.handlers.callback(f.callbackRequest(flow)), otherHandlers.callback(f.callbackRequest(flow))]);
  expect(responses.map((r) => r.status).sort()).toEqual([303, 400]); expect(f.tokenCalls()).toBe(before + 1);
  expect(responses.filter((r) => r.headers.has("set-cookie"))).toHaveLength(1);
});
it("rejects replay before transport and never restores after failed exchange", async () => {
  const f = await fixture(); const { flow } = await valid(f); const before = f.tokenCalls();
  expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(400); expect(f.tokenCalls()).toBe(before);
  const failed = await f.start(); f.controls.status = 500;
  expect((await f.handlers.callback(f.callbackRequest(failed))).status).toBe(502); f.controls.status = 200;
  const after = f.tokenCalls(); expect((await f.handlers.callback(f.callbackRequest(failed))).status).toBe(400); expect(f.tokenCalls()).toBe(after);
  await valid(f);
});
it("correlates and terminally cancels a provider error without echoing its description", async () => {
  const f = await fixture(); await valid(f); const flow = await f.start(); flow.callback.searchParams.delete("code");
  flow.callback.searchParams.set("error", "access_denied"); flow.callback.searchParams.set("error_description", "synthetic-private-provider-text");
  const before = f.tokenCalls(); const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(303); expect(response.headers.get("location")).toBe("/auth/login"); expect(response.headers.has("set-cookie")).toBe(false);
  expect(await response.text()).not.toContain("synthetic-private-provider-text"); expect(f.tokenCalls()).toBe(before);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("cancelled");
  expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(400);
});
it("a delayed old callback never clears a newer flow's transaction binding", async () => {
  const f = await fixture(); await valid(f); const old = await f.start(); const newer = await f.start();
  const response = await f.handlers.callback(f.callbackRequest(old)); expect(response.status).toBe(303);
  expect(response.headers.getSetCookie().every((s) => !s.startsWith("__Host-tc_oidc_transaction="))).toBe(true);
  expect((await f.handlers.callback(f.callbackRequest(newer))).status).toBe(303);
});
it.each(["foreign", "missing", "same-site"])("login rejects %s Origin/Fetch Metadata before allocation", async (kind) => {
  const f = await fixture(); await valid(f); const before = f.runtime.store.statistics();
  const headers = new Headers({ "Content-Type": "application/x-www-form-urlencoded" });
  if (kind !== "missing") headers.set("Origin", kind === "foreign" ? "https://foreign.example.invalid" : ORIGIN);
  if (kind === "same-site") headers.set("Sec-Fetch-Site", "same-site");
  const response = await f.handlers.login(new Request(ORIGIN + "/auth/login", { method: "POST", headers, body: "" }));
  expect(response.status).toBe(403); expect(response.headers.has("set-cookie")).toBe(false); expect(f.runtime.store.statistics()).toEqual(before);
  await valid(f);
});
it.each(["query redirect", "form redirect", "content type", "oversize", "duplicate form"])("login rejects %s without redirect or cookie", async (kind) => {
  const f = await fixture(); await valid(f); const before = f.runtime.store.statistics();
  const url = ORIGIN + "/auth/login" + (kind === "query redirect" ? "?returnTo=https://foreign.example.invalid" : "");
  const body = kind === "form redirect" ? "returnTo=https://foreign.example.invalid" : kind === "oversize" ? "x".repeat(1025) : kind === "duplicate form" ? "csrf=x&csrf=y" : "";
  const response = await f.handlers.login(new Request(url, { method: "POST", headers: { Origin: ORIGIN,
    "Content-Type": kind === "content type" ? "application/json" : "application/x-www-form-urlencoded" }, body }));
  expect(response.status).toBe(kind === "content type" ? 415 : kind === "oversize" ? 413 : 400);
  expect(response.headers.has("set-cookie")).toBe(false); expect(response.headers.has("location")).toBe(false); expect(f.runtime.store.statistics()).toEqual(before);
});
it("GET login/logout are read-only and sessions cannot be silently replaced", async () => {
  const f = await fixture(); const { cookie } = await valid(f); const before = f.runtime.store.statistics();
  for (const name of ["login", "logout"] as const) {
    const response = await f.handlers[name](new Request(ORIGIN + "/auth/" + name, { headers: { Cookie: cookie } }));
    expect(response.status).toBe(200); expect(response.headers.has("set-cookie")).toBe(false);
    expect(response.headers.get("cache-control")).toBe("no-store"); expect(await response.text()).toContain('method="post"');
  }
  const response = await f.handlers.login(new Request(ORIGIN + "/auth/login", { method: "POST", headers: { Origin: ORIGIN, Cookie: cookie, "Content-Type": "application/x-www-form-urlencoded" }, body: "" }));
  expect(response.status).toBe(409); expect(response.headers.has("set-cookie")).toBe(false); expect(f.runtime.store.statistics()).toEqual(before);
});
it.each(["missing csrf", "wrong csrf", "wrong origin"])("logout rejects %s and does not clear the session", async (kind) => {
  const f = await fixture(); const signed = await valid(f); const session = await f.runtime.codec.open(signed.cookie.split("=")[1]!);
  const response = await f.handlers.logout(new Request(ORIGIN + "/auth/logout", { method: "POST",
    headers: { Origin: kind === "wrong origin" ? "https://foreign.invalid" : ORIGIN, Cookie: signed.cookie, "Content-Type": "application/x-www-form-urlencoded" },
    body: kind === "missing csrf" ? "" : new URLSearchParams({ csrf: kind === "wrong csrf" ? opaque() : session.csrf }) }));
  expect(response.status).toBe(403); expect(response.headers.has("set-cookie")).toBe(false);
  const success = await f.handlers.logout(new Request(ORIGIN + "/auth/logout", { method: "POST", headers: { Origin: ORIGIN, Cookie: signed.cookie, "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ csrf: session.csrf }) }));
  expect(success.status).toBe(303); expect(success.headers.get("location")).toBe("/"); expect(success.headers.get("set-cookie")).toContain("Max-Age=0");
  // Accepted local limitation: deletion does not revoke a copied encrypted cookie.
  expect((await f.runtime.codec.open(signed.cookie.split("=")[1]!)).sid).toBe(session.sid);
});
it("logout does not claim cancellation of an already pending login", async () => {
  const f = await fixture(); const flow = await f.start();
  const response = await f.handlers.logout(new Request(ORIGIN + "/auth/logout", { method: "POST", headers: { Origin: ORIGIN, "Content-Type": "application/x-www-form-urlencoded" }, body: "" }));
  expect(response.status).toBe(303); expect(response.headers.getSetCookie()).toHaveLength(1);
  expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(303);
});
it("invalid target and methods fail closed with sanitized headers", async () => {
  const f = await fixture(); await valid(f);
  for (const request of [new Request("https://foreign.invalid/auth/login"), new Request(ORIGIN + "/auth/login", { headers: { Host: "foreign.invalid" } })]) {
    expect((await f.handlers.login(request)).status).toBe(400);
  }
  const response = await f.handlers.login(new Request(ORIGIN + "/auth/login", { method: "DELETE" }));
  expect(response.status).toBe(405); expect(response.headers.get("allow")).toBe("GET, POST");
  expect(response.headers.get("referrer-policy")).toBe("no-referrer"); expect(response.headers.get("x-content-type-options")).toBe("nosniff");
  expect(response.headers.get("x-request-id")).toMatch(/^[0-9a-f-]{36}$/);
});
it("untrusted forwarded headers cannot select the callback or redirect", async () => {
  const f = await fixture(); await valid(f); const flow = await f.start();
  const response = await f.handlers.callback(new Request(flow.callback, { headers: { Cookie: flow.cookie, "X-Forwarded-Host": "foreign.invalid", "X-Forwarded-Proto": "http" } }));
  expect(response.status).toBe(303); expect(response.headers.get("location")).toBe("/account");
  expect(f.requests.filter((r) => r.url.endsWith("/token")).every((r) => r.body.get("redirect_uri") === f.context.redirectUri)).toBe(true);
});
it("capacity rejects login without a cookie or live-record eviction", async () => {
  const f = await fixture(); await valid(f); const flow = await f.start();
  for (let i = f.runtime.store.statistics().records; i < 128; i++) await f.start();
  const before = f.runtime.store.statistics();
  const response = await f.handlers.login(new Request(ORIGIN + "/auth/login", { method: "POST", headers: { Origin: ORIGIN, "Content-Type": "application/x-www-form-urlencoded" }, body: "" }));
  expect(response.status).toBe(503); expect(response.headers.has("set-cookie")).toBe(false);
  expect(f.runtime.store.statistics()).toEqual(before); expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(303);
});
