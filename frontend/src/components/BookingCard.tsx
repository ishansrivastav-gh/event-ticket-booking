import type { Booking } from "../api/types";
import { canCancel, formatDateTime, formatPrice, hasStarted } from "../lib/eventStatus";

interface BookingCardProps {
  booking: Booking;
  onCancel: (booking: Booking) => void;
}

export default function BookingCard({ booking, onCancel }: BookingCardProps) {
  const cancelled = booking.status === "cancelled";
  const past = hasStarted(booking.event);
  const badge = cancelled
    ? { label: "Cancelled", cls: "bg-danger/10 text-danger" }
    : { label: "Confirmed", cls: "bg-ok/10 text-ok" };

  return (
    <article className={`rounded-2xl bg-stock p-5 shadow-[0_1px_0_var(--color-line)] ${cancelled ? "opacity-70" : ""}`}>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="text-lg font-bold">{booking.event.name}</h3>
          <p className="text-sm text-ink-soft">{booking.event.venue}</p>
          <p className="text-sm text-ink-soft">{formatDateTime(booking.event.starts_at)}</p>
        </div>
        <span className={`rounded-full px-3 py-1 text-sm font-bold ${badge.cls}`}>{badge.label}</span>
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t-2 border-dashed border-line pt-4">
        <div>
          <p className="font-semibold">{booking.tickets === 1 ? "1 ticket" : `${booking.tickets} tickets`}</p>
          <p className="text-xs text-ink-soft">Booked {formatDateTime(booking.booked_at)}</p>
        </div>
        <p className="font-display text-2xl font-extrabold">{formatPrice(booking.total_price)}</p>
      </div>

      {canCancel(booking) ? (
        <button
          type="button"
          onClick={() => onCancel(booking)}
          className="mt-4 rounded-xl border-2 border-danger px-4 py-2 text-sm font-bold text-danger hover:bg-danger hover:text-white"
        >
          Cancel booking
        </button>
      ) : (
        !cancelled && past && <p className="mt-4 text-sm text-ink-soft">This event has started, so it can no longer be cancelled.</p>
      )}
    </article>
  );
}
