import "server-only";
import crypto from "node:crypto";
import { exactRecord } from "./config.server";
import {
  createTransactionContext, transactionDigest, transactionOpaque, TransactionRejected,
  TransactionConfigurationError, type TransactionStore,
} from "./transaction-store.server";

export class TransactionGenerationError extends Error {
  constructor() { super("Transaction generation unavailable."); }
}
function freshValue(): string {
  try {
    const value = crypto.randomBytes(32).toString("base64url");
    if (!transactionOpaque(value)) throw new TransactionGenerationError();
    return value;
  } catch { throw new TransactionGenerationError(); }
}
export function derivePkceChallenge(verifier: unknown): string {
  if (typeof verifier !== "string" || !/^[A-Za-z0-9._~-]{43,128}$/.test(verifier)) {
    throw new TransactionRejected("invalid_transaction");
  }
  return crypto.createHash("sha256").update(verifier, "ascii").digest("base64url");
}
/** Equality only. The future caller must first cryptographically verify the ID token. */
export function assertTransactionNonce(expected: unknown, received: unknown): void {
  if (!transactionOpaque(expected) || !transactionOpaque(received)) throw new TransactionRejected("invalid_transaction");
  if (!crypto.timingSafeEqual(Buffer.from(expected, "base64url"), Buffer.from(received, "base64url"))) {
    throw new TransactionRejected("invalid_transaction");
  }
}

/** All outputs are server-private. This object does not authenticate or mint sessions. */
export function createTransactionManager(contextInput: unknown, store: TransactionStore) {
  const context = createTransactionContext(contextInput);
  if (!store || typeof store.put !== "function" || typeof store.consume !== "function" || typeof store.cancel !== "function") {
    throw new TransactionConfigurationError();
  }
  function receipt(input: unknown) {
    if (!exactRecord(input, ["state", "browserBinding"]) || !transactionOpaque(input.state) || !transactionOpaque(input.browserBinding)) {
      throw new TransactionRejected("invalid_transaction");
    }
    return { stateDigest: transactionDigest(input.state), bindingDigest: transactionDigest(input.browserBinding), context };
  }
  return Object.freeze({
    begin() {
      for (let attempt = 0; attempt < 3; attempt++) {
        const state = freshValue(), nonce = freshValue(), codeVerifier = freshValue(), browserBinding = freshValue();
        const codeChallenge = derivePkceChallenge(codeVerifier);
        if (store.put({ stateDigest: transactionDigest(state), bindingDigest: transactionDigest(browserBinding), context, nonce, codeVerifier, codeChallenge })) {
          return Object.freeze({ state, nonce, codeChallenge, codeChallengeMethod: "S256" as const, browserBinding, context });
        }
      }
      throw new TransactionRejected("collision");
    },
    consume(input: unknown) { return store.consume(receipt(input)); },
    cancel(input: unknown) { store.cancel(receipt(input)); },
  });
}
