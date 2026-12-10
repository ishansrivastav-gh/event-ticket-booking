export function CardSkeleton() {
  return (
    <div className="rounded-2xl bg-stock p-5" aria-hidden="true">
      <div className="flex gap-4">
        <div className="skeleton h-16 w-14 rounded-xl" />
        <div className="flex-1 space-y-2">
          <div className="skeleton h-3 w-1/4 rounded" />
          <div className="skeleton h-5 w-3/4 rounded" />
          <div className="skeleton h-3 w-1/2 rounded" />
        </div>
      </div>
      <div className="skeleton mt-8 h-10 rounded-xl" />
    </div>
  );
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="rounded-2xl border-2 border-dashed border-line px-6 py-14 text-center">
      <p className="font-display text-xl font-bold">{title}</p>
      {hint && <p className="mt-1 text-ink-soft">{hint}</p>}
    </div>
  );
}
