import { localAuthRoute } from "../../../lib/auth/local-route-entry.server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

// A single catch-all bundle for this explicitly local, single-owner profile.
export const GET = localAuthRoute;
export const POST = localAuthRoute;
export const HEAD = localAuthRoute;
export const OPTIONS = localAuthRoute;
export const PUT = localAuthRoute;
export const PATCH = localAuthRoute;
export const DELETE = localAuthRoute;
