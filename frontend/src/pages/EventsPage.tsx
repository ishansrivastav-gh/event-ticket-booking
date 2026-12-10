import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api/endpoints";
import type { Category, EventItem, Page } from "../api/types";
import BookModal from "../components/BookModal";
import EventCard from "../components/EventCard";
import { CardSkeleton, EmptyState } from "../components/Skeletons";
import { useToast } from "../components/Toast";
import { formatPrice } from "../lib/eventStatus";

const CATEGORIES: Category[] = ["concert", "conference", "sports", "theatre"];
const LIMIT = 9;
const input = "w-full rounded-xl border-2 border-line bg-white px-3 py-2 text-sm outline-none focus:border-brand";

export default function EventsPage() {
  const [params, setParams] = useSearchParams();
  const toast = useToast();
  const [data, setData] = useState<Page<EventItem> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [booking, setBooking] = useState<EventItem | null>(null);
  const [q, setQ] = useState(params.get("q") ?? "");

  const get = (key: string) => params.get(key) ?? "";
  const page = Number(get("page")) || 1;

  const setParam = useCallback(
    (key: string, value: string) =>
      setParams((prev) => {
        const next = new URLSearchParams(prev);
        if (value) next.set(key, value);
        else next.delete(key);
        if (key !== "page") next.delete("page");
        return next;
      }, { replace: true }),
    [setParams],
  );

  // Debounce the free-text box so we don't fire a request per keystroke.
  useEffect(() => {
    const t = setTimeout(() => q !== get("q") && setParam("q", q), 350);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setData(
        await api.searchEvents({
          q: get("q"),
          category: get("category") as Category | "",
          date_from: get("date_from") ? new Date(get("date_from")).toISOString() : undefined,
          date_to: get("date_to") ? new Date(`${get("date_to")}T23:59:59`).toISOString() : undefined,
          min_price: get("min_price"),
          max_price: get("max_price"),
          sort: get("sort") || "date",
          page,
          limit: LIMIT,
        }),
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load events");
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params]);

  useEffect(() => { void load(); }, [load]);

  const confirmBooking = async (tickets: number) => {
    if (!booking) return;
    const result = await api.book(booking.id, tickets);
    toast.success(`Booked ${result.tickets} ticket${result.tickets > 1 ? "s" : ""} for ${formatPrice(result.total_price)}`);
    setBooking(null);
    void load();
  };

  const totalPages = data ? Math.max(1, Math.ceil(data.total / LIMIT)) : 1;
  const filtersActive = ["q", "category", "date_from", "date_to", "min_price", "max_price"].some((k) => get(k));

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="text-4xl font-extrabold sm:text-5xl">What's on</h1>
      <p className="mt-2 text-ink-soft">Upcoming events, soonest first.</p>

      <section aria-label="Filters" className="mt-6 rounded-2xl bg-stock p-4 shadow-[0_1px_0_var(--color-line)]">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <label className="text-xs font-semibold lg:col-span-2">
            Search
            <input className={`${input} mt-1`} type="search" placeholder="Name or keyword" value={q} onChange={(e) => setQ(e.target.value)} />
          </label>
          <label className="text-xs font-semibold">
            Category
            <select className={`${input} mt-1`} value={get("category")} onChange={(e) => setParam("category", e.target.value)}>
              <option value="">All</option>
              {CATEGORIES.map((c) => <option key={c} value={c} className="capitalize">{c}</option>)}
            </select>
          </label>
          <label className="text-xs font-semibold">
            From
            <input className={`${input} mt-1`} type="date" value={get("date_from")} onChange={(e) => setParam("date_from", e.target.value)} />
          </label>
          <label className="text-xs font-semibold">
            To
            <input className={`${input} mt-1`} type="date" value={get("date_to")} onChange={(e) => setParam("date_to", e.target.value)} />
          </label>
          <label className="text-xs font-semibold">
            Sort
            <select className={`${input} mt-1`} value={get("sort") || "date"} onChange={(e) => setParam("sort", e.target.value)}>
              <option value="date">Soonest</option>
              <option value="-date">Latest</option>
              <option value="price">Price: low to high</option>
              <option value="-price">Price: high to low</option>
            </select>
          </label>
          <label className="text-xs font-semibold">
            Min price
            <input className={`${input} mt-1`} type="number" min="0" value={get("min_price")} onChange={(e) => setParam("min_price", e.target.value)} />
          </label>
          <label className="text-xs font-semibold">
            Max price
            <input className={`${input} mt-1`} type="number" min="0" value={get("max_price")} onChange={(e) => setParam("max_price", e.target.value)} />
          </label>
          {filtersActive && (
            <button type="button" onClick={() => { setQ(""); setParams({}, { replace: true }); }} className="self-end rounded-xl px-3 py-2 text-sm font-bold text-brand hover:bg-page">
              Clear filters
            </button>
          )}
        </div>
      </section>

      {error && (
        <p role="alert" className="mt-6 rounded-xl bg-danger/10 px-4 py-3 font-semibold text-danger">
          {error} <button className="underline" onClick={() => void load()}>Retry</button>
        </p>
      )}

      <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3" aria-busy={loading}>
        {loading && !data
          ? Array.from({ length: 6 }, (_, i) => <CardSkeleton key={i} />)
          : data?.items.map((event) => <EventCard key={event.id} event={event} onBook={setBooking} />)}
      </div>

      {!loading && data && data.items.length === 0 && (
        <EmptyState title="No events match" hint={filtersActive ? "Try widening your filters." : "Check back soon."} />
      )}

      {data && data.total > LIMIT && (
        <nav className="mt-8 flex items-center justify-center gap-4" aria-label="Pagination">
          <button className="rounded-xl border-2 border-line px-4 py-2 font-semibold disabled:opacity-40" disabled={page <= 1} onClick={() => setParam("page", String(page - 1))}>Previous</button>
          <span className="text-sm font-semibold">Page {page} of {totalPages}</span>
          <button className="rounded-xl border-2 border-line px-4 py-2 font-semibold disabled:opacity-40" disabled={page >= totalPages} onClick={() => setParam("page", String(page + 1))}>Next</button>
        </nav>
      )}

      {booking && <BookModal event={booking} onConfirm={confirmBooking} onClose={() => setBooking(null)} />}
    </main>
  );
}
