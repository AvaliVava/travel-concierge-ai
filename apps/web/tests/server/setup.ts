import { beforeEach, vi } from "vitest";
import net from "node:net";
import http from "node:http";
import https from "node:https";

beforeEach(() => {
  const deny = () => { throw new Error("Offline server test attempted network activity."); };
  vi.stubGlobal("fetch", vi.fn(deny));
  vi.spyOn(net.Socket.prototype, "connect").mockImplementation(deny);
  vi.spyOn(http, "request").mockImplementation(deny);
  vi.spyOn(https, "request").mockImplementation(deny);
});
