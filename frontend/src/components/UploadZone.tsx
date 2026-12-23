import { useState, useRef, useCallback } from "react";
import {
  Upload,
  Video,
  Image,
  Mic,
  FileText,
  X,
  CheckCircle2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { detectMedia, detectText } from "@/services/api";

type FileType = "video" | "image" | "audio" | "text";

interface UploadedFile {
  file: File;
  type: FileType;
  preview?: string;
}

export interface BackendDetectionResult {
  task_id?: string;
  verdict: "FAKE" | "REAL" | "UNCERTAIN";
  confidence: number;
  mediaType: "video" | "image" | "audio" | "text";
  fileName: string;
  analysisDetails?: {
    facial: number;
    audio: number;
    temporal: number;
    texture: number;
  };
  hash?: string;
  timestamp?: string;
  flags?: string[];
  _id?: string;
  heatmap_url?: string;
}

interface UploadZoneProps {
  onAnalysisStart: () => void;
  onAnalysisComplete: (result: BackendDetectionResult) => void;
  onAnalysisError: (error: string) => void;
}

const getFileType = (file: File): FileType => {
  if (file.type.startsWith("video/")) return "video";
  if (file.type.startsWith("image/")) return "image";
  if (file.type.startsWith("audio/")) return "audio";
  return "text";
};

const typeConfig: Record<
  FileType,
  { icon: React.ReactNode; label: string; accept: string; color: string }
> = {
  video: {
    icon: <Video className="w-4 h-4" />,
    label: "Video",
    accept: "video/*",
    color: "text-blue-400",
  },
  image: {
    icon: <Image className="w-4 h-4" />,
    label: "Image",
    accept: "image/*",
    color: "text-purple-400",
  },
  audio: {
    icon: <Mic className="w-4 h-4" />,
    label: "Audio",
    accept: "audio/*",
    color: "text-yellow-400",
  },
  text: {
    icon: <FileText className="w-4 h-4" />,
    label: "Text",
    accept: ".txt,.pdf,.doc,.docx",
    color: "text-primary",
  },
};

const UploadZone = ({
  onAnalysisStart,
  onAnalysisComplete,
  onAnalysisError,
}: UploadZoneProps) => {
  const [activeTab, setActiveTab] = useState<"media" | "text">("media");
  const [dragOver, setDragOver] = useState(false);
  const [uploadedFile, setUploadedFile] = useState<UploadedFile | null>(null);
  const [textInput, setTextInput] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback((file: File) => {
    const type = getFileType(file);
    const preview = type === "image" ? URL.createObjectURL(file) : undefined;
    setUploadedFile({ file, type, preview });
  }, []);

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile],
  );

  const onFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  const handleAnalyze = async () => {
    setIsUploading(true);
    onAnalysisStart();

    try {
      if (uploadedFile) {
        const result = (await detectMedia(
          uploadedFile.file,
          uploadedFile.type,
        )) as unknown as BackendDetectionResult;

        onAnalysisComplete(result);
      } else if (textInput.trim()) {
        const result = (await detectText(
          textInput,
        )) as unknown as BackendDetectionResult;

        onAnalysisComplete(result);
      }
    } catch (error) {
      onAnalysisError(
        error instanceof Error ? error.message : "Analysis failed",
      );
    } finally {
      setIsUploading(false);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const clearFile = () => {
    if (uploadedFile?.preview) {
      URL.revokeObjectURL(uploadedFile.preview);
    }
    setUploadedFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="flex gap-1 mb-4 bg-secondary rounded-lg p-1 w-fit">
        {["media", "text"].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab as "media" | "text")}
            className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-all ${
              activeTab === tab
                ? "bg-card text-foreground shadow-sm"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            {tab === "media" ? (
              <Upload className="w-4 h-4" />
            ) : (
              <FileText className="w-4 h-4" />
            )}
            {tab === "media" ? "Media" : "Text"}
          </button>
        ))}
      </div>

      {activeTab === "media" ? (
        <div>
          {!uploadedFile ? (
            <div
              className={`upload-zone rounded-2xl p-12 text-center cursor-pointer ${
                dragOver ? "drag-over" : ""
              }`}
              onDragOver={(e) => {
                e.preventDefault();
                setDragOver(true);
              }}
              onDragLeave={() => setDragOver(false)}
              onDrop={onDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <input
                ref={fileInputRef}
                type="file"
                className="hidden"
                accept="video/*,image/*,audio/*"
                onChange={onFileChange}
              />
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-primary/10 flex items-center justify-center border border-primary/20">
                <Upload className="w-7 h-7 text-primary" />
              </div>

              <p className="text-foreground font-semibold mb-1">
                Drag & drop files here or click to upload
              </p>

              <p className="text-muted-foreground text-sm mb-4">
                Supports video, image, and audio files
              </p>

              <div className="flex items-center justify-center gap-4 mb-4">
                {(["video", "image", "audio"] as FileType[]).map((type) => (
                  <span
                    key={type}
                    className={`flex items-center gap-1.5 text-xs ${typeConfig[type].color}`}
                  >
                    {typeConfig[type].icon}
                    {typeConfig[type].label}
                  </span>
                ))}
              </div>

              <p className="text-muted-foreground text-xs">
                Max: 100MB video · 50MB image/audio
              </p>
            </div>
          ) : (
            <div className="card-surface rounded-2xl p-6">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0 border border-primary/20">
                  <span className={typeConfig[uploadedFile.type].color}>
                    {typeConfig[uploadedFile.type].icon}
                  </span>
                </div>

                <div className="flex-1 min-w-0">
                  <p className="font-medium text-foreground truncate">
                    {uploadedFile.file.name}
                  </p>
                  <p className="text-muted-foreground text-sm">
                    {typeConfig[uploadedFile.type].label} ·{" "}
                    {formatFileSize(uploadedFile.file.size)}
                  </p>
                </div>

                <button
                  onClick={clearFile}
                  className="text-muted-foreground hover:text-foreground transition-colors"
                  disabled={isUploading}
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {uploadedFile.preview && (
                <div className="mt-4 rounded-xl overflow-hidden">
                  <img
                    src={uploadedFile.preview}
                    alt="Preview"
                    className="w-full h-40 object-cover"
                  />
                </div>
              )}

              <div className="mt-4 flex items-center gap-2 text-sm text-primary">
                <CheckCircle2 className="w-4 h-4" />
                <span>File ready for analysis</span>
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="upload-zone rounded-2xl p-6">
          <textarea
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Paste text content here to analyze for AI-generated content..."
            className="w-full h-40 bg-transparent text-foreground placeholder:text-muted-foreground text-sm resize-none outline-none"
            disabled={isUploading}
          />

          <div className="flex justify-between items-center mt-2">
            <span className="text-xs text-muted-foreground">
              {textInput.length} characters
            </span>
            <span className="text-xs text-muted-foreground">
              Min. 100 characters recommended
            </span>
          </div>
        </div>
      )}

      <Button
        onClick={handleAnalyze}
        disabled={(!uploadedFile && !textInput.trim()) || isUploading}
        className="w-full mt-4 bg-primary text-primary-foreground hover:bg-primary/90 glow-primary h-12 text-base font-semibold"
      >
        {isUploading ? (
          <span className="flex items-center gap-2">
            <span className="w-4 h-4 border-2 border-primary-foreground/30 border-t-primary-foreground rounded-full animate-spin" />
            Analyzing...
          </span>
        ) : (
          "Analyze Now"
        )}
      </Button>
    </div>
  );
};

export default UploadZone;
