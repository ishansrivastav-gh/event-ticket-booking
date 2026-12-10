import { useState } from "react";
import type { EventItem } from "../api/types";
import { formatDateTime, formatPrice } from "../lib/eventStatus";
import Modal from "./Modal";

interface BookModalProps {
  event: EventItem;
  onConfirm: (tickets: number) => Promise<void>;
  onClose: () => void;
}

const MAX_PER_BOOKING = 20;

export default function BookModal({ event, onConfirm, onClose }: BookModalProps) {
  const [tickets, setTickets] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const max = Math.min(event.seats_available, MAX_PER_BOOKING);

  const confirm = async () => {
    setSubmitting(true);
    setError(null);
    try {
      await onConfirm(tickets);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Booking failed");
    } finally {
      setSubmitting(false);
    }
  };

  const stepper = "grid size-11 place-items-center rounded-full border-2 border-line text-xl font-bold hover:border-brand disabled:opacity-35 disabled:hover:border-line";

  return (
    <Modal title={`Book ${event.name}`} onClose={onClose}>
      <p className="text-sm text-ink-soft">
        {event.venue} · {formatDateTime(event.starts_at)}
      </p>

      <div className="mt-6 flex items-center justify-between">
        <span className="font-semibold">Tickets</span>
        <div className="flex items-center gap-4">
          <button type="button" aria-label="Decrease quantity" className={stepper} disabled={tickets <= 1 || submitting} onClick={() => setTickets((n) => n - 1)}>
            −
          </button>
          <output aria-label="Tickets" className="w-6 text-center font-display text-2xl font-extrabold">
            {tickets}
          </output>
          <button type="button" aria-label="Increase quantity" className={stepper} disabled={tickets >= max || submitting} onClick={() => setTickets((n) => n + 1)}>
            +
          </button>
        </div>
      </div>
      <p className="mt-1 text-right text-xs text-ink-soft">{event.seats_available} seats left</p>

      <div className="mt-5 flex items-baseline justify-between border-t-2 border-dashed border-line pt-4">
        <span className="text-ink-soft">
          {tickets} × {formatPrice(event.ticket_price)}
        </span>
        <span data-testid="total" className="font-display text-3xl font-extrabold">
          {formatPrice(event.ticket_price * tickets)}
        </span>
      </div>

      {error && (
        <p role="alert" className="mt-4 rounded-lg bg-danger/10 px-3 py-2 text-sm font-semibold text-danger">
          {error}
        </p>
      )}

      <button
        type="button"
        onClick={confirm}
        disabled={submitting}
        className="mt-6 w-full rounded-xl bg-brand py-3 font-bold text-white hover:bg-brand-deep disabled:opacity-60"
      >
        {submitting ? "Booking…" : "Confirm booking"}
      </button>
    </Modal>
  );
}
