import type { ReactNode } from "react";
import type { JobStats } from "../types";
import { formatBytes, formatMs } from "../utils";
import { TimingBars } from "./TimingBars";

interface Props {
  job: JobStats;
}

function Item({ k, v }: { k: string; v: ReactNode }) {
  return (
    <div className="kv-item">
      <div className="k">{k}</div>
      <div className="v">{v}</div>
    </div>
  );
}

export function JobDetailStats({ job }: Props) {
  return (
    <div>
      <div className="section-title">
        <h2 style={{ margin: 0 }}>Thông số lần gen</h2>
        <span className={`badge ${job.status}`}>{job.status}</span>
      </div>

      {job.error_message && (
        <p style={{ color: "var(--danger)", marginTop: 0 }}>{job.error_message}</p>
      )}

      <h3 style={{ fontSize: "0.85rem", color: "var(--text-muted)", marginBottom: "0.5rem" }}>
        Ảnh
      </h3>
      <div className="kv">
        <Item k="Filename" v={job.image?.filename ?? "—"} />
        <Item
          k="Kích thước gốc"
          v={job.image ? `${job.image.width}×${job.image.height}` : "—"}
        />
        <Item k="Format" v={`${job.image?.format ?? "—"} / ${job.image?.channels ?? "—"}`} />
        <Item k="Dung lượng input" v={formatBytes(job.image?.size_bytes)} />
        <Item
          k="Preprocess"
          v={
            job.image?.preprocess_width
              ? `${job.image.preprocess_width}×${job.image.preprocess_height}`
              : "—"
          }
        />
        <Item k="Output size" v={formatBytes(job.image?.output_size_bytes)} />
      </div>

      <h3 style={{ fontSize: "0.85rem", color: "var(--text-muted)", margin: "1rem 0 0.5rem" }}>
        Model & device
      </h3>
      <div className="kv">
        <Item k="Model" v={job.model?.model_name ?? "—"} />
        <Item k="Checkpoint" v={<span className="mono">{job.model?.model_id ?? "—"}</span>} />
        <Item k="Device" v={job.model?.device ?? "—"} />
        <Item k="GPU" v={job.model?.gpu_name ?? "—"} />
        <Item k="Precision" v={job.model?.precision ?? "—"} />
        <Item k="Infer resolution" v={job.model ? `${job.model.input_resolution}px` : "—"} />
      </div>

      <h3 style={{ fontSize: "0.85rem", color: "var(--text-muted)", margin: "1rem 0 0.5rem" }}>
        Hiệu năng
      </h3>
      <div className="kv">
        <Item k="Total latency" v={formatMs(job.timing?.total_ms)} />
        <Item k="Inference" v={formatMs(job.timing?.inference_ms)} />
        <Item k="Throughput" v={job.timing?.throughput_mpps != null ? `${job.timing.throughput_mpps} MP/s` : "—"} />
        <Item k="Model load" v={formatMs(job.timing?.model_load_ms)} />
        <Item k="Peak GPU" v={job.memory?.peak_gpu_mb != null ? `${job.memory.peak_gpu_mb} MB` : "—"} />
        <Item k="Peak RAM" v={job.memory?.peak_ram_mb != null ? `${job.memory.peak_ram_mb} MB` : "—"} />
      </div>
      <TimingBars job={job} />

      <h3 style={{ fontSize: "0.85rem", color: "var(--text-muted)", margin: "1rem 0 0.5rem" }}>
        Chất lượng mask
      </h3>
      <div className="kv">
        <Item k="Foreground coverage" v={job.quality ? `${job.quality.mask_coverage_pct}%` : "—"} />
        <Item k="Mean alpha" v={job.quality?.mean_alpha ?? "—"} />
        <Item k="Soft edge ratio" v={job.quality ? `${job.quality.soft_edge_ratio_pct}%` : "—"} />
        <Item k="Alpha matting" v={job.quality?.has_alpha_matting ? "Yes" : "No"} />
      </div>
    </div>
  );
}
