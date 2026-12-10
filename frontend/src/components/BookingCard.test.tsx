import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { makeBooking } from "../test/factories";
import BookingCard from "./BookingCard";

describe("BookingCard", () => {
  it("shows tickets, total and status", () => {
    render(<BookingCard booking={makeBooking()} onCancel={() => {}} />);
    expect(screen.getByText("Indie Rock Night")).toBeInTheDocument();
    expect(screen.getByText("2 tickets")).toBeInTheDocument();
    expect(screen.getByText("$50.00")).toBeInTheDocument();
    expect(screen.getByText("Confirmed")).toBeInTheDocument();
  });

  it("offers Cancel on a confirmed booking for an upcoming event", async () => {
    const onCancel = vi.fn();
    const booking = makeBooking();
    render(<BookingCard booking={booking} onCancel={onCancel} />);
    await userEvent.click(screen.getByRole("button", { name: /cancel booking/i }));
    expect(onCancel).toHaveBeenCalledWith(booking);
  });

  it("hides Cancel for cancelled bookings", () => {
    render(<BookingCard booking={makeBooking({ status: "cancelled" })} onCancel={() => {}} />);
    expect(screen.getByText("Cancelled")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /cancel booking/i })).not.toBeInTheDocument();
  });

  it("hides Cancel once the event has started", () => {
    const booking = makeBooking();
    booking.event.starts_at = new Date(Date.now() - 60_000).toISOString();
    render(<BookingCard booking={booking} onCancel={() => {}} />);
    expect(screen.queryByRole("button", { name: /cancel booking/i })).not.toBeInTheDocument();
  });
});
