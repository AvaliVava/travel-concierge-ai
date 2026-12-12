import { randomBytes } from "node:crypto";
import { EncryptJWT, jwtDecrypt, type JWTPayload } from "jose";
import { describe, expect, it, vi } from "vitest";
import {
  AuthConfigurationError, createAuthConfiguration, sessionEncryptionKey,
} from "../../src/lib/auth/config.server";
import {
  createSessionCodec, SessionClockError, SessionRejected,
} from "../../src/lib/auth/session.server";
import {
  sessionCookieAttributes, sessionCookieDeletion, sessionCookiePolicy,
} from "../../src/lib/auth/cookies.server";

const NOW = 1_800_000_000;
const opaque = () => randomBytes(32).toString("base64url");
function withUserinfo(host: string) {
  const url = new URL("https://" + host);
  url.username = "synthetic";
  url.password = opaque();
  return url.href;
}
const configurationInput = () => ({
  origin: "https://app.example.invalid", issuer: "https://identity.example.invalid/realms/synthetic",
  clientId: "synthetic-web", deploymentProfile: "https", sessionKey: opaque(),
  sessionLifetimeSeconds: 300, cookieValueMaxBytes: 3800,
});

function fixture(changes = {}) {
  const settings = { ...configurationInput(), ...changes };
  const configuration = createAuthConfiguration(settings);
  let now = NOW;
  const codec = createSessionCodec(configuration, () => now);
  const input = {
    sessionId: opaque(), csrfToken: opaque(),
    trustedIdentity: { issuer: settings.issuer, subject: "synthetic-subject", clientId: settings.clientId },
  };
  return { settings, configuration, codec, input, clock: (value: number) => { now = value; } };
}

function claims(f: ReturnType<typeof fixture>): JWTPayload {
  return { v: 1, sid: f.input.sessionId, csrf: f.input.csrfToken,
    identity: { ...f.input.trustedIdentity }, iat: NOW, exp: NOW + 300 };
}

async function encrypted(f: ReturnType<typeof fixture>, payload: Record<string, unknown>, header = {}) {
  // Adversarial fixtures intentionally violate the JWT claim types; only signing is asserted here.
  return new EncryptJWT(payload as JWTPayload).setProtectedHeader({
    alg: "dir", enc: "A256GCM", typ: "tc-session+jwe", origin: f.settings.origin, ...header,
  }).encrypt(Buffer.from(f.settings.sessionKey, "base64url"));
}

