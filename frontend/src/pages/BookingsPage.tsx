import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/endpoints";
import type { Booking } from "../api/types";
import BookingCard from "../components/BookingCard";
import ConfirmDialog from "../components/ConfirmDialog";
import { CardSkeleton, EmptyState } from "../components/Skeletons";
import { useToast } from "../components/Toast";

export default function BookingsPage() {
  const toast = useToast();
  const [bookings, setBookings] = useState<Booking[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [cancelling, setCancelling] = useState<Booking | null>(null);
  const [filter, setFilter] = useState<"all" | "confirmed" | "cancelled">("all");

  const load = useCallback(async () => {
    try {
      setBookings(await api.myBookings());
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load bookings");
    }
  }, []);
  useEffect(() => { void load(); }, [load]);

  const cancel = async () => {
    if (!cancelling) return;
    try {
      await api.cancelBooking(cancelling.id);
      toast.success("Booking cancelled. Your tickets were released.");
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "Could not cancel");
    }
    setCancelling(null);
    void load();
  };

  const shown = bookings?.filter((b) => filter === "all" || b.status === filter) ?? [];

  return (
    <main className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-4xl font-extrabold sm:text-5xl">My bookings</h1>

      <div className="mt-5 flex gap-2" role="group" aria-label="Filter by status">
        {(["all", "confirmed", "cancelled"] as const).map((f) => (
          <button key={f} type="button" aria-pressed={filter === f} onClick={() => setFilter(f)}
            className={`rounded-full px-4 py-1.5 text-sm font-bold capitalize ${filter === f ? "bg-ink text-white" : "bg-white text-ink-soft hover:bg-stock"}`}>
            {f}
          </button>
        ))}
      </div>

      {error && <p role="alert" className="mt-6 rounded-xl bg-danger/10 px-4 py-3 font-semibold text-danger">{error}</p>}

      <div className="mt-6 space-y-4">
        {bookings === null && !error && <><CardSkeleton /><CardSkeleton /></>}
        {shown.map((b) => <BookingCard key={b.id} booking={b} onCancel={setCancelling} />)}
      </div>

      {bookings && shown.length === 0 && (
        <EmptyState
          title={bookings.length === 0 ? "No bookings yet" : `No ${filter} bookings`}
          hint={bookings.length === 0 ? "Find something worth leaving the house for." : undefined}
        />
      )}
      {bookings?.length === 0 && (
        <p className="mt-4 text-center"><Link to="/" className="font-bold text-brand underline">Browse events</Link></p>
      )}

      {cancelling && (
        <ConfirmDialog
          title="Cancel this booking?"
          message={`${cancelling.tickets} ticket(s) for ${cancelling.event.name} will be released back to other buyers.`}
          confirmLabel="Yes, cancel"
          onConfirm={cancel}
          onClose={() => setCancelling(null)}
        />
      )}
    </main>
  );
}
