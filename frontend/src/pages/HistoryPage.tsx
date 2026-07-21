import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { fetchJobs } from "../api";
import type { JobStats } from "../types";
import { formatBytes, formatDate, formatMs, shortId } from "../utils";

export function HistoryPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState<JobStats[]>([]);
  const [total, setTotal] = useState(0);
  const [status, setStatus] = useState("");
  const [sortBy, setSortBy] = useState("created_at");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchJobs({
      limit: 100,
      status: status || undefined,
      sort_by: sortBy,
      sort_dir: "desc",
    })
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .finally(() => setLoading(false));
  }, [status, sortBy]);

  return (
    <section className="panel">
      <div className="section-title">
        <div>
          <h2 style={{ margin: 0 }}>Lịch sử generate</h2>
          <p className="sub" style={{ marginBottom: 0 }}>
            {total} jobs · click để xem chi tiết
          </p>
        </div>
      </div>

      <div className="toolbar">
        <div className="field">
          <label>Status</label>
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">Tất cả</option>
            <option value="done">done</option>
            <option value="failed">failed</option>
            <option value="processing">processing</option>
          </select>
        </div>
        <div className="field">
          <label>Sort</label>
          <select value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="created_at">Thời gian</option>
            <option value="latency">Latency</option>
            <option value="size">Kích thước file</option>
          </select>
        </div>
      </div>

      <div className="table-wrap">
        {loading ? (
          <p className="sub">Đang tải…</p>
        ) : items.length === 0 ? (
          <p className="sub">
            Chưa có job nào. <Link to="/">Upload ảnh đầu tiên</Link>
          </p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Job</th>
                <th>File</th>
                <th>Size</th>
                <th>Latency</th>
                <th>Device</th>
                <th>Coverage</th>
                <th>Status</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {items.map((j) => (
                <tr
                  key={j.job_id}
                  className="clickable"
                  onClick={() => navigate(`/jobs/${j.job_id}`)}
                >
                  <td className="mono">{shortId(j.job_id)}</td>
                  <td>{j.image?.filename ?? "—"}</td>
                  <td>
                    {j.image ? `${j.image.width}×${j.image.height}` : "—"}
                    <div className="sub" style={{ margin: 0 }}>
                      {formatBytes(j.image?.size_bytes)}
                    </div>
                  </td>
                  <td className="mono">{formatMs(j.timing?.total_ms)}</td>
                  <td>{j.model?.device ?? "—"}</td>
                  <td>{j.quality ? `${j.quality.mask_coverage_pct}%` : "—"}</td>
                  <td>
                    <span className={`badge ${j.status}`}>{j.status}</span>
                  </td>
                  <td>{formatDate(j.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  );
}
