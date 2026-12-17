import "server-only";
import crypto from "node:crypto";
import { canonicalSecret, exactRecord, identifier } from "./config.server";

export const TRANSACTION_TTL_MS = 300_000;
export const TRANSACTION_CAPACITY = 128;
export type TransactionClock = () => number;
export type TransactionContext = Readonly<{
  origin: string; issuer: string; clientId: string; redirectUri: string;
  deploymentProfile: "https" | "local-loopback-http";
}>;
export type TransactionReason = "invalid_transaction" | "expired" | "replayed" | "capacity" | "collision" | "closed";
export class TransactionRejected extends Error {
  constructor(readonly reason: TransactionReason) { super("Transaction rejected."); }
}
export class TransactionConfigurationError extends Error {
  constructor() { super("Invalid transaction configuration."); }
}
export class TransactionClockError extends Error {
  constructor() { super("Invalid transaction clock."); }
}
export function transactionOpaque(value: unknown): value is string {
  return typeof value === "string" && canonicalSecret(value) !== undefined;
}
function digestValue(value: unknown): value is string {
  return typeof value === "string" && /^[a-f0-9]{64}$/.test(value);
}
export function transactionDigest(value: unknown): string {
  if (!transactionOpaque(value)) throw new TransactionRejected("invalid_transaction");
  return crypto.createHash("sha256").update(value, "ascii").digest("hex");
}

function contextFields(input: unknown): TransactionContext {
  if (!exactRecord(input, ["origin", "issuer", "clientId", "redirectUri", "deploymentProfile"])
    || !identifier(input.origin, 2048) || !identifier(input.issuer, 2048)
    || !identifier(input.redirectUri, 2048) || !identifier(input.clientId)
    || (input.deploymentProfile !== "https" && input.deploymentProfile !== "local-loopback-http")) {
    throw new TransactionConfigurationError();
  }
  return Object.freeze({ origin: input.origin, issuer: input.issuer, clientId: input.clientId,
    redirectUri: input.redirectUri, deploymentProfile: input.deploymentProfile });
}
/** Validates scalars only; never accesses the application-session key bridge. */
export function createTransactionContext(raw: unknown): TransactionContext {
  const input = contextFields(raw);
  try {
    const urls = [input.origin, input.issuer, input.redirectUri].map((value) => {
      const url = new URL(value);
      const loopback = ["127.0.0.1", "[::1]"].includes(url.hostname);
      if (url.username || url.password || value.includes("?") || value.includes("#") || url.port === "0"
        || (url.href !== value && url.origin !== value)
        || !(url.protocol === "https:" || (input.deploymentProfile === "local-loopback-http" && url.protocol === "http:" && loopback))) {
        throw new TransactionConfigurationError();
      }
      return url;
    });
    const [origin, , redirect] = urls;
    if (!origin || !redirect || origin.origin !== input.origin || redirect.href !== input.redirectUri
      || redirect.origin !== input.origin
      || (input.deploymentProfile === "local-loopback-http" && origin.protocol !== "http:")) {
      throw new TransactionConfigurationError();
    }
  } catch { throw new TransactionConfigurationError(); }
  return input;
}

function sameContext(a: TransactionContext, b: TransactionContext): boolean {
  return a.origin === b.origin
    && a.issuer === b.issuer
    && a.clientId === b.clientId
    && a.redirectUri === b.redirectUri
    && a.deploymentProfile === b.deploymentProfile;
}
function sameDigest(a: string, b: string): boolean {
  return crypto.timingSafeEqual(Buffer.from(a, "hex"), Buffer.from(b, "hex"));
}
export type PrivateTransaction = Readonly<{
  context: TransactionContext; nonce: string; codeVerifier: string; codeChallenge: string;
}>;
export type TransactionCandidate = Readonly<{
  stateDigest: string; bindingDigest: string; context: TransactionContext;
  nonce: string; codeVerifier: string; codeChallenge: string;
}>;
export type TransactionClaim = Readonly<{
  stateDigest: string; bindingDigest: string; context: TransactionContext;
}>;
type Status = "pending" | "consumed" | "cancelled";
type Entry = {
  bindingDigest: string; context: TransactionContext; deadline: number;
  status: Status; privateContext: PrivateTransaction | undefined;
};
function expired(entry: Entry, now: number): boolean { return now >= entry.deadline; }
function claim(input: unknown): TransactionClaim {
  if (!exactRecord(input, ["stateDigest", "bindingDigest", "context"])
    || !digestValue(input.stateDigest) || !digestValue(input.bindingDigest)) throw new TransactionRejected("invalid_transaction");
  // Correlation compares each bounded scalar to the already validated stored profile.
  return { stateDigest: input.stateDigest, bindingDigest: input.bindingDigest, context: contextFields(input.context) };
}

