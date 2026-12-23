import {
  CheckCircle2,
  XCircle,
  AlertCircle,
  Download,
  Share2,
  RotateCcw,
  Shield,
  Eye,
  Mic,
  Hash,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import axios from "axios";

interface AnalysisResult {
  verdict?: "FAKE" | "REAL" | "UNCERTAIN";
  confidence?: number;
  mediaType?: "video" | "image" | "audio" | "text";
  fileName?: string;
  analysisDetails?: {
    facial?: number;
    audio?: number;
    temporal?: number;
    texture?: number;
  };
  hash?: string;
  timestamp?: string;
  flags?: string[];
  task_id?: string;
  heatmap_url?: string;
}

interface ResultsPanelProps {
  result?: AnalysisResult;
  onReset: () => void;
}

const verdictConfig = {
  FAKE: {
    icon: <XCircle className="w-8 h-8" />,
    label: "Deepfake Detected",
    badgeClass: "badge-fake",
    cardClass: "card-fake glow-fake",
    barClass: "bg-red-500",
    color: "text-red-400",
    bgColor: "bg-red-500/10",
  },
  REAL: {
    icon: <CheckCircle2 className="w-8 h-8" />,
    label: "Authentic Media",
    badgeClass: "badge-real",
    cardClass: "card-real glow-real",
    barClass: "bg-green-500",
    color: "text-green-400",
    bgColor: "bg-green-500/10",
  },
  UNCERTAIN: {
    icon: <AlertCircle className="w-8 h-8" />,
    label: "Inconclusive",
    badgeClass: "badge-analyzing",
    cardClass: "card-surface",
    barClass: "bg-amber-500",
    color: "text-amber-400",
    bgColor: "bg-amber-500/10",
  },
};

const MetricBar = ({
  label,
  value,
  barClass,
}: {
  label: string;
  value: number;
  barClass: string;
}) => (
  <div>
    <div className="flex justify-between text-sm mb-1 gap-3">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium shrink-0">{value.toFixed(2)}%</span>
    </div>

    <div className="h-2 bg-secondary rounded-full overflow-hidden">
      <div className={`h-full ${barClass}`} style={{ width: `${value}%` }} />
    </div>
  </div>
);

const ResultsPanel = ({ result, onReset }: ResultsPanelProps) => {
  if (!result) return null;

  const verdict = result?.verdict || "UNCERTAIN";
  const cfg = verdictConfig[verdict] || verdictConfig.UNCERTAIN;

  const confidence = result?.confidence ?? 0;
  const flags = result?.flags ?? [];

  const analysis = {
    facial: result?.analysisDetails?.facial ?? 0,
    audio: result?.analysisDetails?.audio ?? 0,
    temporal: result?.analysisDetails?.temporal ?? 0,
    texture: result?.analysisDetails?.texture ?? 0,
  };

  const downloadReport = async () => {
    try {
      const response = await axios.post(
        "http://localhost:8000/api/report/download",
        {
          task_id: result.task_id || "unknown",
          filename: result.fileName,
          prediction: verdict,
          confidence: confidence,
          blockchain_hash: result.hash,
          timestamp: result.timestamp,
          mediaType: result.mediaType,
          analysisDetails: result.analysisDetails,
        },
        { responseType: "blob" },
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");

      link.href = url;
      link.setAttribute(
        "download",
        `deepfake_report_${(result.task_id || "unknown").slice(0, 8)}.pdf`,
      );

      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      alert("Report downloaded successfully");
    } catch (error) {
      console.error(error);
      alert("Report download failed");
    }
  };

  const shareResults = async () => {
    try {
      const response = await axios.post("http://localhost:8000/api/share", {
        task_id: result.task_id || "unknown",
        filename: result.fileName,
        prediction: verdict,
        confidence: confidence,
        blockchain_hash: result.hash,
      });

      await navigator.clipboard.writeText(response.data.share_text);
      alert("Share text copied to clipboard");
    } catch (error) {
      console.error(error);
      alert("Share failed");
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      <div className={`rounded-2xl p-6 ${cfg.cardClass}`}>
        <div className="flex flex-col md:flex-row md:justify-between md:items-start gap-5 mb-5">
          <div className="flex items-start gap-4 min-w-0 flex-1">
            <div
              className={`w-16 h-16 rounded-xl flex items-center justify-center shrink-0 ${cfg.bgColor} ${cfg.color}`}
            >
              {cfg.icon}
            </div>

            <div className="min-w-0 flex-1">
              <div
                className={`inline-flex px-3 py-1 rounded-full text-xs font-semibold ${cfg.badgeClass}`}
              >
                {verdict}
              </div>

              <h3 className="text-2xl font-bold mt-1">{cfg.label}</h3>

              <p
                className="text-sm text-muted-foreground truncate max-w-full md:max-w-[440px]"
                title={result.fileName || "Uploaded Media"}
              >
                {result.fileName || "Uploaded Media"}
              </p>
            </div>
          </div>

          <div className="text-left md:text-right shrink-0">
            <div className={`text-3xl md:text-4xl font-bold ${cfg.color}`}>
              {confidence.toFixed(2)}%
            </div>
            <div className="text-xs text-muted-foreground">Confidence</div>
          </div>
        </div>

        <div className="h-3 bg-secondary rounded-full overflow-hidden">
          <div
            className={`h-full ${cfg.barClass}`}
            style={{ width: `${confidence}%` }}
          />
        </div>

        {flags.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-4">
            {flags.map((flag) => (
              <span
                key={flag}
                className="text-xs px-3 py-1 rounded-full bg-secondary"
              >
                {flag}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="card-surface rounded-2xl p-6">
        <h4 className="font-semibold mb-4 flex items-center gap-2">
          <Eye className="w-4 h-4 text-primary" />
          Multi-Modal Analysis
        </h4>

        <div className="space-y-3">
          <MetricBar
            label="Facial Detection"
            value={analysis.facial}
            barClass={cfg.barClass}
          />

          <MetricBar
            label="Audio Analysis"
            value={analysis.audio}
            barClass={cfg.barClass}
          />

          <MetricBar
            label="Temporal Coherence"
            value={analysis.temporal}
            barClass={cfg.barClass}
          />

          <MetricBar
            label="Texture Analysis"
            value={analysis.texture}
            barClass={cfg.barClass}
          />
        </div>
      </div>

      {(result.mediaType === "image" || result.mediaType === "video") && (
        <div className="card-surface rounded-2xl p-6">
          <h4 className="font-semibold mb-3 flex items-center gap-2">
            <Eye className="w-4 h-4 text-primary" />
            Grad-CAM Heatmap
          </h4>

          {result.heatmap_url ? (
            <img
              src={`http://localhost:8000${result.heatmap_url}`}
              alt="Grad-CAM Heatmap"
              className="w-full rounded-xl border border-border"
            />
          ) : (
            <div className="bg-secondary h-40 rounded-xl flex items-center justify-center text-sm text-muted-foreground">
              Connect backend heatmap API
            </div>
          )}
        </div>
      )}

      {result.mediaType === "audio" && (
        <div className="card-surface rounded-2xl p-6">
          <h4 className="font-semibold mb-3 flex items-center gap-2">
            <Mic className="w-4 h-4 text-primary" />
            Audio Spectrogram
          </h4>

          <div className="bg-secondary h-32 rounded-xl flex items-center justify-center">
            Audio visualization
          </div>
        </div>
      )}

      <div className="card-surface rounded-2xl p-6">
        <h4 className="font-semibold mb-3 flex items-center gap-2">
          <Hash className="w-4 h-4 text-primary" />
          Blockchain Hash
        </h4>

        <div className="bg-secondary p-3 rounded text-xs font-mono break-all">
          {result.hash || "Not generated"}
        </div>

        <div className="flex items-center gap-2 mt-2 text-xs text-muted-foreground">
          <Shield className="w-4 h-4 text-primary" />
          {result.timestamp || "Timestamp unavailable"}
        </div>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <Button variant="outline" className="flex-1" onClick={onReset}>
          <RotateCcw className="w-4 h-4 mr-2" />
          Analyze Again
        </Button>

        <Button variant="outline" className="flex-1" onClick={downloadReport}>
          <Download className="w-4 h-4 mr-2" />
          Download
        </Button>

        <Button className="flex-1" onClick={shareResults}>
          <Share2 className="w-4 h-4 mr-2" />
          Share
        </Button>
      </div>
    </div>
  );
};

export default ResultsPanel;
export type { AnalysisResult };
