import { defineConfig, globalIgnores } from "eslint/config";
import js from "@eslint/js";
import next from "@next/eslint-plugin-next";
import typescript from "typescript-eslint";

export default defineConfig([
  js.configs.recommended,
  ...typescript.configs.recommended,
  next.configs["core-web-vitals"],
  globalIgnores([".next/**", "next-env.d.ts", "src/lib/api/contracts.d.ts"]),
]);
