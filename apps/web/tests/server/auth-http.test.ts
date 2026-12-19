import { expect, it } from "vitest";
import { canonicalLocalNextRequest } from "../../src/lib/auth/auth-http.server";
import { fixture, ORIGIN } from "./fixtures/oidc-provider";

it("explicit local Next bridge preserves request data and still enforces Origin", async () => {
  const origin = "http://127.0.0.1:3173"; const f = await fixture({ origin });
  const request = new Request("http://localhost:3173/auth/login", { method: "POST", headers: {
    Host: "127.0.0.1:3173", Origin: origin, "Content-Type": "application/x-www-form-urlencoded",
    "X-Forwarded-Host": "foreign.invalid", "X-Forwarded-Proto": "https",
  }, body: "" });
  const canonical = canonicalLocalNextRequest(request, f.runtime.context);
  expect(canonical.url).toBe(origin + "/auth/login");
  expect((await f.handlers.login(canonical)).status).toBe(303);
  const foreign = new Request("http://localhost:3173/auth/login", { method: "POST", headers: {
    Host: "127.0.0.1:3173", Origin: "http://foreign.invalid", "Content-Type": "application/x-www-form-urlencoded",
  }, body: "" });
  const before = f.runtime.store.statistics(); const response = await f.handlers.login(canonicalLocalNextRequest(foreign, f.runtime.context));
  expect(response.status).toBe(403); expect(response.headers.has("set-cookie")).toBe(false); expect(f.runtime.store.statistics()).toEqual(before);
});
it.each([
  ["http://localhost:3173/auth/login", "foreign.invalid"],
  ["http://localhost:3174/auth/login", "127.0.0.1:3173"],
  ["http://foreign.invalid/auth/login", "127.0.0.1:3173"],
  ["https://localhost:3173/auth/login", "127.0.0.1:3173"],
])("local bridge rejects only unsupported target/Host case %#", async (url, host) => {
  const f = await fixture({ origin: "http://127.0.0.1:3173" });
  expect(canonicalLocalNextRequest(new Request("http://localhost:3173/auth/login", { headers: { Host: "127.0.0.1:3173" } }), f.runtime.context).url)
    .toBe("http://127.0.0.1:3173/auth/login");
  expect(() => canonicalLocalNextRequest(new Request(url, { headers: { Host: host } }), f.runtime.context)).toThrow("Authentication request rejected.");
  expect(f.runtime.store.statistics().records).toBe(0);
});
it("the local bridge cannot be enabled implicitly for an HTTPS deployment", async () => {
  const f = await fixture(); expect(() => canonicalLocalNextRequest(new Request(ORIGIN + "/auth/login", { headers: { Host: "app.example.invalid" } }), f.runtime.context))
    .toThrow("Authentication request rejected.");
});
