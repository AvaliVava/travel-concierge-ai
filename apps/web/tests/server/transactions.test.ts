import crypto from "node:crypto";
import { describe, expect, it, vi } from "vitest";
import { assertTransactionNonce, createTransactionManager, derivePkceChallenge, TransactionGenerationError } from "../../src/lib/auth/transactions.server";
import { createTransactionContext, createTransactionStore, transactionDigest, TransactionConfigurationError } from "../../src/lib/auth/transaction-store.server";

const profile = () => ({ origin: "https://app.example.invalid", issuer: "https://id.example.invalid/realm", clientId: "synthetic-web",
  redirectUri: "https://app.example.invalid/oidc/callback", deploymentProfile: "https" as const });
const opaque = () => crypto.randomBytes(32).toString("base64url");
function fixture() {
  let now = 0; const store = createTransactionStore(() => now); const manager = createTransactionManager(profile(), store);
  const successful = manager.begin(); manager.consume(successfulReceipt(successful));
  return { store, manager, now: (value: number) => { now = value; } };
}
const successfulReceipt = (flow: { state: string; browserBinding: string }) => ({ state: flow.state, browserBinding: flow.browserBinding });

describe("OIDC transaction values and configuration", () => {
  it("generates four independent canonical values using real randomness and keeps verifier private", () => {
    const random = vi.spyOn(crypto, "randomBytes");
    const f = fixture(); random.mockClear();
    const flow = f.manager.begin();
    expect(random.mock.calls.map(([size]) => size)).toEqual([32, 32, 32, 32]);
    const privateContext = f.manager.consume(successfulReceipt(flow));
    const values = [flow.state, flow.nonce, flow.browserBinding, privateContext.codeVerifier];
    expect(new Set(values).size).toBe(4);
    for (const value of values) {
      expect(value).toMatch(/^[A-Za-z0-9_-]{43}$/);
      expect(Buffer.from(value, "base64url").toString("base64url")).toBe(value);
    }
    expect(flow.codeChallengeMethod).toBe("S256");
    expect(flow.codeChallenge).toBe(derivePkceChallenge(privateContext.codeVerifier));
    expect(privateContext.nonce === flow.nonce).toBe(true);
    expect(flow).not.toHaveProperty("codeVerifier");
    expect(flow).not.toHaveProperty("identity");
    expect(Object.isFrozen(flow)).toBe(true); expect(Object.isFrozen(flow.context)).toBe(true);
    expect(Object.isFrozen(privateContext)).toBe(true); expect(Object.isFrozen(privateContext.context)).toBe(true);
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed");
  });
  it("PKCE matches the published RFC 7636 Appendix B S256 vector", () => {
    expect(derivePkceChallenge("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"))
      .toBe("E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM");
  });
  it.each([undefined, null, "x".repeat(42), "x".repeat(129), "a".repeat(42) + " ", "é".repeat(43)])("rejects only malformed PKCE input case %#", (value) => {
    const f = fixture(), flow = f.manager.begin();
    expect(derivePkceChallenge("a".repeat(43))).toHaveLength(43);
    expect(() => derivePkceChallenge(value)).toThrow("Transaction rejected.");
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.consume(successfulReceipt(flow));
  });
  it.each([
    { issuer: "https://id.example.invalid/realm?" }, { issuer: "https://id.example.invalid/realm#" },
    { issuer: "https://id.example.invalid/realm?x=y" }, { issuer: "http://id.example.invalid/realm" },
    { issuer: "https://ID.example.invalid/realm" }, { clientId: "" }, { clientId: "has space" },
    { origin: "https://app.example.invalid/" }, { origin: "https://app.example.invalid?" },
    { redirectUri: "https://foreign.invalid/callback" }, { redirectUri: "https://app.example.invalid/oidc/../callback" },
    { redirectUri: "https://app.example.invalid/oidc/callback#" }, { redirectUri: "https://app.example.invalid/oidc/callback?" },
    { deploymentProfile: "production" }, { sessionKey: opaque() },
  ])("rejects malformed trusted configuration case %# without changing live records", (change) => {
    const f = fixture(), flow = f.manager.begin();
    expect(() => createTransactionManager({ ...profile(), ...change }, f.store)).toThrow(TransactionConfigurationError);
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.consume(successfulReceipt(flow));
  });
  it.each([undefined, null, {}, [], true])("requires explicit complete configuration case %#", (value) => {
    expect(() => createTransactionContext(value)).toThrow(TransactionConfigurationError);
  });
  it("copies the trusted context without session-key discovery or mutable caller bindings", () => {
    const f = fixture(), input = profile(); const m = createTransactionManager(input, f.store);
    input.clientId = "changed";
    const flow = m.begin(); expect(flow.context.clientId).toBe("synthetic-web"); m.consume(successfulReceipt(flow));
    expect(() => createTransactionManager(profile(), null as never)).toThrow(TransactionConfigurationError);
  });
  it("fails closed on entropy failure without partial allocation or private exception text", () => {
    const f = fixture(), flow = f.manager.begin(), before = f.store.statistics();
    vi.spyOn(crypto, "randomBytes").mockImplementationOnce(() => { throw new Error("synthetic-private-diagnostic"); });
    expect(() => f.manager.begin()).toThrow(TransactionGenerationError);
    expect(f.store.statistics()).toEqual(before); f.manager.consume(successfulReceipt(flow));
  });
  it("bounds state collision retries and does not replace pending or spent records", () => {
    const f = fixture(), existing = f.manager.begin(), control = f.manager.begin();
    const original = crypto.randomBytes;
    let calls = 0;
    const random = vi.spyOn(crypto, "randomBytes").mockImplementation(((size: number) => {
      calls++; return calls % 4 === 1 ? Buffer.from(existing.state, "base64url") : original(size);
    }) as typeof crypto.randomBytes);
    expect(() => f.manager.begin()).toThrow(expect.objectContaining({ reason: "collision" }));
    expect(calls).toBe(12); expect(f.store.inspect(transactionDigest(existing.state))).toBe("pending");
    random.mockRestore(); f.manager.consume(successfulReceipt(existing));
    calls = 0;
    const spent = vi.spyOn(crypto, "randomBytes").mockImplementation(((size: number) => {
      calls++; return calls % 4 === 1 ? Buffer.from(existing.state, "base64url") : original(size);
    }) as typeof crypto.randomBytes);
    expect(() => f.manager.begin()).toThrow(expect.objectContaining({ reason: "collision" }));
    expect(calls).toBe(12); expect(f.store.inspect(transactionDigest(existing.state))).toBe("consumed");
    spent.mockRestore(); f.manager.consume(successfulReceipt(control));
  });
});

