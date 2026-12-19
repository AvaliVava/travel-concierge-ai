import "server-only";
import { exactRecord, identifier } from "./config.server";
import { createTransactionContext, type TransactionContext } from "./transaction-store.server";

export type ProviderMetadata = Readonly<{
  issuer: string; authorization_endpoint: string; token_endpoint: string; jwks_uri: string;
  authorization_response_iss_parameter_supported: true;
  response_types_supported: readonly string[];
  code_challenge_methods_supported: readonly string[];
  id_token_signing_alg_values_supported: readonly string[];
  token_endpoint_auth_methods_supported: readonly string[];
}>;
export type OidcConfiguration = Readonly<{ context: TransactionContext; metadata: ProviderMetadata }>;
const secrets = new WeakMap<OidcConfiguration, string>();
export class OidcConfigurationError extends Error {
  constructor() { super("Invalid OIDC configuration."); }
}

/** Trusted, injected metadata only; no discovery, environment reads or secret fallback. */
export function createOidcConfiguration(input: unknown): OidcConfiguration {
  try {
    if (!exactRecord(input, ["context", "metadata", "clientSecret"])
      || !identifier(input.clientSecret, 1024)) throw new OidcConfigurationError();
    const context = createTransactionContext(input.context);
    const names = ["issuer", "authorization_endpoint", "token_endpoint", "jwks_uri",
      "authorization_response_iss_parameter_supported", "response_types_supported",
      "code_challenge_methods_supported", "id_token_signing_alg_values_supported", "token_endpoint_auth_methods_supported"];
    if (!exactRecord(input.metadata, names)) throw new OidcConfigurationError();
    const m = input.metadata;
    if (m.issuer !== context.issuer || m.authorization_response_iss_parameter_supported !== true) throw new OidcConfigurationError();
    for (const field of ["authorization_endpoint", "token_endpoint", "jwks_uri"] as const) {
      const value = m[field];
      if (!identifier(value, 2048)) throw new OidcConfigurationError();
      const url = new URL(value), issuer = new URL(context.issuer);
      if (url.href !== value || url.origin !== issuer.origin || url.username || url.password
        || value.includes("?") || value.includes("#")) throw new OidcConfigurationError();
    }
    const requirements = { response_types_supported: "code", code_challenge_methods_supported: "S256",
      id_token_signing_alg_values_supported: "RS256", token_endpoint_auth_methods_supported: "client_secret_basic" };
    for (const [field, required] of Object.entries(requirements)) {
      const value = m[field];
      if (!Array.isArray(value) || value.length > 32 || !value.every((v) => identifier(v, 128)) || !value.includes(required)) {
        throw new OidcConfigurationError();
      }
    }
    const metadata: ProviderMetadata = Object.freeze({ issuer: context.issuer,
      authorization_endpoint: m.authorization_endpoint as string, token_endpoint: m.token_endpoint as string,
      jwks_uri: m.jwks_uri as string, authorization_response_iss_parameter_supported: true,
      response_types_supported: Object.freeze(["code"]), code_challenge_methods_supported: Object.freeze(["S256"]),
      id_token_signing_alg_values_supported: Object.freeze(["RS256"]), token_endpoint_auth_methods_supported: Object.freeze(["client_secret_basic"]),
    });
    const result = Object.freeze({ context, metadata }); secrets.set(result, input.clientSecret); return result;
  } catch { throw new OidcConfigurationError(); }
}

/** Private bridge; never serialize or log the returned credential. */
export function oidcClientSecret(configuration: OidcConfiguration): string {
  const secret = secrets.get(configuration);
  if (!secret) throw new OidcConfigurationError();
  return secret;
}
