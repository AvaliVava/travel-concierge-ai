import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

beforeEach(() => {
  vi.stubGlobal("fetch", vi.fn(async () => { throw new Error("Offline component test attempted network activity."); }));
  vi.spyOn(XMLHttpRequest.prototype, "send").mockImplementation(() => { throw new Error("Offline component test attempted network activity."); });
  vi.stubGlobal("WebSocket", class { constructor() { throw new Error("Offline component test attempted network activity."); } });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
