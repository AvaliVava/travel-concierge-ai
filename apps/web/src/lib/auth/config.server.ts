import "server-only";

export type DeploymentProfile = "https" | "local-loopback-http";
export type AuthConfiguration = Readonly<{
  origin: string;
  issuer: string;
  clientId: string;
  deploymentProfile: DeploymentProfile;
  sessionLifetimeSeconds: number;
  cookieValueMaxBytes: number;
}>;

const keys = new WeakMap<AuthConfiguration, Uint8Array>();

export class AuthConfigurationError extends Error {
  constructor() { super("Invalid session configuration."); }
}

export function exactRecord(value: unknown, names: readonly string[]): value is Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) return false;
  const prototype = Object.getPrototypeOf(value);
  return (prototype === Object.prototype || prototype === null)
    && Object.keys(value).length === names.length
    && names.every((name) => Object.hasOwn(value, name));
}

export function identifier(value: unknown, limit = 255): value is string {
  return typeof value === "string" && value.length <= limit && /^[!-~]+$/.test(value);
}

export function canonicalSecret(value: unknown): Uint8Array | undefined {
  if (typeof value !== "string" || !/^[A-Za-z0-9_-]{43}$/.test(value)) return undefined;
  const bytes = Buffer.from(value, "base64url");
  return bytes.length === 32 && bytes.toString("base64url") === value ? bytes : undefined;
}

function trustedUrl(value: unknown, origin: boolean, profile: DeploymentProfile): value is string {
  if (!identifier(value, 2048)) return false;
  try {
    const url = new URL(value);
    // URL.search/hash hide empty delimiters; inspect the original canonical input.
    if (url.username || url.password || value.includes("?") || value.includes("#") || url.port === "0") return false;
    if (origin && (url.origin !== value || url.pathname !== "/")) return false;
    if (!origin && url.href !== value && url.origin !== value) return false;
    if (origin && profile === "local-loopback-http" && url.protocol !== "http:") return false;
    return url.protocol === "https:" || (profile === "local-loopback-http"
      && url.protocol === "http:" && ["127.0.0.1", "[::1]"].includes(url.hostname));
  } catch { return false; }
}

/** Explicit configuration only: no environment reads, key generation or discovery. */
export function createAuthConfiguration(input: unknown): AuthConfiguration {
  const names = ["origin", "issuer", "clientId", "deploymentProfile", "sessionKey",
    "sessionLifetimeSeconds", "cookieValueMaxBytes"];
  if (!exactRecord(input, names)) throw new AuthConfigurationError();
  const profile = input.deploymentProfile;
  if (profile !== "https" && profile !== "local-loopback-http") throw new AuthConfigurationError();
  const key = canonicalSecret(input.sessionKey);
  if (!key || !trustedUrl(input.origin, true, profile) || !trustedUrl(input.issuer, false, profile)
    || !identifier(input.clientId) || !Number.isSafeInteger(input.sessionLifetimeSeconds)
    || typeof input.sessionLifetimeSeconds !== "number" || input.sessionLifetimeSeconds < 1
    || input.sessionLifetimeSeconds > 300 || !Number.isSafeInteger(input.cookieValueMaxBytes)
    || typeof input.cookieValueMaxBytes !== "number" || input.cookieValueMaxBytes < 1
    || input.cookieValueMaxBytes > 3800) throw new AuthConfigurationError();
  const configuration = Object.freeze({
    origin: input.origin, issuer: input.issuer, clientId: input.clientId,
    deploymentProfile: profile, sessionLifetimeSeconds: input.sessionLifetimeSeconds,
    cookieValueMaxBytes: input.cookieValueMaxBytes,
  });
  keys.set(configuration, new Uint8Array(key));
  return configuration;
}

/** Internal server-module bridge; copies key bytes and rejects forged config objects. */
export function sessionEncryptionKey(configuration: AuthConfiguration): Uint8Array {
  const key = keys.get(configuration);
  if (!key) throw new AuthConfigurationError();
  return new Uint8Array(key);
}
