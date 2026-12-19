import "server-only";
import { type AuthConfiguration, sessionEncryptionKey } from "./config.server";
import { createSessionCodec, type Clock } from "./session.server";
import { createTransactionStore, type TransactionClock } from "./transaction-store.server";
import { createTransactionManager } from "./transactions.server";
import { createOidcClient, OidcFailure, type ProviderTransport } from "./oidc-client.server";
import { type OidcConfiguration, oidcClientSecret } from "./oidc-config.server";

export type AuthRuntime = ReturnType<typeof createAuthRuntime>;
/** Explicit owner. No singleton, per-request store, environment or reconfiguration API. */
export function createAuthRuntime(input: Readonly<{
  protocol: OidcConfiguration; session: AuthConfiguration; monotonicClock: TransactionClock;
  sessionClock: Clock; transport: ProviderTransport;
}>) {
  oidcClientSecret(input.protocol); sessionEncryptionKey(input.session);
  const context = input.protocol.context;
  if (context.origin !== input.session.origin || context.issuer !== input.session.issuer
    || context.clientId !== input.session.clientId || context.deploymentProfile !== input.session.deploymentProfile
    || input.session.sessionLifetimeSeconds !== 300 || input.session.cookieValueMaxBytes !== 3800
    || new URL(context.redirectUri).pathname !== "/auth/callback") throw new Error("Invalid authentication runtime.");
  const store = createTransactionStore(input.monotonicClock);
  const manager = createTransactionManager(context, store);
  const codec = createSessionCodec(input.session, input.sessionClock);
  const protocol = createOidcClient(input.protocol, input.transport, input.sessionClock);
  let closed = false; let exchanges = 0;
  function assertOpen() { if (closed) throw new OidcFailure("unavailable"); }
  return Object.freeze({ context, configuration: input.session, store, manager, codec, protocol,
    clock: input.sessionClock, assertOpen,
    enterExchange() {
      assertOpen(); if (exchanges >= 4) throw new OidcFailure("unavailable"); exchanges++;
      let released = false;
      return () => { if (!released) { released = true; exchanges--; } };
    },
    close() { closed = true; store.close(); },
  });
}
