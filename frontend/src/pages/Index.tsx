import { useState, useCallback } from "react";
import { Shield, CheckCircle2, Zap, Layers } from "lucide-react";
import Navbar from "@/components/Navbar";
import UploadZone, { BackendDetectionResult } from "@/components/UploadZone";
import ResultsPanel, { AnalysisResult } from "@/components/ResultsPanel";
import FeaturesGrid from "@/components/FeaturesGrid";
import TechnologySection from "@/components/TechnologySection";
import BlockchainSection from "@/components/BlockchainSection";
import ReportsSection from "@/components/ReportsSection";
import Footer from "@/components/Footer";
import heroBg from "@/assets/hero-bg.jpg";
import { toast } from "sonner";

const Index = () => {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const handleAnalysisStart = useCallback(() => {
    setIsAnalyzing(true);
    setResult(null);
  }, []);

  const handleAnalysisComplete = useCallback(
    (apiResult: BackendDetectionResult) => {
      setIsAnalyzing(false);

      const analysisResult: AnalysisResult = {
        verdict: apiResult.verdict || "UNCERTAIN",
        confidence: apiResult.confidence || 0,
        mediaType: apiResult.mediaType || "image",
        fileName: apiResult.fileName || "uploaded-file",
        analysisDetails: apiResult.analysisDetails || {
          facial: 0,
          audio: 0,
          temporal: 0,
          texture: 0,
        },
        hash: apiResult.hash || "N/A",
        timestamp:
          apiResult.timestamp ||
          new Date().toISOString().replace("T", " ").substring(0, 19) + " UTC",
        flags: apiResult.flags || [],
        task_id: apiResult.task_id,
        heatmap_url: apiResult.heatmap_url,
      };

      setResult(analysisResult);
      toast.success("Analysis complete!");
    },
    [],
  );

  const handleAnalysisError = useCallback((error: string) => {
    setIsAnalyzing(false);
    toast.error(`Analysis failed: ${error}`);
  }, []);

  const handleReset = () => {
    setResult(null);
  };

  const statsBar = [
    {
      icon: <CheckCircle2 className="w-4 h-4" />,
      label: "100% Private",
      sub: "Local processing",
    },
    {
      icon: <Zap className="w-4 h-4" />,
      label: "Instant Results",
      sub: "< 5 seconds",
    },
    {
      icon: <Layers className="w-4 h-4" />,
      label: "Multi-modal",
      sub: "Video, Audio, Image",
    },
  ];

  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      <section className="relative min-h-screen flex flex-col items-center justify-center pt-16 overflow-hidden">
        <div
          className="absolute inset-0 opacity-15"
          style={{
            backgroundImage: `url(${heroBg})`,
            backgroundSize: "cover",
            backgroundPosition: "center",
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-b from-background/20 via-background/60 to-background" />
        <div className="absolute inset-0 hex-pattern opacity-30" />
        <div className="absolute top-1/3 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] rounded-full bg-primary/8 blur-3xl" />

        <div className="relative z-10 max-w-7xl mx-auto px-4 w-full py-20">
          <div className="text-center mb-10">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 border border-primary/20 text-primary text-sm font-medium mb-6">
              <Shield className="w-4 h-4" />
              AI-Powered Deepfake Detection
            </div>

            <h1 className="font-display text-5xl sm:text-6xl md:text-7xl font-black text-foreground leading-tight mb-5">
              Detect <span className="text-gradient">Deepfakes</span>
              <br />
              Instantly & Accurately
            </h1>

            <p className="text-muted-foreground text-xl max-w-2xl mx-auto leading-relaxed">
              Multi-modal AI analysis of videos, images, and audio.
              Blockchain-secured authentication. Forensic-grade reports.
              <span className="text-foreground font-medium">
                <br />
                Free. Private. No signup required.
              </span>
            </p>
          </div>

          <div className="flex flex-col lg:flex-row items-start justify-center gap-8">
            <div className="w-full lg:w-auto flex-1 max-w-2xl mx-auto">
              {result ? (
                <ResultsPanel result={result} onReset={handleReset} />
              ) : (
                <UploadZone
                  onAnalysisStart={handleAnalysisStart}
                  onAnalysisComplete={handleAnalysisComplete}
                  onAnalysisError={handleAnalysisError}
                />
              )}
            </div>

            {!result && (
              <div className="w-full lg:w-72 flex flex-row lg:flex-col gap-3">
                {statsBar.map((s, i) => (
                  <div
                    key={i}
                    className="flex-1 card-surface rounded-2xl p-4 flex items-center gap-3"
                  >
                    <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center text-primary flex-shrink-0">
                      {s.icon}
                    </div>
                    <div>
                      <div className="text-foreground font-semibold text-sm">
                        {s.label}
                      </div>
                      <div className="text-muted-foreground text-xs uppercase tracking-wider">
                        {s.sub}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {isAnalyzing && (
            <div className="fixed inset-0 bg-background/80 backdrop-blur-sm flex items-center justify-center z-50">
              <div className="card-surface rounded-3xl p-10 flex flex-col items-center gap-6 max-w-sm text-center border border-primary/20 glow-primary">
                <div className="relative w-20 h-20">
                  <div className="absolute inset-0 rounded-full border-4 border-primary/20" />
                  <div className="absolute inset-0 rounded-full border-4 border-t-primary animate-spin" />
                  <div className="absolute inset-3 rounded-full bg-primary/10 flex items-center justify-center">
                    <Shield className="w-7 h-7 text-primary" />
                  </div>
                </div>

                <div>
                  <h3 className="font-display font-bold text-foreground text-xl mb-2">
                    Analyzing Media
                  </h3>
                  <p className="text-muted-foreground text-sm">
                    Running multi-modal AI detection across visual, audio, and
                    temporal dimensions...
                  </p>
                </div>

                <div className="w-full bg-secondary rounded-full h-2 overflow-hidden">
                  <div
                    className="h-full bg-primary rounded-full shimmer"
                    style={{ width: "100%" }}
                  />
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      <FeaturesGrid />
      <TechnologySection />
      <BlockchainSection />
      <ReportsSection />
      <Footer />
    </div>
  );
};

export default Index;
