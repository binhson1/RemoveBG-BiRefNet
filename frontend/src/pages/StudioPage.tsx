import { useCallback, useEffect, useRef, useState, type DragEvent } from "react";
import { Download, ImagePlus, Loader2, Sparkles } from "lucide-react";
import { fetchHealth, inputUrl, removeBackground, resultUrl } from "../api";
import type { HealthResponse, JobStats } from "../types";
import { JobDetailStats } from "../components/JobDetailStats";

interface Props {
  onToast: (msg: string, type?: "ok" | "error") => void;
}

export function StudioPage({ onToast }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [drag, setDrag] = useState(false);
  const [busy, setBusy] = useState(false);
  const [job, setJob] = useState<JobStats | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [keepSize, setKeepSize] = useState(true);
  const [background, setBackground] = useState("transparent");
  const [inferSize, setInferSize] = useState(1024);
  const [customColor, setCustomColor] = useState("#00c853");

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setHealth(null));
  }, []);

  const pickFile = useCallback((f: File | null) => {
    if (!f) return;
    if (!f.type.startsWith("image/")) {
      onToast("Chỉ nhận file ảnh (JPG/PNG/WEBP)", "error");
      return;
    }
    setFile(f);
    setJob(null);
    const url = URL.createObjectURL(f);
    setPreview(url);
  }, [onToast]);

  const onDrop = (e: DragEvent) => {
    e.preventDefault();
    setDrag(false);
    const f = e.dataTransfer.files?.[0];
    pickFile(f ?? null);
  };

  const run = async () => {
    if (!file) return;
    setBusy(true);
    try {
      const bg = background === "color" ? customColor : "transparent";
      const result = await removeBackground(file, {
        keepOriginalSize: keepSize,
        background: bg,
        inferSize,
      });
      setJob(result);
      if (result.status === "done") {
        onToast(`Xong trong ${(result.timing?.total_ms ?? 0).toFixed(0)} ms`);
      } else {
        onToast(result.error_message || "Xử lý thất bại", "error");
      }
    } catch (err) {
      onToast(err instanceof Error ? err.message : "Lỗi không xác định", "error");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="hero-row">
      <section className="panel">
        <h2>Upload & xử lý</h2>
        <p className="sub">Kéo thả ảnh hoặc chọn file · BiRefNet tách nền chính xác</p>

        <div
          className={`dropzone ${drag ? "active" : ""}`}
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault();
            setDrag(true);
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={onDrop}
        >
          <ImagePlus size={28} color="var(--accent)" />
          <strong>{file ? file.name : "Thả ảnh vào đây"}</strong>
          <span>JPG, PNG, WEBP · tối đa 25MB</span>
          <input
            ref={inputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            hidden
            onChange={(e) => pickFile(e.target.files?.[0] ?? null)}
          />
        </div>

        <div className="options">
          <div className="field">
            <label>Infer size</label>
            <select value={inferSize} onChange={(e) => setInferSize(Number(e.target.value))}>
              <option value={512}>512</option>
              <option value={768}>768</option>
              <option value={1024}>1024</option>
              <option value={1536}>1536</option>
            </select>
          </div>
          <div className="field">
            <label>Background</label>
            <select value={background} onChange={(e) => setBackground(e.target.value)}>
              <option value="transparent">Trong suốt</option>
              <option value="color">Màu tùy chọn</option>
            </select>
          </div>
          <div className="field">
            <label>Màu nền</label>
            <input
              type="color"
              value={customColor}
              disabled={background !== "color"}
              onChange={(e) => setCustomColor(e.target.value)}
            />
          </div>
        </div>

        <div className="field inline">
          <input
            id="keep"
            type="checkbox"
            checked={keepSize}
            onChange={(e) => setKeepSize(e.target.checked)}
          />
          <label htmlFor="keep">Giữ kích thước gốc ở output</label>
        </div>

        <button className="btn btn-primary" disabled={!file || busy} onClick={run}>
          {busy ? (
            <>
              <span className="spinner" /> Đang xóa nền…
            </>
          ) : (
            <>
              <Sparkles size={16} /> Remove background
            </>
          )}
        </button>

        <div className="health-pill">
          <span className={`dot ${health?.model_loaded ? "on" : ""}`} />
          {health
            ? `${health.model_loaded ? "Model ready" : "Model chưa load"} · ${health.device}${
                health.gpu_name ? ` · ${health.gpu_name}` : ""
              } · ${health.precision}`
            : "Không kết nối được backend"}
        </div>
      </section>

      <section className="panel">
        <div className="section-title">
          <div>
            <h2 style={{ margin: 0 }}>Preview</h2>
            <p className="sub" style={{ marginBottom: 0 }}>
              So sánh trước / sau
            </p>
          </div>
          {job?.status === "done" && (
            <a className="btn btn-ghost" href={resultUrl(job.job_id)} download>
              <Download size={15} /> Download PNG
            </a>
          )}
        </div>

        <div className="compare">
          <div className="preview-stage">
            <span className="compare-label">Original</span>
            {preview ? (
              <img src={preview} alt="original" />
            ) : (
              <div className="empty">Chưa có ảnh</div>
            )}
          </div>
          <div className="preview-stage">
            <span className="compare-label">Result</span>
            {busy ? (
              <div className="empty">
                <Loader2 className="spin" style={{ animation: "spin 0.8s linear infinite" }} />
                <div style={{ marginTop: 8 }}>Đang inference…</div>
              </div>
            ) : job?.status === "done" ? (
              <img src={resultUrl(job.job_id)} alt="result" />
            ) : job?.status === "failed" ? (
              <div className="empty" style={{ color: "var(--danger)" }}>
                {job.error_message}
              </div>
            ) : (
              <div className="empty">Kết quả sẽ hiện tại đây</div>
            )}
          </div>
        </div>
      </section>

      {job && (
        <section className="panel" style={{ gridColumn: "1 / -1", marginTop: 0 }}>
          <div className="detail-grid">
            <JobDetailStats job={job} />
            <div>
              <h3 style={{ marginTop: 0 }}>Job meta</h3>
              <div className="kv">
                <div className="kv-item">
                  <div className="k">Job ID</div>
                  <div className="v mono">{job.job_id}</div>
                </div>
                <div className="kv-item">
                  <div className="k">Created</div>
                  <div className="v">{new Date(job.created_at).toLocaleString("vi-VN")}</div>
                </div>
                {job.input_url && (
                  <div className="kv-item">
                    <div className="k">Input URL</div>
                    <div className="v mono">{inputUrl(job.job_id)}</div>
                  </div>
                )}
                {job.result_url && (
                  <div className="kv-item">
                    <div className="k">Result URL</div>
                    <div className="v mono">{resultUrl(job.job_id)}</div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
