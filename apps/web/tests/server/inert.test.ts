import { globSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { spawnSync } from "node:child_process";
import { pathToFileURL } from "node:url";
import ts from "typescript";
import { expect, it } from "vitest";

it("imports fresh server modules without application environment, file, network or crypto side effects", () => {
  // Test compilation is fixture preparation, not work performed by a module import.
  const base = resolve("../../node_modules/.cache/d2a-import-checks");
  mkdirSync(base, { recursive: true });
  const directory = mkdtempSync(join(base, "run-"));
  const modules = ["config.server", "session.server", "cookies.server", "transaction-store.server", "transactions.server", "transaction-cookies.server",
    "oidc-config.server", "oidc-client.server", "auth-http.server", "auth-runtime.server", "auth-handlers.server",
    "local-route-adapter.server", "local-route-entry.server"];
  for (const name of modules) {
    const source = readFileSync(resolve(`src/lib/auth/${name}.ts`), "utf8")
      .replace(/from "\.\/([^"]+)"/g, 'from "./$1.mjs"');
    const compiled = ts.transpileModule(source, { compilerOptions: {
      target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext,
    } });
    writeFileSync(join(directory, `${name}.mjs`), compiled.outputText);
  }
  const modulePaths = modules.map((name) => join(directory, `${name}.mjs`));
  const dependencyPaths = ["jose", "server-only", "openid-client", "oauth4webapi"].flatMap((name) => {
    const packageRoot = resolve(`../../node_modules/${name}`);
    return ["package.json", ...globSync("**/*.js", { cwd: packageRoot })].map((file) => join(packageRoot, file));
  });
  const runner = `
    import assert from 'node:assert/strict';
    import fs from 'node:fs';
    import net from 'node:net';
    import http from 'node:http';
    import https from 'node:https';
    import cp from 'node:child_process';
    import crypto from 'node:crypto';
    import { fileURLToPath } from 'node:url';
    import { resolve } from 'node:path';
    import { syncBuiltinESMExports } from 'node:module';
    const allowed = new Set(${JSON.stringify([...modulePaths, ...dependencyPaths])}.map(p => resolve(p)));
    const originalProcess = process;
    const deny = () => { throw new Error('Blocked application import side effect.'); };
    const allowedRead = (path) => allowed.has(resolve(path instanceof URL ? fileURLToPath(path) : String(path)));
    const readSync = fs.readFileSync;
    const readAsync = fs.promises.readFile;
    const openSync = fs.openSync;
    fs.readFileSync = (path, ...args) => allowedRead(path) ? readSync(path, ...args) : deny();
    fs.promises.readFile = (path, ...args) => allowedRead(path) ? readAsync(path, ...args) : deny();
    fs.openSync = (path, ...args) => allowedRead(path) ? openSync(path, ...args) : deny();
    for (const name of ['writeFileSync', 'appendFileSync']) fs[name] = deny;
    net.Socket.prototype.connect = deny;
    http.request = http.get = https.request = https.get = deny;
    cp.spawn = cp.exec = cp.execFile = cp.spawnSync = deny;
    crypto.randomBytes = crypto.randomUUID = deny;
    globalThis.crypto.getRandomValues = deny;
    globalThis.crypto.subtle.generateKey = deny;
    globalThis.fetch = globalThis.setTimeout = globalThis.setInterval = deny;
    syncBuiltinESMExports();
    globalThis.process = new Proxy(originalProcess, {
      get(target, key) { return key === 'env' ? deny() : Reflect.get(target, key); }
    });
    const imported = [];
    for (const path of ${JSON.stringify(modulePaths.map((p) => pathToFileURL(p).href))}) imported.push(await import(path));
    assert.equal(typeof imported[0].createAuthConfiguration, 'function');
    assert.equal(typeof imported[1].createSessionCodec, 'function');
    assert.equal(typeof imported[2].sessionCookiePolicy, 'function');
    assert.equal(typeof imported[3].createTransactionStore, 'function');
    assert.equal(typeof imported[4].createTransactionManager, 'function');
    assert.equal(typeof imported[5].transactionCookiePolicy, 'function');
    assert.equal(typeof imported[6].createOidcConfiguration, 'function');
    assert.equal(typeof imported[7].createOidcClient, 'function');
    assert.equal(typeof imported[8].callbackParameters, 'function');
    assert.equal(typeof imported[9].createAuthRuntime, 'function');
    assert.equal(typeof imported[10].createAuthenticationHandlers, 'function');
    assert.throws(() => process.env.BFF_SESSION_KEY, /Blocked/);
    assert.throws(() => fs.readFileSync('.env'), /Blocked/);
    assert.throws(() => fetch('https://not-contacted.invalid'), /Blocked/);
    globalThis.process = originalProcess;
    assert.equal(typeof imported[11].createLocalRouteAdapter, 'function');
    assert.equal(typeof imported[12].localAuthRoute, 'function');
    console.log(JSON.stringify({ guardedImports: 13, guardsDemonstrated: true }));
  `;
  const file = join(directory, "check.mjs");
  writeFileSync(file, runner);
  const result = spawnSync(process.execPath, ["--conditions=react-server", file], {
    encoding: "utf8", timeout: 15000, env: {
      SystemRoot: process.env.SystemRoot ?? "C:/Windows", PATH: process.env.PATH ?? "", NODE_ENV: "test",
    },
  });
  expect(result.status, result.stderr).toBe(0);
  expect(JSON.parse(result.stdout)).toEqual({ guardedImports: 13, guardsDemonstrated: true });
});

it("retains the real server-only poison entry outside the react-server condition", () => {
  const result = spawnSync(process.execPath, ["--input-type=module", "--eval", 'await import("server-only")'], {
    encoding: "utf8", timeout: 15000,
  });
  expect(result.status).not.toBe(0);
  expect(result.stderr).toContain("cannot be imported from a Client Component");
});
