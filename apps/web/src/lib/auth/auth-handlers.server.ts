import "server-only";
import crypto from "node:crypto";
import type { AuthRuntime } from "./auth-runtime.server";
import { AuthHttpError, authHeaders, callbackParameters, cookie, csrf, form, requireOrigin, responseId, serializeCookie, target } from "./auth-http.server";
import { sessionCookieAttributes, sessionCookieDeletion, sessionCookiePolicy } from "./cookies.server";
import { transactionCookieAttributes, transactionCookiePolicy } from "./transaction-cookies.server";
import { SessionRejected } from "./session.server";
import { TransactionRejected } from "./transaction-store.server";
import { OidcFailure } from "./oidc-client.server";

/** Request/Response factories only. No exported Next.js routes or runtime discovery. */
export function createAuthenticationHandlers(runtime: AuthRuntime) {
  const sessionName = sessionCookiePolicy(runtime.configuration).name;
  const transactionName = transactionCookiePolicy(runtime.context).name;
  async function session(request: Request) {
    const value = cookie(request, sessionName); if (!value) return undefined;
    try { return await runtime.codec.open(value); }
    catch (error) { if (error instanceof SessionRejected) return undefined; throw error; }
  }
  function redirect(path: string, headers: Headers): Response {
    headers.set("Location", path); return new Response(null, { status: 303, headers });
  }
  function errorResponse(error: unknown, id: string, kind: string): Response {
    let status = 500, code = "internal_error";
    if (error instanceof AuthHttpError) { status = error.status; code = error.code; }
    else if (error instanceof TransactionRejected) {
      status = ["capacity", "closed", "collision"].includes(error.reason) ? 503 : 400;
      code = status === 503 ? "authentication_unavailable" : "invalid_callback";
    } else if (error instanceof OidcFailure) {
      status = error.reason === "timeout" ? 504 : error.reason === "unavailable" ? 503 : 502;
      code = error.reason === "unavailable" ? "authentication_unavailable" : "authentication_failed";
    }
    const headers = authHeaders(id); headers.set("Content-Type", "application/json");
    if (status === 405) headers.set("Allow", kind === "callback" ? "GET" : "GET, POST");
    return new Response(JSON.stringify({ error: { code, message: "Authentication request could not be completed." }, request_id: id }), { status, headers });
  }
  async function execute(request: Request, kind: "login" | "callback" | "logout"): Promise<Response> {
    const id = responseId(), headers = authHeaders(id);
    try {
      runtime.assertOpen();
      const url = target(request, runtime.context, "/auth/" + kind);
      if (kind === "callback") {
        if (request.method !== "GET") throw new AuthHttpError(405, "method_not_allowed");
        const params = callbackParameters(url);
        if (params.get("iss") !== runtime.context.issuer) throw new AuthHttpError(400, "invalid_callback");
        const receipt = { state: params.get("state"), browserBinding: cookie(request, transactionName) };
        if (params.has("error")) {
          runtime.manager.cancel(receipt);
          return redirect("/auth/login", headers);
        }
        const release = runtime.enterExchange();
        try {
          const transaction = runtime.manager.consume(receipt);
          const identity = await runtime.protocol.exchange(url, transaction);
          runtime.assertOpen();
          const value = await runtime.codec.seal({ trustedIdentity: identity,
            sessionId: crypto.randomBytes(32).toString("base64url"), csrfToken: crypto.randomBytes(32).toString("base64url") });
          const verified = await runtime.codec.open(value); runtime.assertOpen();
          headers.append("Set-Cookie", serializeCookie(value, sessionCookieAttributes(runtime.configuration, verified, runtime.clock())));
          // Deliberately do not clear the fixed-name transaction cookie on a callback.
          return redirect("/account", headers);
        } finally { release(); }
      }
      if (url.search) throw new AuthHttpError(400, "invalid_request");
      if (request.method === "GET") {
        const current = kind === "logout" ? await session(request) : undefined;
        headers.set("Content-Type", "text/html; charset=utf-8");
        headers.set("Content-Security-Policy", "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
        const field = current ? `<input type="hidden" name="csrf" value="${current.csrf}">` : "";
        return new Response(`<!doctype html><html lang="en"><title>Local authentication</title><body><main><h1>${kind === "login" ? "Sign in" : "Sign out"}</h1><p>Local identity only. No account or trip authority is granted.</p><form method="post" action="/auth/${kind}">${field}<button type="submit">Continue</button></form></main></body></html>`, { headers });
      }
      if (request.method !== "POST") throw new AuthHttpError(405, "method_not_allowed");
      requireOrigin(request, runtime.context);
      const body = await form(request, kind === "logout" ? ["csrf"] : []);
      const current = await session(request);
      if (kind === "logout") {
        if (current) csrf(current.csrf, body.get("csrf"));
        headers.append("Set-Cookie", serializeCookie("", sessionCookieDeletion(runtime.configuration)));
        return redirect("/", headers);
      }
      if (current) throw new AuthHttpError(409, "already_authenticated");
      const flow = runtime.manager.begin();
      try {
        const location = runtime.protocol.authorizationUrl(flow);
        runtime.assertOpen();
        headers.append("Set-Cookie", serializeCookie(flow.browserBinding, transactionCookieAttributes(runtime.context, flow.browserBinding)));
        return redirect(location, headers);
      } catch (error) { runtime.manager.cancel({ state: flow.state, browserBinding: flow.browserBinding }); throw error; }
    } catch (error) { return errorResponse(error, id, kind); }
  }
  return Object.freeze({ login: (request: Request) => execute(request, "login"),
    callback: (request: Request) => execute(request, "callback"), logout: (request: Request) => execute(request, "logout") });
}
