import type { Booking, EventItem } from "../api/types";

/** What the Book button should offer for an event. */
export type BookState = "available" | "sold_out" | "started";

const LOW_STOCK_THRESHOLD = 10;
const currency = import.meta.env?.VITE_CURRENCY ?? "USD";
const priceFormat = new Intl.NumberFormat("en-US", { style: "currency", currency });

export const hasStarted = (event: Pick<EventItem, "starts_at">, now: Date = new Date()): boolean =>
  new Date(event.starts_at).getTime() <= now.getTime();

export const bookState = (event: EventItem, now: Date = new Date()): BookState => {
  if (hasStarted(event, now)) return "started";
  if (event.seats_available <= 0) return "sold_out";
  return "available";
};

export const seatsLabel = (event: Pick<EventItem, "seats_available">): string => {
  const n = event.seats_available;
  if (n <= 0) return "Sold out";
  if (n <= LOW_STOCK_THRESHOLD) return `Only ${n} ${n === 1 ? "seat" : "seats"} left`;
  return `${n} seats available`;
};

/** A booking can be cancelled only while confirmed and before the event starts. */
export const canCancel = (booking: Booking, now: Date = new Date()): boolean =>
  booking.status === "confirmed" && !hasStarted(booking.event, now);

export const formatPrice = (amount: number): string => priceFormat.format(amount);

export const formatDateTime = (iso: string): string =>
  new Date(iso).toLocaleString(undefined, {
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
  });
