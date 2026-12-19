import { mkdirSync, mkdtempSync, readFileSync, writeFileSync, readdirSync } from "node:fs";
import { resolve, join } from "node:path";
import { spawnSync } from "node:child_process";
import ts from "typescript";
import { expect, it, vi } from "vitest";
import { createAuthRuntime } from "../../src/lib/auth/auth-runtime.server";
import { createAuthenticationHandlers } from "../../src/lib/auth/auth-handlers.server";
import { createTransactionManager } from "../../src/lib/auth/transactions.server";
import { transactionDigest } from "../../src/lib/auth/transaction-store.server";
import { fixture, opaque, ORIGIN } from "./fixtures/oidc-provider";

it("two handler factories use the exact injected owner/store rather than creating per-request state", async () => {
  const f = await fixture(); const h = createAuthenticationHandlers(f.runtime);
  const flow = await f.start();
  expect(f.runtime.store.statistics().pending).toBe(1);
  expect((await h.callback(f.callbackRequest(flow))).status).toBe(303);
  expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed");
  expect(Object.isFrozen(f.runtime)).toBe(true); expect(Object.isFrozen(f.runtime.context)).toBe(true);
  expect("reconfigure" in f.runtime).toBe(false);
});
it.each(["issuer", "clientId", "origin", "redirectUri"] as const)("a transaction for another %s cannot be consumed by the original owner", async (field) => {
  const f = await fixture(); const valid = await f.start(); expect((await f.handlers.callback(f.callbackRequest(valid))).status).toBe(303);
  const context = { ...f.context, deploymentProfile: "https" };
  if (field === "origin") { context.origin = "https://foreign.example.invalid"; context.redirectUri = context.origin + "/auth/callback"; }
  else context[field] = field === "clientId" ? "foreign-client" : field === "issuer" ? "https://foreign.example.invalid/realm" : ORIGIN + "/different";
  const manager = createTransactionManager(context, f.runtime.store); const flow = manager.begin();
  const code = opaque(); f.codes.set(code, { nonce: flow.nonce, challenge: flow.codeChallenge, used: false });
  const callback = new URL(f.context.redirectUri); callback.search = new URLSearchParams({ state: flow.state, code, iss: f.context.issuer }).toString();
  const before = f.tokenCalls(); const response = await f.handlers.callback(new Request(callback, { headers: { Cookie: "__Host-tc_oidc_transaction=" + flow.browserBinding } }));
  expect(response.status).toBe(400); expect(response.headers.has("set-cookie")).toBe(false); expect(f.tokenCalls()).toBe(before);
  expect(f.runtime.store.inspect(transactionDigest(flow.state))).toBe("pending");
  expect(manager.consume({ state: flow.state, browserBinding: flow.browserBinding }).context).toEqual(context);
});
it("the transaction is terminally consumed before the provider receives an exchange", async () => {
  const f = await fixture(); const baseline = await f.start(); expect((await f.handlers.callback(f.callbackRequest(baseline))).status).toBe(303);
  const flow = await f.start(); let observed = false;
  f.controls.beforeToken = () => {
    expect(f.runtime.store.inspect(transactionDigest(flow.authorization.searchParams.get("state")!))).toBe("consumed"); observed = true;
  };
  const response = await f.handlers.callback(f.callbackRequest(flow)); expect(response.status).toBe(303); expect(observed).toBe(true);
});
it("closing and restarting an owner cannot recover its pending transaction", async () => {
  const old = await fixture(); const flow = await old.start(); old.runtime.close();
  expect((await old.handlers.callback(old.callbackRequest(flow))).status).toBe(503);
  expect(old.runtime.store.statistics()).toEqual({ records: 0, pending: 0, closed: true });
  const fresh = await fixture(); const response = await fresh.handlers.callback(fresh.callbackRequest(flow));
  expect(response.status).toBe(400); expect(response.headers.has("set-cookie")).toBe(false); expect(fresh.tokenCalls()).toBe(0);
  const control = await fresh.start(); expect((await fresh.handlers.callback(fresh.callbackRequest(control))).status).toBe(303);
});
it("shutdown during an exchange cannot issue a late session", async () => {
  const f = await fixture(); const valid = await f.start(); expect((await f.handlers.callback(f.callbackRequest(valid))).status).toBe(303);
  const flow = await f.start(); f.controls.beforeToken = () => f.runtime.close();
  const response = await f.handlers.callback(f.callbackRequest(flow));
  expect(response.status).toBe(503); expect(response.headers.has("set-cookie")).toBe(false);
  expect(f.runtime.store.statistics().records).toBe(0);
});
it("rejects incoherent or forged reconfiguration without replacing an existing owner", async () => {
  const f = await fixture(); const flow = await f.start();
  expect(() => createAuthRuntime({ protocol: { ...f.protocol }, session: f.sessionConfiguration,
    monotonicClock: () => 0, sessionClock: () => 1_800_000_000, transport: async () => Response.json({}) })).toThrow("Invalid OIDC configuration.");
  expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(303);
});
it("bounds simultaneous exchanges without consuming the overflow transaction", async () => {
  const f = await fixture(); const flows = await Promise.all(Array.from({ length: 5 }, () => f.start()));
  vi.useFakeTimers();
  try {
    f.controls.custom = () => new Promise(() => {});
    const waiting = flows.slice(0, 4).map((flow) => f.handlers.callback(f.callbackRequest(flow)));
    const overflow = await f.handlers.callback(f.callbackRequest(flows[4]!));
    expect(overflow.status).toBe(503); expect(overflow.headers.has("set-cookie")).toBe(false);
    expect(f.runtime.store.inspect(transactionDigest(flows[4]!.authorization.searchParams.get("state")!))).toBe("pending");
    await vi.advanceTimersByTimeAsync(5001);
    expect((await Promise.all(waiting)).map((r) => r.status)).toEqual([504, 504, 504, 504]);
  } finally { vi.useRealTimers(); }
});
it("an independent Node process cannot acquire the parent's pending transaction", async () => {
  const f = await fixture(); const flow = await f.start();
  const base = resolve("../../node_modules/.cache/d2c-process-checks"); mkdirSync(base, { recursive: true });
  const directory = mkdtempSync(join(base, "run-"));
  const source = resolve("src/lib/auth");
  for (const file of readdirSync(source).filter((f) => f.endsWith(".ts"))) {
    const text = readFileSync(join(source, file), "utf8").replace(/from "\.\/([^"]+)"/g, 'from "./$1.mjs"');
    writeFileSync(join(directory, file.replace(/\.ts$/, ".mjs")), ts.transpileModule(text,
      { compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext } }).outputText);
  }
  const program = `import crypto from 'node:crypto'; import fs from 'node:fs'; import net from 'node:net';
    import {createAuthConfiguration} from './config.server.mjs'; import {createOidcConfiguration} from './oidc-config.server.mjs';
    import {createAuthRuntime} from './auth-runtime.server.mjs';
    globalThis.fetch=()=>{throw Error('No network');};net.Socket.prototype.connect=()=>{throw Error('No network');};
    const input=JSON.parse(fs.readFileSync(0,'utf8'));const opaque=()=>crypto.randomBytes(32).toString('base64url');
    const protocol=createOidcConfiguration({context:input.context,metadata:input.metadata,clientSecret:opaque()});
    const session=createAuthConfiguration({origin:input.context.origin,issuer:input.context.issuer,clientId:input.context.clientId,
      deploymentProfile:'https',sessionKey:opaque(),sessionLifetimeSeconds:300,cookieValueMaxBytes:3800});
    const owner=createAuthRuntime({protocol,session,monotonicClock:()=>0,sessionClock:()=>1800000000,transport:async()=>{throw Error('No transport');}});
    let rejected=false;try{owner.manager.consume(input.receipt);}catch(error){rejected=error.reason==='invalid_transaction';}
    console.log(JSON.stringify({rejected,records:owner.store.statistics().records,pid:process.pid}));owner.close();`;
  const script = join(directory, "process.mjs"); writeFileSync(script, program);
  const result = spawnSync(process.execPath, ["--conditions=react-server", script], { encoding: "utf8", timeout: 15000,
    input: JSON.stringify({ context: f.context, metadata: f.metadata, receipt: { state: flow.authorization.searchParams.get("state"), browserBinding: flow.cookie.split("=")[1] } }),
    env: { SystemRoot: process.env.SystemRoot ?? "C:/Windows", PATH: process.env.PATH ?? "", NODE_ENV: "test" } });
  expect(result.status, result.stderr).toBe(0);
  const output = JSON.parse(result.stdout); expect(output.rejected).toBe(true); expect(output.records).toBe(0); expect(output.pid).not.toBe(process.pid);
  expect(f.runtime.store.statistics().pending).toBe(1); expect((await f.handlers.callback(f.callbackRequest(flow))).status).toBe(303);
});
