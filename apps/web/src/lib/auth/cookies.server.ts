import "server-only";
import { type AuthConfiguration, sessionEncryptionKey } from "./config.server";
import { type IdentitySession, SessionRejected } from "./session.server";

/** Attribute policy only; no browser/Next cookie reads or writes. */
export function sessionCookiePolicy(configuration: AuthConfiguration) {
  sessionEncryptionKey(configuration);
  return Object.freeze({
    name: configuration.deploymentProfile === "https" ? "__Host-tc_session" : "tc_session_local",
    httpOnly: true as const, sameSite: "lax" as const, path: "/" as const,
    secure: configuration.deploymentProfile === "https",
  });
}

export function sessionCookieAttributes(configuration: AuthConfiguration, session: IdentitySession, now: number) {
  if (!Number.isSafeInteger(now) || now < 0 || now > 253402300499
    || !Number.isSafeInteger(session.iat) || session.iat < 0 || !Number.isSafeInteger(session.exp)
    || session.iat > now || session.exp <= now || session.exp <= session.iat
    || session.exp - session.iat > configuration.sessionLifetimeSeconds) throw new SessionRejected("invalid_session");
  return Object.freeze({ ...sessionCookiePolicy(configuration), maxAge: session.exp - now, expires: new Date(session.exp * 1000) });
}

export function sessionCookieDeletion(configuration: AuthConfiguration) {
  return Object.freeze({ ...sessionCookiePolicy(configuration), maxAge: 0, expires: new Date(0) });
}
