import { useCallback, useEffect, useState, type FormEvent } from "react";
import { api, type EventInput } from "../api/endpoints";
import type { EventItem } from "../api/types";
import ConfirmDialog from "../components/ConfirmDialog";
import EventFormModal from "../components/EventFormModal";
import Modal from "../components/Modal";
import { EmptyState } from "../components/Skeletons";
import { useToast } from "../components/Toast";
import { formatDateTime, formatPrice, hasStarted } from "../lib/eventStatus";

type Dialog =
  | { kind: "create" }
  | { kind: "edit"; event: EventItem }
  | { kind: "delete"; event: EventItem }
  | { kind: "seats"; event: EventItem }
  | null;

const action = "rounded-lg px-2.5 py-1.5 text-sm font-semibold hover:bg-page";

export default function AdminPage() {
  const toast = useToast();
  const [events, setEvents] = useState<EventItem[] | null>(null);
  const [dialog, setDialog] = useState<Dialog>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const page = await api.searchEvents({ include_past: true, sort: "-date", limit: 100 });
      setEvents(page.items);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load events");
    }
  }, []);
  useEffect(() => { void load(); }, [load]);

  const close = () => setDialog(null);

  const save = async (input: EventInput) => {
    if (dialog?.kind === "edit") {
      await api.updateEvent(dialog.event.id, input);
      toast.success("Event updated");
    } else {
      await api.createEvent(input);
      toast.success("Event created");
    }
    close();
    void load();
  };

  const remove = async () => {
    if (dialog?.kind !== "delete") return;
    try {
      await api.deleteEvent(dialog.event.id);
      toast.success("Event deleted");
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not delete");
    }
    close();
    void load();
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-4xl font-extrabold sm:text-5xl">Manage events</h1>
          <p className="mt-2 text-ink-soft">Create, edit and remove events, or add seats.</p>
        </div>
        <button onClick={() => setDialog({ kind: "create" })} className="rounded-xl bg-brand px-5 py-3 font-bold text-white hover:bg-brand-deep">
          Add event
        </button>
      </div>

      {error && <p role="alert" className="mt-6 rounded-xl bg-danger/10 px-4 py-3 font-semibold text-danger">{error}</p>}

      <div className="mt-6 overflow-x-auto rounded-2xl bg-stock shadow-[0_1px_0_var(--color-line)]">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="border-b border-line text-ink-soft">
            <tr>
              <th className="p-3 font-semibold">Code</th>
              <th className="p-3 font-semibold">Event</th>
              <th className="p-3 font-semibold">When</th>
              <th className="p-3 text-right font-semibold">Price</th>
              <th className="p-3 text-right font-semibold">Seats</th>
              <th className="p-3"><span className="sr-only">Actions</span></th>
            </tr>
          </thead>
          <tbody>
            {events?.map((e) => (
              <tr key={e.id} className="border-b border-line/60 last:border-0">
                <td className="p-3 font-mono text-xs">{e.event_code}</td>
                <td className="p-3">
                  <p className="font-bold">{e.name}</p>
                  <p className="text-ink-soft">{e.venue} · <span className="capitalize">{e.category}</span></p>
                </td>
                <td className="p-3">
                  {formatDateTime(e.starts_at)}
                  {hasStarted(e) && <span className="ml-2 rounded-full bg-page px-2 py-0.5 text-xs font-bold text-ink-soft">Past</span>}
                </td>
                <td className="p-3 text-right">{formatPrice(e.ticket_price)}</td>
                <td className="p-3 text-right font-semibold">{e.seats_available}</td>
                <td className="whitespace-nowrap p-3 text-right">
                  <button className={action} onClick={() => setDialog({ kind: "seats", event: e })}>Add seats</button>
                  <button className={action} onClick={() => setDialog({ kind: "edit", event: e })}>Edit</button>
                  <button className={`${action} text-danger`} onClick={() => setDialog({ kind: "delete", event: e })}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {events?.length === 0 && <div className="p-4"><EmptyState title="No events yet" hint="Add the first one." /></div>}
      </div>

      {(dialog?.kind === "create" || dialog?.kind === "edit") && (
        <EventFormModal event={dialog.kind === "edit" ? dialog.event : undefined} onSubmit={save} onClose={close} />
      )}
      {dialog?.kind === "delete" && (
        <ConfirmDialog
          title="Delete this event?"
          message={`"${dialog.event.name}" will be removed. Events with confirmed bookings can't be deleted.`}
          confirmLabel="Delete event"
          onConfirm={remove}
          onClose={close}
        />
      )}
      {dialog?.kind === "seats" && (
        <AddSeatsModal event={dialog.event} onClose={close} onDone={() => { close(); void load(); }} />
      )}
    </main>
  );
}

function AddSeatsModal({ event, onClose, onDone }: { event: EventItem; onClose: () => void; onDone: () => void }) {
  const toast = useToast();
  const [seats, setSeats] = useState("10");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const updated = await api.addSeats(event.id, Number(seats));
      toast.success(`${event.name} now has ${updated.seats_available} seats`);
      onDone();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add seats");
      setBusy(false);
    }
  };

  return (
    <Modal title={`Add seats to ${event.name}`} onClose={onClose}>
      <form onSubmit={submit}>
        <p className="text-sm text-ink-soft">Currently {event.seats_available} seats available.</p>
        <label className="mt-4 block text-sm font-semibold">Seats to add
          <input className="mt-1 w-full rounded-xl border-2 border-line px-3 py-2 outline-none focus:border-brand" type="number" min="1" step="1" value={seats} onChange={(e) => setSeats(e.target.value)} required />
        </label>
        {error && <p role="alert" className="mt-3 rounded-lg bg-danger/10 px-3 py-2 text-sm font-semibold text-danger">{error}</p>}
        <button disabled={busy} className="mt-5 w-full rounded-xl bg-brand py-3 font-bold text-white hover:bg-brand-deep disabled:opacity-60">Add seats</button>
      </form>
    </Modal>
  );
}
