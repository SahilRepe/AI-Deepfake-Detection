import { Shield, Zap, Target, Globe, Lock, FileSearch } from "lucide-react";

const features = [
  {
    icon: <Shield className="w-6 h-6" />,
    title: "100% Private",
    desc: "Your files are processed securely and immediately deleted after analysis. We never store, share, or access your content.",
    tag: "LOCAL PROCESSING",
  },
  {
    icon: <Zap className="w-6 h-6" />,
    title: "Instant Results",
    desc: "Get comprehensive analysis results in under 5 seconds with our optimized multi-modal AI engine.",
    tag: "< 5 SECONDS",
  },
  {
    icon: <Target className="w-6 h-6" />,
    title: "High Accuracy",
    desc: "Multi-modal forensic analysis catches subtle artifacts invisible to human eyes using EfficientNet & Vision Transformers.",
    tag: "99.2% ACCURACY",
  },
  {
    icon: <Globe className="w-6 h-6" />,
    title: "Multi-Modal",
    desc: "Simultaneous analysis of video frames, audio signals, image textures, and text patterns in one unified system.",
    tag: "VIDEO, AUDIO, IMAGE",
  },
  {
    icon: <Lock className="w-6 h-6" />,
    title: "Blockchain Auth",
    desc: "SHA-256 cryptographic fingerprinting with blockchain storage ensures tamper-proof media authentication.",
    tag: "IMMUTABLE RECORDS",
  },
  {
    icon: <FileSearch className="w-6 h-6" />,
    title: "Forensic Reports",
    desc: "Generate detailed downloadable forensic analysis reports for law enforcement and cybercrime investigations.",
    tag: "DOWNLOADABLE",
  },
];

const FeaturesGrid = () => (
  <section id="features" className="py-24 px-4">
    <div className="max-w-7xl mx-auto">
      <div className="text-center mb-16">
        <span className="text-xs font-semibold tracking-widest text-primary uppercase">
          Why Choose Us
        </span>
        <h2 className="font-display text-4xl md:text-5xl font-bold text-foreground mt-3 mb-4">
          Why Choose <span className="text-gradient">DeepFake Detection?</span>
        </h2>
        <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
          Built for truth-seekers, investigators, and security professionals who
          need fast, reliable, and private deepfake detection.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {features.map((f, i) => (
          <div
            key={i}
            className="card-surface rounded-2xl p-6 group hover:border-primary/30 transition-all duration-300 hover:-translate-y-1"
          >
            <div className="w-12 h-12 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center text-primary mb-4 group-hover:glow-primary transition-all">
              {f.icon}
            </div>
            <div className="mb-3">
              <span className="text-xs font-semibold text-primary tracking-widest">
                {f.tag}
              </span>
            </div>
            <h3 className="font-display font-bold text-foreground text-xl mb-2">
              {f.title}
            </h3>
            <p className="text-muted-foreground text-sm leading-relaxed">
              {f.desc}
            </p>
          </div>
        ))}
      </div>
    </div>
  </section>
);

export default FeaturesGrid;
