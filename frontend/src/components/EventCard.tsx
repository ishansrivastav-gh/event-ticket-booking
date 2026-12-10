import type { EventItem } from "../api/types";
import { bookState, formatDateTime, formatPrice, seatsLabel } from "../lib/eventStatus";

interface EventCardProps {
  event: EventItem;
  onBook: (event: EventItem) => void;
}

const BUTTON_LABEL = { available: "Book tickets", sold_out: "Sold out", started: "Event started" } as const;

/** An event styled as a ticket: details on top, a perforated tear line, then the price stub. */
export default function EventCard({ event, onBook }: EventCardProps) {
  const state = bookState(event);
  const start = new Date(event.starts_at);
  const lowStock = state === "available" && event.seats_available <= 10;

  return (
    <article className="relative flex flex-col rounded-2xl bg-stock shadow-[0_1px_0_var(--color-line)]">
      <div className="flex gap-4 p-5">
        <div className="flex h-16 w-14 shrink-0 flex-col items-center justify-center rounded-xl bg-ink text-stock" aria-hidden="true">
          <span className="font-display text-2xl font-extrabold leading-none">{start.getDate()}</span>
          <span className="mt-0.5 text-xs font-semibold">{start.toLocaleString(undefined, { month: "short" })}</span>
        </div>
        <div className="min-w-0">
          <p className="text-sm font-semibold capitalize text-brand">{event.category}</p>
          <h3 className="mt-0.5 text-lg font-bold leading-snug">{event.name}</h3>
          <p className="mt-1 text-sm text-ink-soft">{event.venue}</p>
          <p className="text-sm text-ink-soft">{formatDateTime(event.starts_at)}</p>
        </div>
      </div>

      {/* Tear line with the two punched notches */}
      <div className="relative mx-0 h-5" aria-hidden="true">
        <span className="absolute -left-2.5 top-0 size-5 rounded-full bg-page" />
        <span className="absolute -right-2.5 top-0 size-5 rounded-full bg-page" />
        <span className="absolute inset-x-5 top-1/2 border-t-2 border-dashed border-line" />
      </div>

      <div className="flex items-center justify-between gap-3 p-5 pt-3">
        <div>
          <p className="font-display text-2xl font-extrabold">{formatPrice(event.ticket_price)}</p>
          <p className={`text-sm font-semibold ${state === "sold_out" ? "text-danger" : lowStock ? "text-[#a86f00]" : "text-ink-soft"}`}>
            {seatsLabel(event)}
          </p>
        </div>
        <button
          type="button"
          disabled={state !== "available"}
          onClick={() => onBook(event)}
          className="rounded-xl bg-brand px-4 py-2.5 text-sm font-bold text-white transition-colors hover:bg-brand-deep disabled:cursor-not-allowed disabled:bg-line disabled:text-ink-soft"
        >
          {BUTTON_LABEL[state]}
        </button>
      </div>
    </article>
  );
}
