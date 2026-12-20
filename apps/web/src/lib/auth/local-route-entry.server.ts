import "server-only";
import cluster from "node:cluster";
import { createLocalRouteAdapter, localRouteFailure } from "./local-route-adapter.server";

const OWNER = Symbol.for("travel-concierge.local-auth-route-owner.v1");
type Adapter = ReturnType<typeof createLocalRouteAdapter>;
type Registry = typeof globalThis & { [OWNER]?: Readonly<{ pid: number; adapter: Adapter }> };

/** Known unsupported launch profiles are rejected, not converted into local mode. */
export function localRouteEnvironment(environment: Readonly<Record<string, string | undefined>>, worker: boolean): string | undefined {
  if (worker || ["VERCEL", "AWS_LAMBDA_FUNCTION_NAME", "NODE_APP_INSTANCE", "PM2_HOME", "NODE_UNIQUE_ID"]
    .some((name) => environment[name] !== undefined)) return undefined;
  return environment.TC_AUTH_LOCAL_CONFIGURATION;
}
function adapter(): Adapter {
  // The registry retains the explicitly created owner across module duplication
  // in this process. It is neither shared storage nor a deployment-topology test.
  const registry = globalThis as Registry;
  const current = registry[OWNER];
  if (current) {
    if (current.pid !== process.pid) throw new Error("Unsupported local owner.");
    return current.adapter;
  }
  const created = createLocalRouteAdapter(() => localRouteEnvironment(process.env, cluster.isWorker));
  registry[OWNER] = Object.freeze({ pid: process.pid, adapter: created });
  return created;
}
export async function localAuthRoute(request: Request, context: { params: Promise<{ action: string }> }): Promise<Response> {
  try {
    const { action } = await context.params;
    return await adapter().dispatch(request, action);
  } catch {
    // Last-resort projection: no untrusted framework error/URL is rethrown.
    console.error("Local authentication route boundary unavailable.");
    return localRouteFailure(503);
  }
}
