"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { formatUSD } from "@/lib/i18n";

const PIE_COLORS = ["#2563eb", "#059669", "#7c3aed", "#d97706", "#0891b2", "#e11d48"];

export function TrendChart({
  data,
  primaryKey = "gross",
  secondaryKey = "net",
  primaryLabel = "Gross Payroll",
  secondaryLabel = "Net Pay",
}: {
  data: any[];
  primaryKey?: string;
  secondaryKey?: string;
  primaryLabel?: string;
  secondaryLabel?: string;
}) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="hpmsGradPrimary" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#2563eb" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#2563eb" stopOpacity={0.02} />
            </linearGradient>
            <linearGradient id="hpmsGradSecondary" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#10b981" stopOpacity={0.28} />
              <stop offset="95%" stopColor="#10b981" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis dataKey="period" tick={{ fontSize: 11, fill: "var(--muted)" }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: "var(--muted)" }} axisLine={false} tickLine={false} tickFormatter={(v) => `$${Math.round(v / 1000)}k`} />
          <Tooltip
            contentStyle={{
              backgroundColor: "var(--card)",
              borderColor: "var(--border)",
              borderRadius: "12px",
              fontSize: "12px",
              color: "var(--fg)",
            }}
            formatter={(val: any) => formatUSD(val)}
          />
          <Area type="monotone" dataKey={primaryKey} name={primaryLabel} stroke="#2563eb" strokeWidth={2.2} fill="url(#hpmsGradPrimary)" />
          <Area type="monotone" dataKey={secondaryKey} name={secondaryLabel} stroke="#10b981" strokeWidth={2} fill="url(#hpmsGradSecondary)" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export function Donut({ data, isCurrency = true }: { data: { name: string; value: number }[]; isCurrency?: boolean }) {
  return (
    <div className="h-72 w-full flex flex-col">
      <div className="flex-1 min-h-0">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" innerRadius={54} outerRadius={84} paddingAngle={3}>
              {data.map((_, idx) => (
                <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "var(--card)",
                borderColor: "var(--border)",
                borderRadius: "12px",
                fontSize: "12px",
                color: "var(--fg)",
              }}
              formatter={(val: any) => (isCurrency ? formatUSD(val) : `${val} staff`)}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="grid grid-cols-2 gap-1.5 pt-2 text-[11px]">
        {data.slice(0, 6).map((item, idx) => (
          <div key={item.name} className="flex items-center justify-between gap-1.5 truncate">
            <span className="flex items-center gap-1.5 truncate">
              <span className="h-2.5 w-2.5 rounded-full shrink-0" style={{ background: PIE_COLORS[idx % PIE_COLORS.length] }} />
              <span className="truncate text-muted">{item.name}</span>
            </span>
            <span className="font-semibold tabular-nums shrink-0">{isCurrency ? formatUSD(item.value) : item.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
