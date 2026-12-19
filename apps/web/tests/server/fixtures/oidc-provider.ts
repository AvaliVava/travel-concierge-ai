import crypto from "node:crypto";
import { exportJWK, exportPKCS8, importPKCS8, generateKeyPair, SignJWT, type JWTPayload } from "jose";
import { createAuthConfiguration } from "../../../src/lib/auth/config.server";
import { createOidcConfiguration } from "../../../src/lib/auth/oidc-config.server";
import { createAuthRuntime } from "../../../src/lib/auth/auth-runtime.server";
import { createAuthenticationHandlers } from "../../../src/lib/auth/auth-handlers.server";
import { derivePkceChallenge } from "../../../src/lib/auth/transactions.server";

export const NOW = 1_800_000_000;
export const ORIGIN = "https://app.example.invalid";
export const ISSUER = "https://identity.example.invalid/realms/synthetic";
export const CLIENT = "synthetic-web";
export const opaque = () => crypto.randomBytes(32).toString("base64url");
let keys: ReturnType<typeof generateKeyPair> | undefined;
const rsa = () => keys ??= generateKeyPair("RS256", { modulusLength: 2048, extractable: true });
export const takeCookie = (response: Response) => response.headers.get("set-cookie")!.split(";")[0]!;

export async function fixture(options: { origin?: string } = {}) {
  const origin = options.origin ?? ORIGIN;
  const deploymentProfile = origin.startsWith("http:") ? "local-loopback-http" : "https";
  const pair = await rsa(); const jwk = { ...await exportJWK(pair.publicKey), kid: "synthetic-key", alg: "RS256", use: "sig" };
  const context = { origin, issuer: ISSUER, clientId: CLIENT, redirectUri: origin + "/auth/callback", deploymentProfile };
  const metadata = { issuer: ISSUER, authorization_endpoint: ISSUER + "/authorize", token_endpoint: ISSUER + "/token", jwks_uri: ISSUER + "/jwks",
    authorization_response_iss_parameter_supported: true, response_types_supported: ["code"], code_challenge_methods_supported: ["S256"],
    id_token_signing_alg_values_supported: ["RS256"], token_endpoint_auth_methods_supported: ["client_secret_basic"] };
  const secret = opaque(), sessionKey = opaque();
  const protocol = createOidcConfiguration({ context, metadata, clientSecret: secret });
  const sessionConfiguration = createAuthConfiguration({ origin, issuer: ISSUER, clientId: CLIENT,
    deploymentProfile, sessionKey, sessionLifetimeSeconds: 300, cookieValueMaxBytes: 3800 });
  let now = NOW, monotonic = 0;
  const codes = new Map<string, { nonce: string; challenge: string; used: boolean }>();
  const requests: { url: string; method: string | undefined; body: URLSearchParams; headers: Headers; redirect: RequestRedirect | undefined }[] = [];
  const controls: {
    claims: Record<string, unknown>; omit: string[]; algorithm: string; wrongKey: boolean; kid: string;
    status: number; missingIdToken: boolean; wrongClientSecret: boolean;
    rawToken: string | undefined; custom: ((url: string, init: RequestInit) => Promise<Response>) | undefined;
    tokenResponse: ((response: Response, signal: RequestInit["signal"]) => Promise<Response>) | undefined;
    beforeToken: (() => void) | undefined;
  } = { claims: {}, omit: [], algorithm: "RS256", wrongKey: false, kid: "synthetic-key", status: 200,
    missingIdToken: false, wrongClientSecret: false, rawToken: undefined, custom: undefined, tokenResponse: undefined, beforeToken: undefined };
  async function transport(url: string, init: RequestInit): Promise<Response> {
    const body = new URLSearchParams(await new Request(url, init).text()), headers = new Headers(init.headers);
    requests.push({ url, method: init.method, body, headers, redirect: init.redirect });
    if (controls.custom) return controls.custom(url, init);
    if (url === metadata.jwks_uri) return Response.json({ keys: [{ ...jwk, alg: controls.algorithm }] });
    if (url !== metadata.token_endpoint) throw new Error("Unexpected fixture endpoint.");
    if (controls.status !== 200) return Response.json({ error: "server_error", error_description: "synthetic-private-provider-diagnostic" }, { status: controls.status });
    const authorization = headers.get("authorization") ?? "";
    const credentials = authorization.startsWith("Basic ") ? Buffer.from(authorization.slice(6), "base64").toString("utf8").split(":")
      .map((part) => decodeURIComponent(part.replace(/\+/g, " "))) : [];
    if (credentials.length !== 2 || credentials[0] !== CLIENT || credentials[1] !== (controls.wrongClientSecret ? "foreign" : secret)) {
      return Response.json({ error: "invalid_client" }, { status: 401 });
    }
    const code = codes.get(body.get("code") ?? "");
    if (!code || code.used || body.get("grant_type") !== "authorization_code" || body.get("redirect_uri") !== context.redirectUri
      || derivePkceChallenge(body.get("code_verifier")) !== code.challenge) return Response.json({ error: "invalid_grant" }, { status: 400 });
    code.used = true;
    const claims: Record<string, unknown> = { iss: ISSUER, sub: "synthetic-subject", aud: CLIENT, azp: CLIENT,
      iat: now, exp: now + 300, nonce: code.nonce, ...controls.claims };
    for (const key of controls.omit) delete claims[key];
    const signingKey = controls.wrongKey ? (await generateKeyPair("RS256")).privateKey
      : controls.algorithm === "RS512" ? await importPKCS8(await exportPKCS8(pair.privateKey), "RS512") : pair.privateKey;
    // Test-only adversarial claim values: real signing, no verification mock.
    const token = controls.rawToken ?? await new SignJWT(claims as JWTPayload).setProtectedHeader({ alg: controls.algorithm, kid: controls.kid, typ: "JWT" }).sign(signingKey);
    controls.beforeToken?.();
    const response = Response.json({ access_token: "synthetic-discard-only", refresh_token: "synthetic-discard-only-refresh", token_type: "Bearer", expires_in: 300,
      ...(controls.missingIdToken ? {} : { id_token: token }) });
    return controls.tokenResponse ? controls.tokenResponse(response, init.signal) : response;
  }
  const runtime = createAuthRuntime({ protocol, session: sessionConfiguration, transport, monotonicClock: () => monotonic, sessionClock: () => now });
  const handlers = createAuthenticationHandlers(runtime);
  async function start() {
    const response = await handlers.login(new Request(origin + "/auth/login", { method: "POST",
      headers: { Origin: origin, "Content-Type": "application/x-www-form-urlencoded" }, body: "" }));
    if (response.status !== 303) throw new Error("Fixture login did not start.");
    const authorization = new URL(response.headers.get("location")!);
    const code = opaque(); codes.set(code, { nonce: authorization.searchParams.get("nonce")!, challenge: authorization.searchParams.get("code_challenge")!, used: false });
    const callback = new URL(context.redirectUri);
    callback.search = new URLSearchParams({ code, state: authorization.searchParams.get("state")!, iss: ISSUER }).toString();
    return { response, authorization, callback, cookie: takeCookie(response), code };
  }
  const callbackRequest = (flow: Awaited<ReturnType<typeof start>>) => new Request(flow.callback, { headers: { Cookie: flow.cookie } });
  return { context, metadata, secret, protocol, sessionConfiguration, runtime, handlers, controls, requests, codes, start, callbackRequest,
    verificationJwk: () => ({ ...jwk, alg: controls.algorithm }),
    time: (seconds: number, milliseconds = (seconds - NOW) * 1000) => { now = seconds; monotonic = milliseconds; },
    tokenCalls: () => requests.filter((r) => r.url === metadata.token_endpoint).length,
  };
}
export type Fixture = Awaited<ReturnType<typeof fixture>>;
