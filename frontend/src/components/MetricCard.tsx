type MetricCardProps = {
  label: string;
  value: string;
  accent: string;
  hint: string;
};

export function MetricCard({ label, value, accent, hint }: MetricCardProps) {
  return (
    <article className="metric-card">
      <div className="metric-label">{label}</div>
      <div className="metric-value" style={{ color: accent }}>
        {value}
      </div>
      <p className="metric-hint">{hint}</p>
    </article>
  );
}