describe("OIDC correlation and nonce boundaries", () => {
  it.each(["state", "browserBinding"] as const)("rejects wrong %s alone without consuming valid transactions", (field) => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    expect(() => f.manager.consume({ ...successfulReceipt(flow), [field]: opaque() }))
      .toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.manager.consume(successfulReceipt(flow)); f.manager.consume(successfulReceipt(control));
  });
  it.each([undefined, null, "", "x".repeat(42), "x".repeat(8192), "A".repeat(42) + "B", 42])("rejects malformed callback scalar case %# before store access", (value) => {
    const f = fixture(), flow = f.manager.begin();
    const consume = vi.fn(f.store.consume);
    const manager = createTransactionManager(profile(), { ...f.store, consume });
    expect(() => manager.consume({ state: value, browserBinding: flow.browserBinding })).toThrow("Transaction rejected.");
    expect(consume).not.toHaveBeenCalled();
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.consume(successfulReceipt(flow));
  });
  it.each(["state", "browserBinding"] as const)("requires the %s receipt property", (field) => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    const input: Record<string, unknown> = successfulReceipt(flow); delete input[field];
    expect(() => f.manager.consume(input)).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.manager.consume(successfulReceipt(flow)); f.manager.consume(successfulReceipt(control));
  });
  it.each([undefined, "short", "A".repeat(42) + "B"])("rejects malformed binding alone case %#", (browserBinding) => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    expect(() => f.manager.consume({ state: flow.state, browserBinding })).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.manager.consume(successfulReceipt(flow)); f.manager.consume(successfulReceipt(control));
  });
  it("rejects an extra receipt field without consuming the flow", () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    expect(() => f.manager.consume({ ...successfulReceipt(flow), identity: "untrusted" })).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.manager.consume(successfulReceipt(flow)); f.manager.consume(successfulReceipt(control));
  });
  it("new browser binding supersedes an older cookie without auto-deleting either flow", () => {
    const f = fixture(), old = f.manager.begin(), newer = f.manager.begin();
    expect(() => f.manager.consume({ state: old.state, browserBinding: newer.browserBinding })).toThrow("Transaction rejected.");
    expect(f.store.inspect(transactionDigest(old.state))).toBe("pending"); f.manager.consume(successfulReceipt(newer));
    f.manager.cancel(successfulReceipt(old)); expect(f.store.inspect(transactionDigest(old.state))).toBe("cancelled");
  });
  it("3D2b-A2 preserves the original issued nonce through storage and one-time consumption", () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    const consumed = f.manager.consume(successfulReceipt(flow));
    expect(consumed.nonce === flow.nonce).toBe(true);
    expect(() => assertTransactionNonce(consumed.nonce, flow.nonce)).not.toThrow();
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed");
    const other = f.manager.consume(successfulReceipt(control));
    expect(other.nonce === control.nonce).toBe(true);
    expect(() => assertTransactionNonce(other.nonce, control.nonce)).not.toThrow();
  });
  it.each(["wrong", "missing", "type"])("nonce comparison rejects %s only and never authenticates a caller", (kind) => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    const privateContext = f.manager.consume(successfulReceipt(flow));
    expect(privateContext.nonce === flow.nonce).toBe(true);
    expect(() => assertTransactionNonce(privateContext.nonce, flow.nonce)).not.toThrow();
    const received = kind === "wrong" ? opaque() : kind === "missing" ? undefined : 42;
    expect(() => assertTransactionNonce(privateContext.nonce, received)).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed"); f.manager.consume(successfulReceipt(control));
  });
  it("redacts errors and does not log private records", () => {
    const f = fixture(), flow = f.manager.begin();
    const spies = [vi.spyOn(console, "log"), vi.spyOn(console, "error"), vi.spyOn(console, "warn")];
    let text = "";
    try { f.manager.consume({ state: flow.state, browserBinding: opaque() }); } catch (error) { text = String(error) + JSON.stringify(error); }
    expect(text).toContain("Transaction rejected.");
    expect(text).not.toContain(flow.state); expect(text).not.toContain(flow.browserBinding); expect(text).not.toContain(flow.nonce);
    expect(JSON.stringify(f.store)).toBe("{}"); expect(JSON.stringify(f.manager)).toBe("{}");
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.consume(successfulReceipt(flow));
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
  });
});
