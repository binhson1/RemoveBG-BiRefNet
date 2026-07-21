import type { JobStats } from "../types";
import { formatMs } from "../utils";

interface Props {
  job: JobStats;
}

export function TimingBars({ job }: Props) {
  const t = job.timing;
  if (!t) return null;
  const max = Math.max(t.preprocess_ms, t.inference_ms, t.postprocess_ms, 1);
  const rows = [
    { label: "Preprocess", value: t.preprocess_ms },
    { label: "Inference", value: t.inference_ms },
    { label: "Postprocess", value: t.postprocess_ms },
  ];
  return (
    <div className="timing-bars">
      {rows.map((r) => (
        <div className="bar-row" key={r.label}>
          <span>{r.label}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${(r.value / max) * 100}%` }} />
          </div>
          <span className="mono">{formatMs(r.value)}</span>
        </div>
      ))}
    </div>
  );
}
