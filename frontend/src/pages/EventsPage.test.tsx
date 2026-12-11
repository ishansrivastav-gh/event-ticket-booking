import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../components/Toast";
import { makeBooking, makeEvent } from "../test/factories";
import EventsPage from "./EventsPage";

vi.mock("../api/endpoints", () => ({ api: { searchEvents: vi.fn(), book: vi.fn() } }));
import { api } from "../api/endpoints";

const page = (items = [makeEvent()]) => ({ items, total: items.length, page: 1, limit: 9 });
const renderPage = () =>
  render(
    <MemoryRouter>
      <ToastProvider>
        <EventsPage />
      </ToastProvider>
    </MemoryRouter>,
  );

describe("EventsPage", () => {
  beforeEach(() => vi.clearAllMocks());

  it("lists upcoming events from the API", async () => {
    vi.mocked(api.searchEvents).mockResolvedValue(page([makeEvent(), makeEvent({ id: 2, name: "Hamlet" })]));
    renderPage();
    expect(await screen.findByRole("heading", { name: "Hamlet" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Indie Rock Night" })).toBeInTheDocument();
  });

  it("shows an empty state when nothing matches", async () => {
    vi.mocked(api.searchEvents).mockResolvedValue(page([]));
    renderPage();
    expect(await screen.findByText("No events match")).toBeInTheDocument();
  });

  it("shows an error with a retry when loading fails", async () => {
    vi.mocked(api.searchEvents).mockRejectedValueOnce(new Error("Cannot reach the server")).mockResolvedValue(page());
    renderPage();
    expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach the server");
    await userEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(await screen.findByRole("heading", { name: "Indie Rock Night" })).toBeInTheDocument();
  });

  it("books tickets through the modal and confirms with a toast", async () => {
    vi.mocked(api.searchEvents).mockResolvedValue(page());
    vi.mocked(api.book).mockResolvedValue(makeBooking({ tickets: 2, total_price: 50 }));
    renderPage();
    await userEvent.click(await screen.findByRole("button", { name: "Book tickets" }));
    const dialog = screen.getByRole("dialog");
    await userEvent.click(within(dialog).getByRole("button", { name: "Increase quantity" }));
    await userEvent.click(within(dialog).getByRole("button", { name: /confirm booking/i }));
    expect(api.book).toHaveBeenCalledWith(1, 2);
    expect(await screen.findByText("Booked 2 tickets for $50.00")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("passes the category filter to the API", async () => {
    vi.mocked(api.searchEvents).mockResolvedValue(page());
    renderPage();
    await screen.findByRole("heading", { name: "Indie Rock Night" });
    await userEvent.selectOptions(screen.getByLabelText("Category"), "sports");
    await vi.waitFor(() =>
      expect(api.searchEvents).toHaveBeenLastCalledWith(expect.objectContaining({ category: "sports" })),
    );
  });
});
