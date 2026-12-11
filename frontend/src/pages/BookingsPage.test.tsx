import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../components/Toast";
import { makeBooking } from "../test/factories";
import BookingsPage from "./BookingsPage";

vi.mock("../api/endpoints", () => ({ api: { myBookings: vi.fn(), cancelBooking: vi.fn() } }));
import { api } from "../api/endpoints";

const renderPage = () =>
  render(
    <MemoryRouter>
      <ToastProvider>
        <BookingsPage />
      </ToastProvider>
    </MemoryRouter>,
  );

describe("BookingsPage", () => {
  beforeEach(() => vi.clearAllMocks());

  it("shows an empty state with no bookings", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([]);
    renderPage();
    expect(await screen.findByText("No bookings yet")).toBeInTheDocument();
  });

  it("offers Cancel only on cancellable bookings", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([
      makeBooking({ id: 1 }),
      makeBooking({ id: 2, status: "cancelled" }),
    ]);
    renderPage();
    await screen.findByText("Cancelled");
    expect(screen.getAllByRole("button", { name: /cancel booking/i })).toHaveLength(1);
  });

  it("cancels after confirmation and reloads the list", async () => {
    vi.mocked(api.myBookings)
      .mockResolvedValueOnce([makeBooking({ id: 7 })])
      .mockResolvedValue([makeBooking({ id: 7, status: "cancelled" })]);
    vi.mocked(api.cancelBooking).mockResolvedValue(makeBooking({ id: 7, status: "cancelled" }));
    renderPage();
    await userEvent.click(await screen.findByRole("button", { name: /cancel booking/i }));
    await userEvent.click(within(screen.getByRole("dialog")).getByRole("button", { name: "Yes, cancel" }));
    expect(api.cancelBooking).toHaveBeenCalledWith(7);
    expect(await screen.findByText(/Booking cancelled/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /cancel booking/i })).not.toBeInTheDocument();
  });

  it("filters by status", async () => {
    vi.mocked(api.myBookings).mockResolvedValue([
      makeBooking({ id: 1 }),
      makeBooking({ id: 2, status: "cancelled" }),
    ]);
    renderPage();
    await screen.findByText("Cancelled");
    await userEvent.click(screen.getByRole("button", { name: "confirmed" }));
    expect(screen.queryByText("Cancelled")).not.toBeInTheDocument();
    expect(screen.getByText("Confirmed")).toBeInTheDocument();
  });
});
