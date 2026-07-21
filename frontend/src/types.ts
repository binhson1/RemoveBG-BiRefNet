export type JobStatus = "queued" | "processing" | "done" | "failed";

export interface RemoveBgOptions {
  keep_original_size: boolean;
  background: string;
  infer_size?: number | null;
}

export interface ImageInfo {
  filename: string;
  width: number;
  height: number;
  format: string;
  size_bytes: number;
  channels: string;
  preprocess_width?: number | null;
  preprocess_height?: number | null;
  output_width?: number | null;
  output_height?: number | null;
  output_format?: string | null;
  output_size_bytes?: number | null;
}

export interface ModelInfo {
  model_name: string;
  model_id: string;
  device: string;
  gpu_name?: string | null;
  precision: string;
  input_resolution: number;
  batch_size: number;
}

export interface TimingStats {
  model_load_ms?: number | null;
  preprocess_ms: number;
  inference_ms: number;
  postprocess_ms: number;
  total_ms: number;
  throughput_mpps?: number | null;
}

export interface MemoryStats {
  peak_gpu_mb?: number | null;
  peak_ram_mb?: number | null;
}

export interface QualityStats {
  mask_coverage_pct: number;
  mean_alpha: number;
  soft_edge_ratio_pct: number;
  has_alpha_matting: boolean;
}

export interface JobStats {
  job_id: string;
  status: JobStatus;
  created_at: string;
  started_at?: string | null;
  finished_at?: string | null;
  error_message?: string | null;
  image?: ImageInfo | null;
  model?: ModelInfo | null;
  timing?: TimingStats | null;
  memory?: MemoryStats | null;
  quality?: QualityStats | null;
  session_id?: string | null;
  user_agent?: string | null;
  options?: RemoveBgOptions | null;
  input_url?: string | null;
  result_url?: string | null;
}

export interface JobListResponse {
  total: number;
  items: JobStats[];
}

export interface SummaryStats {
  total_jobs: number;
  success_count: number;
  failed_count: number;
  success_rate: number;
  avg_latency_ms: number;
  avg_inference_ms: number;
  avg_mask_coverage_pct: number;
  total_images_processed: number;
  device_usage: Record<string, number>;
  recent_jobs: JobStats[];
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  model_id: string;
  device: string;
  gpu_name?: string | null;
  precision: string;
  details: Record<string, unknown>;
}