describe("explicit server configuration", () => {
  it("copies and hides the key, freezes public configuration, and validates opaque handles", () => {
    const settings = configurationInput();
    const configuration = createAuthConfiguration(settings);
    expect(Object.isFrozen(configuration)).toBe(true);
    expect(JSON.stringify(configuration)).not.toContain(settings.sessionKey);
    const key = sessionEncryptionKey(configuration);
    key.fill(0);
    // A failing assertion must not print even an ephemeral test key.
    expect(Buffer.from(sessionEncryptionKey(configuration)).toString("base64url") === settings.sessionKey).toBe(true);
    expect(() => sessionEncryptionKey({ ...configuration })).toThrow(AuthConfigurationError);
  });

  it.each([undefined, null, {}, [], "configuration", true])("rejects missing/malformed input %j", (input) => {
    expect(() => createAuthConfiguration(input)).toThrow("Invalid session configuration.");
  });

  it.each(Object.keys(configurationInput()))("requires explicit %s", (name) => {
    const settings: Record<string, unknown> = configurationInput();
    delete settings[name];
    expect(() => createAuthConfiguration(settings)).toThrow(AuthConfigurationError);
  });

  it.each([
    { origin: "http://app.example.invalid" }, { origin: "https://app.example.invalid/path" },
    { origin: "https://app.example.invalid/" }, { origin: withUserinfo("app.example.invalid") },
    { origin: "https://app.example.invalid?private=value" }, { origin: "https://app.example.invalid#fragment" },
    { origin: "https://app.example.invalid:0" }, { origin: 42 }, { origin: "not a URL" },
    { issuer: "http://127.0.0.1/realm" }, { issuer: withUserinfo("identity.example.invalid/realm") },
    { issuer: "https://identity.example.invalid/realm?private=value" }, { issuer: "https://identity.example.invalid/#value" },
    { issuer: null }, { clientId: "" }, { clientId: "a b" }, { clientId: 42 },
    { deploymentProfile: "production" }, { deploymentProfile: null },
    { sessionKey: "not-a-secret" }, { sessionKey: opaque() + "=" }, { sessionKey: opaque().slice(1) },
    { sessionKey: "!".repeat(43) }, { sessionKey: null }, { sessionKey: "A".repeat(42) + "B" },
    { sessionLifetimeSeconds: 0 }, { sessionLifetimeSeconds: 301 }, { sessionLifetimeSeconds: "300" },
    { sessionLifetimeSeconds: 1.5 }, { sessionLifetimeSeconds: true }, { sessionLifetimeSeconds: Infinity },
    { cookieValueMaxBytes: 0 }, { cookieValueMaxBytes: 3801 }, { cookieValueMaxBytes: "3800" },
    { cookieValueMaxBytes: 2.5 }, { cookieValueMaxBytes: NaN }, { cookieValueMaxBytes: true },
    { transactionKey: opaque() }, { clientSecret: opaque() },
  ])("rejects invalid configuration case %# without echoing input", (change) => {
    expect(() => createAuthConfiguration({ ...configurationInput(), ...change }))
      .toThrow("Invalid session configuration.");
  });

  it.each([1, 299, 300])("allows an explicit lifetime of %i seconds", (seconds) => {
    expect(fixture({ sessionLifetimeSeconds: seconds }).configuration.sessionLifetimeSeconds).toBe(seconds);
  });

  it.each([
    "https://identity.example.invalid/realms/synthetic?",
    "https://identity.example.invalid/realms/synthetic#",
    "https://identity.example.invalid/realms/synthetic?#",
    "https://identity.example.invalid/realms/synthetic#?",
    "https://identity.example.invalid/realms/synthetic?scope=test",
    "https://identity.example.invalid/realms/synthetic#fragment",
    "https://identity.example.invalid?",
    "https://identity.example.invalid#",
    "https://IDENTITY.example.invalid/realms/synthetic",
    "https://identity.example.invalid:443/realms/synthetic",
    "https://identity.example.invalid/realms/../synthetic",
    "https://identity.example.invalid\\realms\\synthetic",
    "https://identity.example.invalid/realms/synthetic\n",
  ])("L1 rejects issuer delimiters and noncanonical URL case %#", (issuer) => {
    expect(() => createAuthConfiguration({ ...configurationInput(), issuer }))
      .toThrow("Invalid session configuration.");
  });

  it.each([
    "https://identity.example.invalid",
    "https://identity.example.invalid/",
    "https://identity.example.invalid/realms/synthetic",
    "https://identity.example.invalid/realms/synthetic/",
    "https://identity.example.invalid/realms/synthetic%3F%23",
    "https://identity.example.invalid:9443/realms/synthetic",
  ])("L1 preserves an already accepted canonical issuer case %#", (issuer) => {
    expect(createAuthConfiguration({ ...configurationInput(), issuer }).issuer).toBe(issuer);
  });

  it.each(["http://127.0.0.1:3173", "http://[::1]:3173"])("allows only an explicit loopback HTTP profile %s", (origin) => {
    const configuration = createAuthConfiguration({ ...configurationInput(),
      deploymentProfile: "local-loopback-http", origin, issuer: "http://127.0.0.1:8080/realms/synthetic" });
    expect(configuration.origin).toBe(origin);
    expect(sessionCookiePolicy(configuration).secure).toBe(false);
  });

  it.each(["http://localhost:3173", "http://127.0.0.1.foreign.invalid", "http://0.0.0.0", "http://192.0.2.1", "http://127.1", "https://app.example.invalid"])("rejects nonmatching local origins %s", (origin) => {
    expect(() => createAuthConfiguration({ ...configurationInput(), deploymentProfile: "local-loopback-http", origin }))
      .toThrow(AuthConfigurationError);
  });
});

