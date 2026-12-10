import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { makeEvent } from "../test/factories";
import EventCard from "./EventCard";

const past = new Date(Date.now() - 60_000).toISOString();

describe("EventCard", () => {
  it("shows the event details", () => {
    render(<EventCard event={makeEvent()} onBook={() => {}} />);
    expect(screen.getByRole("heading", { name: "Indie Rock Night" })).toBeInTheDocument();
    expect(screen.getByText("City Arena")).toBeInTheDocument();
    expect(screen.getByText("$25.00")).toBeInTheDocument();
    expect(screen.getByText("100 seats available")).toBeInTheDocument();
  });

  it("lets the user book when seats remain", async () => {
    const onBook = vi.fn();
    const event = makeEvent();
    render(<EventCard event={event} onBook={onBook} />);
    const button = screen.getByRole("button", { name: /book/i });
    expect(button).toBeEnabled();
    await userEvent.click(button);
    expect(onBook).toHaveBeenCalledWith(event);
  });

  it("disables the button when sold out", () => {
    render(<EventCard event={makeEvent({ seats_available: 0 })} onBook={() => {}} />);
    expect(screen.getByRole("button", { name: /sold out/i })).toBeDisabled();
  });

  it("disables the button once the event has started", () => {
    render(<EventCard event={makeEvent({ starts_at: past })} onBook={() => {}} />);
    expect(screen.getByRole("button", { name: /started/i })).toBeDisabled();
  });

  it("warns when only a few seats are left", () => {
    render(<EventCard event={makeEvent({ seats_available: 3 })} onBook={() => {}} />);
    expect(screen.getByText("Only 3 seats left")).toBeInTheDocument();
  });
});
