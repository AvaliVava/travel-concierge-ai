import "server-only";
import * as client from "openid-client";
import { decodeProtectedHeader } from "jose";
import { identifier } from "./config.server";
import { callbackParameters } from "./auth-http.server";
import { oidcClientSecret, type OidcConfiguration } from "./oidc-config.server";
import { assertTransactionNonce } from "./transactions.server";
import type { PrivateTransaction } from "./transaction-store.server";
import type { Clock, IdentityReference } from "./session.server";

export const OIDC_OPERATION_TIMEOUT_MS = 5000;
export const OIDC_TOTAL_TIMEOUT_MS = 10000;
export const OIDC_RESPONSE_MAX_BYTES = 65536;
export type ProviderTransport = (url: string, init: RequestInit) => Promise<Response>;
export class OidcFailure extends Error {
  constructor(readonly reason: "provider_response" | "timeout" | "unavailable") { super("Authentication could not be completed."); }
}
class OidcAdapterFailure extends Error {
  // Deliberate redaction boundary: retain no untrusted library/transport cause.
  constructor() { super("Authentication adapter failure."); }
}

function seconds(clock: Clock): number {
  const value = clock();
  if (!Number.isSafeInteger(value) || value < 0 || value > 253402300499) throw new Error("Invalid authentication clock.");
  return value;
}