describe("identity-only authenticated sessions", () => {
  it("round-trips the exact schema with real encryption and immutable output", async () => {
    const f = fixture();
    const value = await f.codec.seal(f.input);
    const session = await f.codec.open(value);
    expect(value.split(".")).toHaveLength(5);
    expect(session).toEqual({ v: 1, sid: f.input.sessionId, csrf: f.input.csrfToken,
      identity: f.input.trustedIdentity, iat: NOW, exp: NOW + 300 });
    expect(Object.isFrozen(session)).toBe(true);
    expect(Object.isFrozen(session.identity)).toBe(true);
    expect(value).not.toContain(f.input.trustedIdentity.subject);
    expect(value).not.toContain(f.input.csrfToken);
    expect(value).not.toContain(f.settings.sessionKey);
    expect(value).not.toBe(await f.codec.seal(f.input));
  });

  it("does not infer identity or timestamps from caller fields", async () => {
    const f = fixture();
    for (const input of [{ ...f.input, trustedIdentity: undefined }, { ...f.input, iat: NOW },
      { ...f.input, trustedIdentity: { ...f.input.trustedIdentity, issuer: "https://foreign.invalid" } },
      { ...f.input, trustedIdentity: { ...f.input.trustedIdentity, clientId: "foreign" } },
      { ...f.input, trustedIdentity: { ...f.input.trustedIdentity, subject: "" } },
      { ...f.input, sessionId: "short" }, { ...f.input, csrfToken: "short" }]) {
      await expect(f.codec.seal(input as typeof f.input)).rejects.toMatchObject({ reason: "invalid_session" });
    }
  });

  it.each([-1, 0, 299, 300, 301, 329, 330])("enforces absolute expiry at clock offset %i with no API allowance", async (offset) => {
    const f = fixture();
    const value = await f.codec.seal(f.input);
    f.clock(NOW + offset);
    if (offset < 0) await expect(f.codec.open(value)).rejects.toMatchObject({ reason: "invalid_session" });
    else if (offset >= 300) await expect(f.codec.open(value)).rejects.toMatchObject({ reason: "expired" });
    else expect((await f.codec.open(value)).exp).toBe(NOW + 300);
  });

  it("reading never renews the session and offers no refresh operation", async () => {
    const f = fixture();
    const value = await f.codec.seal(f.input);
    expect(Object.keys(f.codec)).toEqual(["seal", "open"]);
    for (const offset of [1, 150, 299]) {
      f.clock(NOW + offset);
      expect((await f.codec.open(value)).exp).toBe(NOW + 300);
    }
    f.clock(NOW + 300);
    await expect(f.codec.open(value)).rejects.toMatchObject({ reason: "expired" });
  });

  it.each([NaN, Infinity, -1, 1.5, 253402300500])("rejects an invalid injected clock %s as an internal clock error", async (now) => {
    const f = fixture();
    const value = await f.codec.seal(f.input);
    f.clock(now);
    await expect(f.codec.seal(f.input)).rejects.toBeInstanceOf(SessionClockError);
    await expect(f.codec.open(value)).rejects.toBeInstanceOf(SessionClockError);
  });

  it("rejects a wrong key, without revealing cryptographic failure details", async () => {
    const f = fixture();
    const value = await f.codec.seal(f.input);
    await expect(fixture().codec.open(value)).rejects.toThrow("Session rejected.");
  });

  it.each([2, "1", null, true])("rejects authenticated unsupported schema version %j", async (version) => {
    const f = fixture();
    await expect(f.codec.open(await encrypted(f, { ...claims(f), v: version })))
      .rejects.toMatchObject({ reason: "unsupported_version" });
  });

  it.each(["access_token", "id_token", "refresh_token", "code", "code_verifier", "state", "nonce", "accountId"])("rejects authenticated extra field %s", async (field) => {
    const f = fixture();
    await expect(f.codec.open(await encrypted(f, { ...claims(f), [field]: opaque() })))
      .rejects.toMatchObject({ reason: "invalid_session" });
  });

  it.each(["v", "sid", "identity", "iat", "exp", "csrf"])("rejects authenticated missing field %s", async (field) => {
    const f = fixture(); const payload = claims(f); delete payload[field];
    await expect(f.codec.open(await encrypted(f, payload))).rejects.toBeInstanceOf(SessionRejected);
  });

  it.each([
    { iat: String(NOW) }, { iat: NOW + 0.5 }, { iat: true }, { iat: -1 },
    { exp: String(NOW + 300) }, { exp: NOW + 0.5 }, { exp: true },
    { iat: NOW, exp: NOW + 301 }, { iat: NOW + 1, exp: NOW + 301 },
    { iat: NOW + 1, exp: NOW + 1 }, { sid: "bad" }, { csrf: "bad" }, { identity: null },
  ])("rejects authenticated invalid payload case %#", async (change) => {
    const f = fixture();
    await expect(f.codec.open(await encrypted(f, { ...claims(f), ...change })))
      .rejects.toMatchObject({ reason: "invalid_session" });
  });

  it.each([{ subject: "" }, { subject: "has space" }, { subject: "s".repeat(256) },
    { issuer: "https://foreign.invalid" }, { clientId: "foreign" }, { email: "not-approved" }])("rejects authenticated identity mismatch/extra case %#", async (change) => {
    const f = fixture();
    await expect(f.codec.open(await encrypted(f, { ...claims(f), identity: { ...f.input.trustedIdentity, ...change } })))
      .rejects.toMatchObject({ reason: "invalid_session" });
  });

  it.each([{ typ: "JWT" }, { origin: "https://foreign.invalid" }, { kid: "fallback" },
    { jku: "https://foreign.invalid/keys" }, { extra: true }])("rejects authenticated unsupported header case %#", async (header) => {
    const f = fixture();
    await expect(f.codec.open(await encrypted(f, claims(f), header)))
      .rejects.toMatchObject({ reason: "unsupported_format" });
  });

  it("L2 rejects an otherwise valid same-key alternative encryption profile", async () => {
    const f = fixture();
    // A128CBC-HS256 uses the same 256-bit key as the approved A256GCM profile.
    // Only enc differs: claims, time, identity, origin, typ and key are all valid.
    const key = Buffer.from(f.settings.sessionKey, "base64url");
    const header = { alg: "dir", enc: "A128CBC-HS256", typ: "tc-session+jwe", origin: f.settings.origin };
    const value = await new EncryptJWT(claims(f)).setProtectedHeader(header).encrypt(key);
    const decrypted = await jwtDecrypt(value, key, {
      keyManagementAlgorithms: ["dir"], contentEncryptionAlgorithms: ["A128CBC-HS256"],
      currentDate: new Date(NOW * 1000), clockTolerance: 0,
      requiredClaims: ["v", "sid", "identity", "iat", "exp", "csrf"],
    });
    expect(decrypted.payload).toEqual(claims(f));
    expect(decrypted.protectedHeader).toEqual(header);
    // The primary allowlist rejects before the redundant application-header check.
    await expect(f.codec.open(value)).rejects.toMatchObject({ reason: "invalid_session" });
  });

  it.each([null, undefined, 42, "", "not-a-jwe", "a.b.c", "a..b.c.d=", "a..b.c.d e"])("rejects malformed input case %#", async (value) => {
    await expect(fixture().codec.open(value)).rejects.toMatchObject({ reason: "malformed" });
  });

  it.each([0, 2, 3, 4])("rejects corruption in compact segment %i", async (part) => {
    const f = fixture(); const parts = (await f.codec.seal(f.input)).split(".");
    const segment = parts[part]!;
    parts[part] = (segment[0] === "A" ? "B" : "A") + segment.slice(1);
    await expect(f.codec.open(parts.join("."))).rejects.toBeInstanceOf(SessionRejected);
  });

  it("enforces an exact configured budget without truncation or chunks", async () => {
    const f = fixture(); const value = await f.codec.seal(f.input);
    const exact = createSessionCodec(createAuthConfiguration({ ...f.settings, cookieValueMaxBytes: value.length }), () => NOW);
    expect(await exact.seal(f.input)).toHaveLength(value.length);
    expect((await exact.open(value)).sid).toBe(f.input.sessionId);
    const small = createSessionCodec(createAuthConfiguration({ ...f.settings, cookieValueMaxBytes: value.length - 1 }), () => NOW);
    await expect(small.seal(f.input)).rejects.toMatchObject({ reason: "cookie_too_large" });
    await expect(small.open(value)).rejects.toMatchObject({ reason: "cookie_too_large" });
  });

  it("accepts exactly 3800 final bytes and rejects 3801 before decryption", async () => {
    let boundary: ReturnType<typeof fixture> | undefined;
    // Only test-size accounting; actual encryption/decryption remains performed by jose.
    for (let extra = 0; extra < 3 && !boundary; extra++) {
      for (let length = 1800; length < 2000; length++) {
        const f = fixture({ origin: `https://app${"x".repeat(extra)}.example.invalid`,
          issuer: `https://identity.example.invalid/${"r".repeat(length)}`, clientId: "c".repeat(255) });
        f.input.trustedIdentity.subject = "s".repeat(255);
        const header = { alg: "dir", enc: "A256GCM", typ: "tc-session+jwe", origin: f.settings.origin };
        const size = Buffer.from(JSON.stringify(header)).toString("base64url").length
          + Buffer.from(JSON.stringify(claims(f))).toString("base64url").length + 42;
        if (size === 3800) { boundary = f; break; }
      }
    }
    expect(boundary).toBeDefined();
    const f = boundary!; const value = await f.codec.seal(f.input);
    expect(Buffer.byteLength(value)).toBe(3800);
    expect((await f.codec.open(value)).identity).toEqual(f.input.trustedIdentity);
    await expect(f.codec.open(value + "A")).rejects.toMatchObject({ reason: "cookie_too_large" });
    const larger = fixture({ ...f.settings, issuer: f.settings.issuer + "x" });
    larger.input.trustedIdentity.subject = "s".repeat(255);
    await expect(larger.codec.seal(larger.input)).rejects.toMatchObject({ reason: "cookie_too_large" });
  });

  it("uses a shortened configured lifetime without borrowing an API tolerance", async () => {
    const f = fixture({ sessionLifetimeSeconds: 60 }); const value = await f.codec.seal(f.input);
    expect((await f.codec.open(value)).exp).toBe(NOW + 60);
    await expect(f.codec.open(await encrypted(f, claims(f)))).rejects.toMatchObject({ reason: "invalid_session" });
    f.clock(NOW + 60);
    await expect(f.codec.open(value)).rejects.toMatchObject({ reason: "expired" });
  });

  it("does not log secret keys, cookie values, CSRF material or identity", async () => {
    const spies = [vi.spyOn(console, "log"), vi.spyOn(console, "error"), vi.spyOn(console, "warn")];
    const f = fixture(); const value = await f.codec.seal(f.input);
    await f.codec.open(value);
    await expect(f.codec.open(value + "!")).rejects.toThrow("Session rejected.");
    expect(JSON.stringify(f.configuration)).not.toContain(f.settings.sessionKey);
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
  });
});

describe("future cookie policy, without cookie-writing routes", () => {
  it.each(["https", "local-loopback-http"])("matches creation/deletion attributes for %s", async (deploymentProfile) => {
    const f = fixture(deploymentProfile === "https" ? {} : { deploymentProfile, origin: "http://127.0.0.1:3173" });
    const session = await f.codec.open(await f.codec.seal(f.input));
    const policy = sessionCookiePolicy(f.configuration);
    expect(policy).toEqual({ name: deploymentProfile === "https" ? "__Host-tc_session" : "tc_session_local",
      httpOnly: true, sameSite: "lax", path: "/", secure: deploymentProfile === "https" });
    expect(policy).not.toHaveProperty("domain");
    expect(sessionCookieAttributes(f.configuration, session, NOW)).toEqual({ ...policy, maxAge: 300, expires: new Date((NOW + 300) * 1000) });
    expect(sessionCookieAttributes(f.configuration, session, NOW + 299).maxAge).toBe(1);
    expect(sessionCookieDeletion(f.configuration)).toEqual({ ...policy, maxAge: 0, expires: new Date(0) });
    expect(() => sessionCookieAttributes(f.configuration, session, NOW + 300)).toThrow(SessionRejected);
  });
});
