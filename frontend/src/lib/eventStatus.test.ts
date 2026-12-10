import { describe, expect, it } from "vitest";
import { makeBooking, makeEvent } from "../test/factories";
import { bookState, canCancel, formatPrice, hasStarted, seatsLabel } from "./eventStatus";

const past = new Date(Date.now() - 60_000).toISOString();

describe("hasStarted", () => {
  it("is true for a past start and false for a future one", () => {
    expect(hasStarted(makeEvent({ starts_at: past }))).toBe(true);
    expect(hasStarted(makeEvent())).toBe(false);
  });
});

describe("bookState", () => {
  it("is available when seats remain and the event is upcoming", () => {
    expect(bookState(makeEvent())).toBe("available");
  });
  it("is sold_out when no seats are left", () => {
    expect(bookState(makeEvent({ seats_available: 0 }))).toBe("sold_out");
  });
  it("is started for a past event, even with seats left", () => {
    expect(bookState(makeEvent({ starts_at: past }))).toBe("started");
  });
});

describe("seatsLabel", () => {
  it("describes sold out, scarce and plentiful seats", () => {
    expect(seatsLabel(makeEvent({ seats_available: 0 }))).toBe("Sold out");
    expect(seatsLabel(makeEvent({ seats_available: 1 }))).toBe("Only 1 seat left");
    expect(seatsLabel(makeEvent({ seats_available: 7 }))).toBe("Only 7 seats left");
    expect(seatsLabel(makeEvent({ seats_available: 120 }))).toBe("120 seats available");
  });
});

describe("canCancel", () => {
  it("allows cancelling a confirmed booking for a future event", () => {
    expect(canCancel(makeBooking())).toBe(true);
  });
  it("blocks cancelled bookings", () => {
    expect(canCancel(makeBooking({ status: "cancelled" }))).toBe(false);
  });
  it("blocks bookings for events that already started", () => {
    const booking = makeBooking();
    booking.event.starts_at = past;
    expect(canCancel(booking)).toBe(false);
  });
});

describe("formatPrice", () => {
  it("formats currency with two decimals", () => {
    expect(formatPrice(25)).toBe("$25.00");
    expect(formatPrice(149.97)).toBe("$149.97");
  });
});
