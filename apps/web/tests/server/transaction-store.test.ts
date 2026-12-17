import crypto from "node:crypto";
import { describe, expect, it } from "vitest";
import { createTransactionManager } from "../../src/lib/auth/transactions.server";
import { createTransactionStore, transactionDigest, TransactionClockError, TransactionConfigurationError } from "../../src/lib/auth/transaction-store.server";

const profile = () => ({ origin: "https://app.example.invalid", issuer: "https://id.example.invalid/realm", clientId: "synthetic-web",
  redirectUri: "https://app.example.invalid/oidc/callback", deploymentProfile: "https" as const });
const receipt = (flow: { state: string; browserBinding: string }) => ({ state: flow.state, browserBinding: flow.browserBinding });
function fixture() {
  let now = 0; const store = createTransactionStore(() => now); const manager = createTransactionManager(profile(), store);
  const success = manager.begin(); manager.consume(receipt(success));
  return { store, manager, now: (value: number) => { now = value; } };
}

describe("atomic process-local OIDC store", () => {
  it.each(["origin", "issuer", "clientId", "redirectUri", "deploymentProfile"] as const)("binding rejects wrong %s independently", (field) => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    const context = { ...profile(), [field]: field === "deploymentProfile" ? "local-loopback-http" : field === "clientId" ? "foreign" : "https://foreign.invalid" };
    expect(() => f.store.consume({ stateDigest: transactionDigest(flow.state), bindingDigest: transactionDigest(flow.browserBinding), context }))
      .toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.manager.consume(receipt(flow)); f.manager.consume(receipt(control));
  });
  it.each([299_999, 300_000, 300_001])("expiry boundary at %i ms", (time) => {
    const f = fixture(), flow = f.manager.begin();
    // Unrelated control is created later and is still valid at the target deadline.
    f.now(1_000); const control = f.manager.begin(); f.now(time);
    if (time < 300_000) {
      f.manager.consume(receipt(flow)); expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed");
    } else {
      expect(() => f.manager.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "expired" }));
      expect(f.store.inspect(transactionDigest(flow.state))).toBe("absent");
    }
    f.manager.consume(receipt(control));
  });
  it.each([NaN, Infinity, -1, 0.5, Number.MAX_SAFE_INTEGER])("invalid clock %s releases nothing", (invalid) => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin(); f.now(invalid);
    expect(() => f.manager.consume(receipt(flow))).toThrow(TransactionClockError);
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.now(0); f.manager.consume(receipt(flow)); f.manager.consume(receipt(control));
  });
  it("backward clock fails closed without consuming or extending the deadline", () => {
    const f = fixture(); f.now(100); const flow = f.manager.begin(), control = f.manager.begin(); f.now(99);
    expect(() => f.manager.consume(receipt(flow))).toThrow(TransactionClockError);
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending");
    f.now(100); f.manager.consume(receipt(control)); f.now(300_100);
    expect(() => f.manager.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "expired" }));
  });
  it("requires a clock and sanitizes thrown clock failures", () => {
    expect(() => createTransactionStore(undefined as never)).toThrow(TransactionConfigurationError);
    const store = createTransactionStore(() => { throw new Error("synthetic-private-clock"); });
    expect(() => createTransactionManager(profile(), store).begin()).toThrow("Invalid transaction clock.");
    expect(store.statistics().records).toBe(0); store.close();
  });
  it("sequential replay cannot release a private context twice", () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin(); f.manager.consume(receipt(flow));
    expect(() => f.manager.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "replayed" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed"); f.manager.consume(receipt(control));
  });
  it("same-store competing callbacks have exactly one winner", async () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    const results = await Promise.allSettled(Array.from({ length: 32 }, () => Promise.resolve().then(() => f.manager.consume(receipt(flow)))));
    expect(results.filter((result) => result.status === "fulfilled")).toHaveLength(1);
    const failures = results.filter((result) => result.status === "rejected");
    expect(failures).toHaveLength(31);
    for (const result of failures) expect(result.reason).toMatchObject({ reason: "replayed" });
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed"); f.manager.consume(receipt(control));
  });
  it("post-consumption downstream failure never restores a transaction", () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    expect(() => { f.manager.consume(receipt(flow)); throw new Error("simulated-downstream"); }).toThrow("simulated-downstream");
    expect(() => f.manager.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "replayed" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("consumed"); f.manager.consume(receipt(control));
  });
  it("capacity includes spent tombstones and never evicts a live record", () => {
    const f = fixture(); const flows = Array.from({ length: 127 }, () => f.manager.begin());
    expect(f.store.statistics()).toEqual({ records: 128, pending: 127, closed: false });
    expect(() => f.manager.begin()).toThrow(expect.objectContaining({ reason: "capacity" }));
    expect(f.store.statistics()).toEqual({ records: 128, pending: 127, closed: false });
    f.manager.consume(receipt(flows[0]!));
    expect(() => f.manager.begin()).toThrow(expect.objectContaining({ reason: "capacity" }));
    f.manager.consume(receipt(flows[1]!)); f.now(300_000);
    expect(f.store.sweep()).toBe(128); expect(f.store.statistics().records).toBe(0);
    const fresh = f.manager.begin(); f.manager.consume(receipt(fresh));
  });
  it("sweeps spent, cancelled and expired pending entries, but not later control", () => {
    const f = fixture(), pending = f.manager.begin(), cancelled = f.manager.begin(); f.manager.cancel(receipt(cancelled));
    expect(f.store.inspect(transactionDigest(cancelled.state))).toBe("cancelled");
    f.now(1_000); const control = f.manager.begin(); f.now(300_000);
    expect(f.store.sweep()).toBe(3); expect(f.store.inspect(transactionDigest(pending.state))).toBe("absent");
    expect(f.store.inspect(transactionDigest(cancelled.state))).toBe("absent"); f.manager.consume(receipt(control));
  });
  it("allocation lazily sweeps without sliding existing deadlines", () => {
    const f = fixture(), old = f.manager.begin(); f.now(299_999);
    const control = f.manager.begin(); f.now(300_000); const fresh = f.manager.begin();
    expect(f.store.inspect(transactionDigest(old.state))).toBe("absent");
    f.manager.consume(receipt(control)); f.manager.consume(receipt(fresh));
  });
  it("shutdown and restart fail closed; independent stores do not share authority", () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    const otherStore = createTransactionStore(() => 0), other = createTransactionManager(profile(), otherStore);
    expect(() => other.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.consume(receipt(control));
    f.store.close(); f.store.close(); expect(f.store.statistics()).toEqual({ records: 0, pending: 0, closed: true });
    expect(() => f.manager.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "closed" }));
    expect(() => f.manager.begin()).toThrow(expect.objectContaining({ reason: "closed" }));
    expect(() => other.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    const newFlow = other.begin(); other.consume(receipt(newFlow));
  });
  it.each(["begin", "consume", "cancel", "sweep"] as const)("3D2b-A1 rejects reentrant shutdown during %s without retaining or releasing context", (operation) => {
    let closeOnClock = false;
    const store: ReturnType<typeof createTransactionStore> = createTransactionStore(() => {
      if (closeOnClock) { closeOnClock = false; store.close(); }
      return 0;
    });
    const manager = createTransactionManager(profile(), store);
    const normal = manager.begin(); const consumed = manager.consume(receipt(normal));
    expect(consumed.nonce === normal.nonce).toBe(true);
    expect(store.inspect(transactionDigest(normal.state))).toBe("consumed");
    const pending = manager.begin();
    const operations = {
      begin: () => manager.begin(), consume: () => manager.consume(receipt(pending)),
      cancel: () => manager.cancel(receipt(pending)), sweep: () => store.sweep(),
    };
    closeOnClock = true;
    let result: unknown;
    expect(() => { result = operations[operation](); }).toThrow(expect.objectContaining({ reason: "closed" }));
    expect(result).toBeUndefined();
    expect(store.statistics()).toEqual({ records: 0, pending: 0, closed: true });
    expect(store.inspect(transactionDigest(pending.state))).toBe("absent");
    expect(() => manager.consume(receipt(pending))).toThrow(expect.objectContaining({ reason: "closed" }));
  });
  it.each([null, {}, { stateDigest: "bad" }, { stateDigest: "a".repeat(8192) }])("bounds malformed direct-store claims case %#", (input) => {
    const f = fixture(), flow = f.manager.begin();
    expect(() => f.store.consume(input)).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.consume(receipt(flow));
  });
  it.each([
    { stateDigest: "a".repeat(63) }, { bindingDigest: "z".repeat(64) }, { nonce: "short" },
    { codeVerifier: "A".repeat(42) + "B" }, { codeChallenge: "x".repeat(8192) }, { access_token: "forbidden" },
  ])("malformed allocation case %# cannot insert or evict any record", (change) => {
    const f = fixture(), flow = f.manager.begin(), seed = f.manager.begin();
    const valid = f.manager.consume(receipt(seed));
    const candidate = { stateDigest: transactionDigest(crypto.randomBytes(32).toString("base64url")),
      bindingDigest: transactionDigest(crypto.randomBytes(32).toString("base64url")), context: valid.context,
      nonce: valid.nonce, codeVerifier: valid.codeVerifier, codeChallenge: valid.codeChallenge };
    const before = f.store.statistics();
    expect(() => f.store.put({ ...candidate, ...change })).toThrow(expect.objectContaining({ reason: "invalid_transaction" }));
    expect(f.store.statistics()).toEqual(before); f.manager.consume(receipt(flow));
  });
  it("failed cancellation cannot consume an unrelated flow", () => {
    const f = fixture(), flow = f.manager.begin(), control = f.manager.begin();
    expect(() => f.manager.cancel({ state: flow.state, browserBinding: crypto.randomBytes(32).toString("base64url") })).toThrow("Transaction rejected.");
    expect(f.store.inspect(transactionDigest(flow.state))).toBe("pending"); f.manager.cancel(receipt(flow));
    expect(() => f.manager.consume(receipt(flow))).toThrow(expect.objectContaining({ reason: "replayed" }));
    f.manager.consume(receipt(control));
  });
});
