import type { NextConfig } from "next";
import { fileURLToPath } from "node:url";

const nextConfig: NextConfig = {
  poweredByHeader: false,
  // OIDC callback query values must not reach Next's development access log.
  // This does not configure reverse proxies, telemetry or ordinary error logs.
  logging: { incomingRequests: false },
  turbopack: { root: fileURLToPath(new URL("../..", import.meta.url)) },
};

export default nextConfig;
