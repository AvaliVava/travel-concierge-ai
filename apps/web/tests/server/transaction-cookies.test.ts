import crypto from "node:crypto";
import { expect, it } from "vitest";
import { transactionCookieAttributes, transactionCookieDeletion, transactionCookiePolicy } from "../../src/lib/auth/transaction-cookies.server";
import { createTransactionManager } from "../../src/lib/auth/transactions.server";
import { createTransactionStore } from "../../src/lib/auth/transaction-store.server";

it.each(["https", "local-loopback-http"] as const)("transaction cookie attributes and deletion for %s", (deploymentProfile) => {
  const origin = deploymentProfile === "https" ? "https://app.example.invalid" : "http://127.0.0.1:3173";
  const context = { origin, issuer: "https://id.example.invalid/realm", clientId: "synthetic-web", redirectUri: origin + "/oidc/callback", deploymentProfile };
  const store = createTransactionStore(() => 0), manager = createTransactionManager(context, store);
  const flow = manager.begin(); manager.consume({ state: flow.state, browserBinding: flow.browserBinding });
  const attributes = transactionCookieAttributes(context, flow.browserBinding);
  const policy = { name: deploymentProfile === "https" ? "__Host-tc_oidc_transaction" : "tc_oidc_transaction_local",
    httpOnly: true, sameSite: "lax", path: "/", secure: deploymentProfile === "https" };
  expect(transactionCookiePolicy(context)).toEqual(policy);
  expect(attributes).toEqual({ ...policy, value: flow.browserBinding, maxAge: 300 });
  expect(attributes.value).toHaveLength(43); expect(attributes).not.toHaveProperty("domain");
  expect(attributes.value).not.toContain(flow.nonce); expect(attributes).not.toHaveProperty("nonce");
  expect(transactionCookieDeletion(context)).toEqual({ ...policy, maxAge: 0, expires: new Date(0) });
  expect(Object.isFrozen(attributes)).toBe(true);
});
it.each(["http://localhost:3173", "http://127.1:3173", "http://0.0.0.0:3173", "http://192.0.2.1:3173"])("cookie metadata rejects implicit local origin %s", (origin) => {
  const valid = { origin: "http://127.0.0.1:3173", issuer: "https://id.example.invalid/realm", clientId: "synthetic-web",
    redirectUri: "http://127.0.0.1:3173/oidc/callback", deploymentProfile: "local-loopback-http" };
  expect(transactionCookiePolicy(valid).secure).toBe(false);
  expect(() => transactionCookiePolicy({ ...valid, origin, redirectUri: origin + "/oidc/callback" })).toThrow("Invalid transaction configuration.");
});
it("accepts explicit IPv6 loopback and rejects non-opaque cookie payloads", () => {
  const context = { origin: "http://[::1]:3173", issuer: "http://[::1]:8080/realm", clientId: "synthetic-web",
    redirectUri: "http://[::1]:3173/oidc/callback", deploymentProfile: "local-loopback-http" };
  expect(transactionCookieAttributes(context, crypto.randomBytes(32).toString("base64url")).value).toHaveLength(43);
  for (const value of [undefined, {}, "", "x".repeat(42), "A".repeat(42) + "B", "x".repeat(3801)]) {
    expect(() => transactionCookieAttributes(context, value)).toThrow("Transaction rejected.");
  }
});
