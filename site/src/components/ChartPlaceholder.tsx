interface ChartPlaceholderProps {
  title: string;
  description: string;
}

export function ChartPlaceholder({ title, description }: ChartPlaceholderProps) {
  return (
    <section className="chart-placeholder">
      <h3>{title}</h3>
      <p>{description}</p>
      <div className="chart-placeholder-box">未来可在此处接入轻量静态图表 JSON。</div>
    </section>
  );
}
