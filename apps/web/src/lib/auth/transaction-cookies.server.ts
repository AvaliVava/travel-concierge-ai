import "server-only";
import { createTransactionContext, transactionOpaque, TransactionRejected } from "./transaction-store.server";

/** Policy only. No request/response, cookie jar, session key or automatic cleanup. */
export function transactionCookiePolicy(contextInput: unknown) {
  const context = createTransactionContext(contextInput);
  return Object.freeze({ name: context.deploymentProfile === "https" ? "__Host-tc_oidc_transaction" : "tc_oidc_transaction_local",
    httpOnly: true as const, sameSite: "lax" as const, path: "/" as const, secure: context.deploymentProfile === "https" });
}
export function transactionCookieAttributes(contextInput: unknown, binding: unknown) {
  if (!transactionOpaque(binding)) throw new TransactionRejected("invalid_transaction");
  return Object.freeze({ ...transactionCookiePolicy(contextInput), value: binding, maxAge: 300 });
}
/** Future adapters may apply this only after correlating the flow being cleared. */
export function transactionCookieDeletion(contextInput: unknown) {
  return Object.freeze({ ...transactionCookiePolicy(contextInput), maxAge: 0, expires: new Date(0) });
}
