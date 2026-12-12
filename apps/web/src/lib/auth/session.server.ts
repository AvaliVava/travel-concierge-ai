import "server-only";
import { EncryptJWT, errors, jwtDecrypt } from "jose";
import {
  type AuthConfiguration, canonicalSecret, exactRecord, identifier, sessionEncryptionKey,
} from "./config.server";

export type IdentityReference = Readonly<{ issuer: string; subject: string; clientId: string }>;
export type IdentitySession = Readonly<{
  v: 1; sid: string; identity: IdentityReference; iat: number; exp: number; csrf: string;
}>;
export type TrustedSessionInput = Readonly<{
  sessionId: string; trustedIdentity: IdentityReference; csrfToken: string;
}>;
export type Clock = () => number;
export type Rejection = "malformed" | "unsupported_format" | "unsupported_version"
  | "expired" | "invalid_session" | "cookie_too_large";

export class SessionRejected extends Error {
  constructor(readonly reason: Rejection) { super("Session rejected."); }
}
export class SessionClockError extends Error {
  constructor() { super("Invalid session clock."); }
}

function time(clock: Clock): number {
  const now = clock();
  if (!Number.isSafeInteger(now) || now < 0 || now > 253402300499) throw new SessionClockError();
  return now;
}

function identity(value: unknown, configuration: AuthConfiguration): value is IdentityReference {
  return exactRecord(value, ["issuer", "subject", "clientId"])
    && value.issuer === configuration.issuer && value.clientId === configuration.clientId
    && identifier(value.subject);
}

function valueFits(value: unknown, configuration: AuthConfiguration): asserts value is string {
  if (typeof value !== "string" || !value) throw new SessionRejected("malformed");
  if (Buffer.byteLength(value, "utf8") > configuration.cookieValueMaxBytes) {
    throw new SessionRejected("cookie_too_large");
  }
  // Compact direct-encryption JWE: empty encrypted-key segment, no cookie escaping/chunking.
  if (!/^[A-Za-z0-9_-]+\.\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(value)) {
    throw new SessionRejected("malformed");
  }
}

/** Caller supplies an already trusted identity; this codec never authenticates one. */
export function createSessionCodec(configuration: AuthConfiguration, clock: Clock) {
  const key = sessionEncryptionKey(configuration);
  if (typeof clock !== "function") throw new SessionClockError();
  return Object.freeze({
    async seal(input: TrustedSessionInput): Promise<string> {
      if (!exactRecord(input, ["sessionId", "trustedIdentity", "csrfToken"])
        || !canonicalSecret(input.sessionId) || !canonicalSecret(input.csrfToken)
        || !identity(input.trustedIdentity, configuration)) throw new SessionRejected("invalid_session");
      const now = time(clock);
      const value = await new EncryptJWT({
        v: 1, sid: input.sessionId, identity: { ...input.trustedIdentity }, csrf: input.csrfToken,
      }).setProtectedHeader({ alg: "dir", enc: "A256GCM", typ: "tc-session+jwe", origin: configuration.origin })
        .setIssuedAt(now).setExpirationTime(now + configuration.sessionLifetimeSeconds).encrypt(key);
      valueFits(value, configuration);
      return value;
    },

    async open(value: unknown): Promise<IdentitySession> {
      valueFits(value, configuration);
      const now = time(clock);
      let decrypted;
      try {
        decrypted = await jwtDecrypt(value, key, {
          keyManagementAlgorithms: ["dir"], contentEncryptionAlgorithms: ["A256GCM"],
          currentDate: new Date(now * 1000), clockTolerance: 0,
          requiredClaims: ["v", "sid", "identity", "iat", "exp", "csrf"],
        });
      } catch (error) {
        if (error instanceof errors.JWTExpired) throw new SessionRejected("expired");
        if (error instanceof errors.JOSEError) throw new SessionRejected("invalid_session");
        throw error;
      }
      const { payload, protectedHeader } = decrypted;
      if (!exactRecord(protectedHeader, ["alg", "enc", "typ", "origin"])
        || protectedHeader.alg !== "dir" || protectedHeader.enc !== "A256GCM"
        || protectedHeader.typ !== "tc-session+jwe" || protectedHeader.origin !== configuration.origin) {
        throw new SessionRejected("unsupported_format");
      }
      if (payload.v !== 1) throw new SessionRejected("unsupported_version");
      if (!exactRecord(payload, ["v", "sid", "identity", "iat", "exp", "csrf"])
        || typeof payload.sid !== "string" || !canonicalSecret(payload.sid)
        || typeof payload.csrf !== "string" || !canonicalSecret(payload.csrf)
        || !identity(payload.identity, configuration)
        || typeof payload.iat !== "number" || !Number.isSafeInteger(payload.iat) || payload.iat < 0
        || typeof payload.exp !== "number" || !Number.isSafeInteger(payload.exp)
        || payload.exp <= payload.iat || payload.exp - payload.iat > configuration.sessionLifetimeSeconds
        || payload.iat > now) throw new SessionRejected("invalid_session");
      if (payload.exp <= now) throw new SessionRejected("expired");
      return Object.freeze({
        v: 1, sid: payload.sid, identity: Object.freeze({ ...payload.identity }),
        iat: payload.iat, exp: payload.exp, csrf: payload.csrf,
      });
    },
  });
}
