import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: { conditions: ["react-server", "node"] },
  ssr: { resolve: { conditions: ["react-server", "node"] }, noExternal: ["server-only"] },
  test: {
    environment: "node",
    include: ["tests/server/**/*.test.ts"],
    setupFiles: ["./tests/server/setup.ts"],
    restoreMocks: true,
    unstubGlobals: true,
  },
});