/** Every explicit exchange gets bounded transport and an ephemeral library configuration. */
export function createOidcClient(configuration: OidcConfiguration, transport: ProviderTransport, clock: Clock) {
  const secret = oidcClientSecret(configuration);
  if (typeof transport !== "function" || typeof clock !== "function") throw new Error("Invalid OIDC adapter.");
  const { context, metadata } = configuration;
  function libraryConfiguration() {
    const c = new client.Configuration({ ...metadata,
      response_types_supported: [...metadata.response_types_supported],
      code_challenge_methods_supported: [...metadata.code_challenge_methods_supported],
      id_token_signing_alg_values_supported: ["RS256"],
      token_endpoint_auth_methods_supported: ["client_secret_basic"],
    }, context.clientId, { id_token_signed_response_alg: "RS256", [client.clockTolerance]: 0,
      [client.clockSkew]: seconds(clock) - Math.floor(Date.now() / 1000),
    }, client.ClientSecretBasic(secret));
    c.timeout = OIDC_OPERATION_TIMEOUT_MS / 1000;
    if (context.deploymentProfile === "local-loopback-http" && new URL(context.issuer).protocol === "http:") client.allowInsecureRequests(c);
    client.enableNonRepudiationChecks(c);
    return c;
  }
  return Object.freeze({
    authorizationUrl(flow: Readonly<{ state: string; nonce: string; codeChallenge: string }>): string {
      return client.buildAuthorizationUrl(libraryConfiguration(), {
        response_type: "code", response_mode: "query", scope: "openid", redirect_uri: context.redirectUri,
        state: flow.state, nonce: flow.nonce, code_challenge: flow.codeChallenge, code_challenge_method: "S256",
      }).href;
    },
    async exchange(callback: URL, transaction: PrivateTransaction): Promise<IdentityReference> {
      const params = callbackParameters(callback);
      if (callback.origin + callback.pathname !== context.redirectUri || params.get("iss") !== context.issuer
        || !params.has("code") || Object.entries(context).some(([key, value]) => transaction.context[key as keyof typeof context] !== value)) {
        throw new OidcFailure("provider_response");
      }
      const c = libraryConfiguration();
      const total = new AbortController();
      let operationTimedOut = false;
      let internalTransportFailure = false;
      const totalTimer = setTimeout(() => total.abort(), OIDC_TOTAL_TIMEOUT_MS);
      let rejectTotal: (reason: Error) => void = () => {};
      const overallDeadline = new Promise<never>((_, reject) => { rejectTotal = reject; });
      const onTotalAbort = () => rejectTotal(new OidcFailure("timeout"));
      total.signal.addEventListener("abort", onTotalAbort, { once: true });
      c[client.customFetch] = async (input, init) => {
        const url = String(input);
        if (url !== metadata.token_endpoint && url !== metadata.jwks_uri) throw new OidcFailure("provider_response");
        if ((url === metadata.token_endpoint && init.method !== "POST") || (url === metadata.jwks_uri && init.method !== "GET")) throw new OidcFailure("provider_response");
        const operation = new AbortController();
        const abort = () => operation.abort();
        total.signal.addEventListener("abort", abort, { once: true });
        if (total.signal.aborted) operation.abort();
        let rejectTimeout: (reason: Error) => void = () => {};
        const timeout = new Promise<never>((_, reject) => { rejectTimeout = reject; });
        const onAbort = () => { operationTimedOut = true; rejectTimeout(new OidcFailure("timeout")); };
        operation.signal.addEventListener("abort", onAbort, { once: true });
        if (operation.signal.aborted) onAbort();
        const timer = setTimeout(abort, OIDC_OPERATION_TIMEOUT_MS);
        let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
        let response: Response | undefined;
        let cancellationRequested = false;
        const cancelResponseBody = () => {
          const resource = reader ?? response?.body;
          if (!resource || cancellationRequested) return;
          cancellationRequested = true;
          // Cleanup must not replace the original rejection, even for a broken
          // injected stream. Do not drain rejected or late-arriving responses.
          try { void resource.cancel().catch(() => {}); } catch { /* preserve the original outcome */ }
        };
        const fetchAndRead = async () => {
          const { body, ...options } = init;
          const requestBody = body instanceof Uint8Array ? new Uint8Array(body).buffer : body;
          response = await transport(url, { ...options, ...(requestBody === undefined ? {} : { body: requestBody }), redirect: "error", signal: operation.signal });
          if (operation.signal.aborted) { cancelResponseBody(); throw new OidcFailure("timeout"); }
          if (response.redirected || (response.status >= 300 && response.status < 400)) throw new OidcFailure("provider_response");
          const length = response.headers.get("content-length");
          if (length !== null && (!/^\d+$/.test(length) || Number(length) > OIDC_RESPONSE_MAX_BYTES)) throw new OidcFailure("provider_response");
          reader = response.body?.getReader(); const parts: Uint8Array[] = []; let size = 0;
          if (reader) for (;;) {
            const { value, done } = await reader.read(); if (done) break;
            size += value.byteLength; if (size > OIDC_RESPONSE_MAX_BYTES) throw new OidcFailure("provider_response");
            parts.push(value);
          }
          if (operation.signal.aborted) throw new OidcFailure("timeout");
          return new Response(Buffer.concat(parts), { status: response.status, headers: response.headers });
        };
        try { return await Promise.race([fetchAndRead(), timeout]); }
        catch (error) {
          if (operation.signal.aborted) throw new OidcFailure("timeout");
          if (error instanceof OidcFailure) throw error;
          if (error instanceof TypeError) throw new OidcFailure("provider_response");
          internalTransportFailure = true;
          throw error;
        } finally {
          clearTimeout(timer); total.signal.removeEventListener("abort", abort);
          operation.signal.removeEventListener("abort", onAbort);
          cancelResponseBody();
        }
      };
      try {
        const tokens = await Promise.race([client.authorizationCodeGrant(c, callback, {
          expectedState: params.get("state")!, expectedNonce: transaction.nonce,
          pkceCodeVerifier: transaction.codeVerifier, idTokenExpected: true,
        }), overallDeadline]);
        if (total.signal.aborted || operationTimedOut) throw new OidcFailure("timeout");
        if (typeof tokens.id_token !== "string" || tokens.id_token.length > 8192) throw new OidcFailure("provider_response");
        const header = decodeProtectedHeader(tokens.id_token);
        if (header.alg !== "RS256" || !identifier(header.kid, 128)
          || Object.keys(header).some((key) => !["alg", "kid", "typ"].includes(key))
          || (header.typ !== undefined && header.typ !== "JWT")) throw new OidcFailure("provider_response");
        const claims = tokens.claims(); const now = seconds(clock);
        if (!claims || claims.iss !== context.issuer || !identifier(claims.sub)
          || !(claims.aud === context.clientId || (Array.isArray(claims.aud) && claims.aud.length === 1 && claims.aud[0] === context.clientId))
          || (claims.azp !== undefined && claims.azp !== context.clientId)
          || typeof claims.iat !== "number" || !Number.isSafeInteger(claims.iat) || claims.iat < 0 || claims.iat > now
          || typeof claims.exp !== "number" || !Number.isSafeInteger(claims.exp) || claims.exp <= now || claims.exp <= claims.iat
          || (claims.nbf !== undefined && (typeof claims.nbf !== "number" || !Number.isSafeInteger(claims.nbf) || claims.nbf < 0 || claims.nbf > now || claims.nbf >= claims.exp))) {
          throw new OidcFailure("provider_response");
        }
        assertTransactionNonce(transaction.nonce, claims.nonce);
        return Object.freeze({ issuer: context.issuer, subject: claims.sub, clientId: context.clientId });
      } catch (error) {
        if (total.signal.aborted || operationTimedOut) throw new OidcFailure("timeout");
        if (internalTransportFailure) throw new OidcAdapterFailure();
        if (error instanceof OidcFailure) throw error;
        if (error instanceof client.ClientError || error instanceof client.AuthorizationResponseError
          || error instanceof client.ResponseBodyError || error instanceof client.WWWAuthenticateChallengeError) throw new OidcFailure("provider_response");
        throw error;
      } finally { clearTimeout(totalTimer); total.signal.removeEventListener("abort", onTotalAbort); }
    },
  });
}
