import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, request, tokenStore } from "./client";

const respond = (status: number, body?: unknown) =>
  Promise.resolve(new Response(body === undefined ? null : JSON.stringify(body), { status }));

describe("request", () => {
  beforeEach(() => tokenStore.clear());
  afterEach(() => vi.restoreAllMocks());

  it("sends JSON and the bearer token when logged in", async () => {
    tokenStore.set("abc");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(() => respond(200, { ok: true }));
    await request("/api/x", { method: "POST", body: { a: 1 } });
    const [, init] = fetchMock.mock.calls[0];
    const headers = new Headers(init?.headers);
    expect(headers.get("Authorization")).toBe("Bearer abc");
    expect(headers.get("Content-Type")).toBe("application/json");
    expect(init?.body).toBe(JSON.stringify({ a: 1 }));
  });

  it("returns undefined for 204 responses", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(() => respond(204));
    expect(await request("/api/x", { method: "DELETE" })).toBeUndefined();
  });

  it("throws ApiError carrying the server's code and message", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(() =>
      respond(409, { error: { code: "SOLD_OUT", message: "This event is sold out" } }),
    );
    await expect(request("/api/x")).rejects.toMatchObject({
      name: "ApiError",
      status: 409,
      code: "SOLD_OUT",
      message: "This event is sold out",
    });
    await expect(request("/api/x")).rejects.toBeInstanceOf(ApiError);
  });

  it("throws a friendly error when the server is unreachable", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new TypeError("Failed to fetch"));
    await expect(request("/api/x")).rejects.toMatchObject({ code: "NETWORK_ERROR" });
  });
});
