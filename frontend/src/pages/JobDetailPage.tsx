import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Download } from "lucide-react";
import { fetchJob, resultUrl } from "../api";
import type { JobStats } from "../types";
import { JobDetailStats } from "../components/JobDetailStats";

export function JobDetailPage() {
  const { jobId } = useParams();
  const [job, setJob] = useState<JobStats | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!jobId) return;
    fetchJob(jobId)
      .then(setJob)
      .catch((e) => setError(e instanceof Error ? e.message : "Not found"));
  }, [jobId]);

  if (error) {
    return (
      <section className="panel">
        <p style={{ color: "var(--danger)" }}>{error}</p>
        <Link to="/history">← Quay lại history</Link>
      </section>
    );
  }

  if (!job) {
    return (
      <section className="panel">
        <p className="sub">Đang tải job…</p>
      </section>
    );
  }

  return (
    <div className="detail-grid">
      <section className="panel">
        <div className="section-title">
          <div>
            <h2 style={{ margin: 0 }}>Job detail</h2>
            <p className="sub" style={{ marginBottom: 0 }}>
              <Link to="/history">History</Link> / {job.job_id.slice(0, 8)}
            </p>
          </div>
          {job.status === "done" && (
            <a className="btn btn-ghost" href={resultUrl(job.job_id)} download>
              <Download size={15} /> Download
            </a>
          )}
        </div>
        <div className="compare">
          <div className="preview-stage">
            <span className="compare-label">Original</span>
            <img src={`/api/jobs/${job.job_id}/input`} alt="input" />
          </div>
          <div className="preview-stage">
            <span className="compare-label">Result</span>
            {job.status === "done" ? (
              <img src={resultUrl(job.job_id)} alt="result" />
            ) : (
              <div className="empty">{job.error_message || job.status}</div>
            )}
          </div>
        </div>
      </section>
      <section className="panel">
        <JobDetailStats job={job} />
      </section>
    </div>
  );
}
