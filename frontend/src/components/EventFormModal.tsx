import { useState, type FormEvent } from "react";
import type { Category, EventItem } from "../api/types";
import type { EventInput } from "../api/endpoints";
import Modal from "./Modal";

const CATEGORIES: Category[] = ["concert", "conference", "sports", "theatre"];
const field = "mt-1 w-full rounded-xl border-2 border-line bg-white px-3 py-2 text-sm outline-none focus:border-brand";

/** ISO string -> value for <input type="datetime-local"> in the user's timezone. */
const toLocalInput = (iso: string): string => {
  const d = new Date(iso);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
};

interface Props {
  /** When set the form edits this event; otherwise it creates a new one. */
  event?: EventItem;
  onSubmit: (input: EventInput) => Promise<void>;
  onClose: () => void;
}

export default function EventFormModal({ event, onSubmit, onClose }: Props) {
  const editing = Boolean(event);
  const [form, setForm] = useState({
    event_code: event?.event_code ?? "",
    name: event?.name ?? "",
    venue: event?.venue ?? "",
    category: (event?.category ?? "concert") as Category,
    starts_at: event ? toLocalInput(event.starts_at) : "",
    ticket_price: event ? String(event.ticket_price) : "",
    seats_available: event ? String(event.seats_available) : "",
  });
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const set = (key: keyof typeof form) => (e: { target: { value: string } }) => setForm({ ...form, [key]: e.target.value });

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await onSubmit({
        event_code: form.event_code,
        name: form.name,
        venue: form.venue,
        category: form.category,
        starts_at: new Date(form.starts_at).toISOString(),
        ticket_price: Number(form.ticket_price),
        seats_available: Number(form.seats_available),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save the event");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal title={editing ? "Edit event" : "Add event"} onClose={onClose}>
      <form onSubmit={submit} className="space-y-3">
        <label className="block text-sm font-semibold">Event code
          <input className={field} value={form.event_code} onChange={set("event_code")} required maxLength={50} />
        </label>
        <label className="block text-sm font-semibold">Name
          <input className={field} value={form.name} onChange={set("name")} required maxLength={200} />
        </label>
        <label className="block text-sm font-semibold">Venue
          <input className={field} value={form.venue} onChange={set("venue")} required maxLength={200} />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="block text-sm font-semibold">Category
            <select className={field} value={form.category} onChange={set("category")}>
              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </label>
          <label className="block text-sm font-semibold">Ticket price
            <input className={field} type="number" min="0" step="0.01" value={form.ticket_price} onChange={set("ticket_price")} required />
          </label>
        </div>
        <label className="block text-sm font-semibold">Date and time
          <input className={field} type="datetime-local" value={form.starts_at} onChange={set("starts_at")} required />
        </label>
        <label className="block text-sm font-semibold">Seats available
          <input className={field} type="number" min="0" step="1" value={form.seats_available} onChange={set("seats_available")} required />
        </label>
        {error && <p role="alert" className="rounded-lg bg-danger/10 px-3 py-2 text-sm font-semibold text-danger">{error}</p>}
        <button disabled={busy} className="w-full rounded-xl bg-brand py-3 font-bold text-white hover:bg-brand-deep disabled:opacity-60">
          {busy ? "Saving…" : editing ? "Save changes" : "Create event"}
        </button>
      </form>
    </Modal>
  );
}