export type TransactionStore = Readonly<{
  put(input: unknown): boolean;
  consume(input: unknown): PrivateTransaction;
  cancel(input: unknown): void;
  sweep(): number;
  close(): void;
  inspect(stateDigest: string): Status | "absent";
  statistics(): Readonly<{ records: number; pending: number; closed: boolean }>;
}>;

/** Atomic only for callers sharing this exact object, on this JS event loop. */
export function createTransactionStore(clock: TransactionClock): TransactionStore {
  if (typeof clock !== "function") throw new TransactionConfigurationError();
  const entries = new Map<string, Entry>();
  let closed = false;
  let previous = 0;
  function now(): number {
    if (closed) throw new TransactionRejected("closed");
    let value;
    try { value = clock(); } catch { throw new TransactionClockError(); }
    // The injected clock may reenter lifecycle code and close this store.
    if (closed) throw new TransactionRejected("closed");
    if (!Number.isSafeInteger(value) || value < previous || value < 0 || value > Number.MAX_SAFE_INTEGER - TRANSACTION_TTL_MS) {
      throw new TransactionClockError();
    }
    previous = value;
    return value;
  }
  function sweepAt(time: number): number {
    let count = 0;
    for (const [key, entry] of entries) if (expired(entry, time)) { entries.delete(key); count++; }
    return count;
  }
  function transition(raw: unknown, status: "consumed" | "cancelled"): PrivateTransaction {
    const input = claim(raw);
    const time = now();
    const entry = entries.get(input.stateDigest);
    if (!entry || !sameDigest(entry.bindingDigest, input.bindingDigest) || !sameContext(entry.context, input.context)) {
      throw new TransactionRejected("invalid_transaction");
    }
    if (expired(entry, time)) { entries.delete(input.stateDigest); throw new TransactionRejected("expired"); }
    if (entry.status !== "pending" || !entry.privateContext) throw new TransactionRejected("replayed");
    const result = entry.privateContext;
    // No await or external call between validation and this terminal transition.
    entries.set(input.stateDigest, { ...entry, status, privateContext: undefined });
    return result;
  }
  return Object.freeze({
    put(raw: unknown): boolean {
      if (!exactRecord(raw, ["stateDigest", "bindingDigest", "context", "nonce", "codeVerifier", "codeChallenge"])
        || !digestValue(raw.stateDigest) || !digestValue(raw.bindingDigest)
        || !transactionOpaque(raw.nonce) || !transactionOpaque(raw.codeVerifier) || !transactionOpaque(raw.codeChallenge)) {
        throw new TransactionRejected("invalid_transaction");
      }
      const context = createTransactionContext(raw.context);
      const time = now();
      sweepAt(time);
      if (entries.has(raw.stateDigest)) return false;
      if (entries.size >= TRANSACTION_CAPACITY) throw new TransactionRejected("capacity");
      const privateContext = Object.freeze({ context, nonce: raw.nonce, codeVerifier: raw.codeVerifier, codeChallenge: raw.codeChallenge });
      entries.set(raw.stateDigest, { bindingDigest: raw.bindingDigest, context, deadline: time + TRANSACTION_TTL_MS,
        status: "pending", privateContext });
      return true;
    },
    consume(raw: unknown) { return transition(raw, "consumed"); },
    cancel(raw: unknown) { transition(raw, "cancelled"); },
    sweep() { return sweepAt(now()); },
    close() { closed = true; entries.clear(); },
    inspect(stateDigest: string) {
      if (!digestValue(stateDigest)) throw new TransactionRejected("invalid_transaction");
      return entries.get(stateDigest)?.status ?? "absent";
    },
    statistics() { return Object.freeze({ records: entries.size, pending: [...entries.values()].filter((e) => e.status === "pending").length, closed }); },
  });
}
