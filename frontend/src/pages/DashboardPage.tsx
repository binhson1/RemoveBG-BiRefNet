import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchSummary } from "../api";
import type { SummaryStats } from "../types";
import { formatDate, formatMs, shortId } from "../utils";

export function DashboardPage() {
  const [summary, setSummary] = useState<SummaryStats | null>(null);

  useEffect(() => {
    fetchSummary().then(setSummary).catch(console.error);
  }, []);

  if (!summary) {
    return (
      <section className="panel">
        <p className="sub">Đang tải dashboard…</p>
      </section>
    );
  }

  return (
    <>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="label">Tổng jobs</div>
          <div className="value">{summary.total_jobs}</div>
        </div>
        <div className="stat-card">
          <div className="label">Success rate</div>
          <div className="value">{summary.success_rate.toFixed(1)}%</div>
        </div>
        <div className="stat-card">
          <div className="label">Avg latency</div>
          <div className="value">{formatMs(summary.avg_latency_ms)}</div>
        </div>
        <div className="stat-card">
          <div className="label">Avg inference</div>
          <div className="value">{formatMs(summary.avg_inference_ms)}</div>
        </div>
      </div>

      <div className="hero-row">
        <section className="panel">
          <h2>Device usage</h2>
          <p className="sub">Phân bố device qua các lần gen thành công</p>
          {Object.keys(summary.device_usage).length === 0 ? (
            <p className="sub">Chưa có dữ liệu</p>
          ) : (
            <div className="kv">
              {Object.entries(summary.device_usage).map(([device, count]) => (
                <div className="kv-item" key={device}>
                  <div className="k">{device}</div>
                  <div className="v">{count} jobs</div>
                </div>
              ))}
              <div className="kv-item">
                <div className="k">Ảnh đã xử lý</div>
                <div className="v">{summary.total_images_processed}</div>
              </div>
              <div className="kv-item">
                <div className="k">Avg mask coverage</div>
                <div className="v">{summary.avg_mask_coverage_pct.toFixed(1)}%</div>
              </div>
              <div className="kv-item">
                <div className="k">Failed</div>
                <div className="v">{summary.failed_count}</div>
              </div>
            </div>
          )}
        </section>

        <section className="panel">
          <h2>Recent jobs</h2>
          <p className="sub">8 lần gen gần nhất</p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Job</th>
                  <th>Latency</th>
                  <th>Status</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {summary.recent_jobs.map((j) => (
                  <tr key={j.job_id}>
                    <td>
                      <Link className="mono" to={`/jobs/${j.job_id}`}>
                        {shortId(j.job_id)}
                      </Link>
                    </td>
                    <td className="mono">{formatMs(j.timing?.total_ms)}</td>
                    <td>
                      <span className={`badge ${j.status}`}>{j.status}</span>
                    </td>
                    <td>{formatDate(j.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </>
  );
}
