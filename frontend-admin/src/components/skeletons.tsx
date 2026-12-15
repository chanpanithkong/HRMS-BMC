export function DashboardSkeleton() {
  return (
    <div className="p-6 space-y-6">
      <div className="h-10 w-72 rounded-xl skeleton-shimmer" />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-28 rounded-2xl skeleton-shimmer" />
        ))}
      </div>
      <div className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 h-72 rounded-2xl skeleton-shimmer" />
        <div className="h-72 rounded-2xl skeleton-shimmer" />
      </div>
    </div>
  );
}

export function TableSkeleton() {
  return (
    <div className="p-6 space-y-4">
      <div className="h-9 w-56 rounded-xl skeleton-shimmer" />
      <div className="rounded-2xl border border-border bg-card p-4 space-y-3">
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <div key={i} className="h-9 w-full rounded-lg skeleton-shimmer" />
        ))}
      </div>
    </div>
  );
}
