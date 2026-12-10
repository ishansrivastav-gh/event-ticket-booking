import type { Booking, EventItem } from "../api/types";

const DAY = 86_400_000;

export const makeEvent = (overrides: Partial<EventItem> = {}): EventItem => ({
  id: 1,
  event_code: "CONC-001",
  name: "Indie Rock Night",
  venue: "City Arena",
  category: "concert",
  starts_at: new Date(Date.now() + 5 * DAY).toISOString(),
  ticket_price: 25,
  seats_available: 100,
  ...overrides,
});

export const makeBooking = (overrides: Partial<Booking> = {}): Booking => {
  const { seats_available: _seats, ...summary } = makeEvent();
  return {
    id: 10,
    user_id: 1,
    event_id: 1,
    tickets: 2,
    total_price: 50,
    booked_at: new Date().toISOString(),
    status: "confirmed",
    event: summary,
    ...overrides,
  };
};
