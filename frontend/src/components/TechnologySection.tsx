import { Video, Image, Mic, FileText, ChevronRight } from "lucide-react";

const techCards = [
  {
    icon: <Video className="w-6 h-6" />,
    title: "Visual Detection",
    subtitle: "Video & Image Analysis",
    desc: "EfficientNet & ResNet CNN architectures analyze pixel-level spatial and temporal facial features across video frames. MTCNN/RetinaFace detects and crops facial regions with precision.",
    tools: ["EfficientNet", "ResNet", "OpenCV", "MTCNN", "Grad-CAM"],
    color: "text-blue-400",
    bg: "bg-blue-500/10",
    border: "border-blue-500/20",
  },
  {
    icon: <Mic className="w-6 h-6" />,
    title: "Audio Analysis",
    subtitle: "Voice Pattern Detection",
    desc: "CNN/LSTM models analyze frequency patterns, MFCC features, and spectrogram inconsistencies to expose AI voice clones from ElevenLabs, Murf, and other synthetic speech generators.",
    tools: ["Librosa", "LSTM", "MFCC", "Spectrogram", "NumPy"],
    color: "text-yellow-400",
    bg: "bg-yellow-500/10",
    border: "border-yellow-500/20",
  },
  {
    icon: <Image className="w-6 h-6" />,
    title: "Image Forensics",
    subtitle: "GAN Artifact Detection",
    desc: "Vision Transformer (ViT) examines facial landmarks, texture inconsistencies, and GAN-generated artifacts invisible to human eyes. Detects Midjourney, DALL-E, and Sora content.",
    tools: ["Vision Transformer", "Pillow", "RetinaFace", "CNN", "XAI"],
    color: "text-purple-400",
    bg: "bg-purple-500/10",
    border: "border-purple-500/20",
  },
  {
    icon: <FileText className="w-6 h-6" />,
    title: "Text Verification",
    subtitle: "AI Content Detection",
    desc: "Identifies AI-written content from ChatGPT, Claude, Gemini and other LLMs through perplexity analysis, burstiness patterns, and stylometric fingerprinting.",
    tools: ["NLP Models", "Perplexity", "Stylometry", "BERT", "GPT-Det"],
    color: "text-primary",
    bg: "bg-primary/10",
    border: "border-primary/20",
  },
];

const TechnologySection = () => (
  <section id="technology" className="py-24 px-4 relative">
    <div className="absolute inset-0 hex-pattern opacity-20" />
    <div className="max-w-7xl mx-auto relative">
      <div className="text-center mb-16">
        <span className="text-xs font-semibold tracking-widest text-primary uppercase">Under the Hood</span>
        <h2 className="font-display text-4xl md:text-5xl font-bold text-foreground mt-3 mb-4">
          Advanced <span className="text-gradient">AI Technology</span>
        </h2>
        <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
          Our multi-layered detection engine analyzes subtle artifacts invisible to the human eye using state-of-the-art deep learning models.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {techCards.map((card, i) => (
          <div
            key={i}
            className={`rounded-2xl p-6 border ${card.border} bg-card hover:-translate-y-1 transition-all duration-300 group cursor-pointer`}
          >
            <div className="flex items-start gap-4 mb-4">
              <div className={`w-12 h-12 rounded-xl ${card.bg} border ${card.border} flex items-center justify-center ${card.color} flex-shrink-0`}>
                {card.icon}
              </div>
              <div>
                <h3 className="font-display font-bold text-foreground text-xl">{card.title}</h3>
                <p className={`text-sm ${card.color} font-medium`}>{card.subtitle}</p>
              </div>
            </div>

            <p className="text-muted-foreground text-sm leading-relaxed mb-5">{card.desc}</p>

            <div className="flex flex-wrap gap-2">
              {card.tools.map((tool) => (
                <span
                  key={tool}
                  className={`text-xs px-2.5 py-1 rounded-full ${card.bg} ${card.color} border ${card.border}`}
                >
                  {tool}
                </span>
              ))}
            </div>

            <div className={`mt-4 flex items-center gap-1 text-sm ${card.color} font-medium opacity-0 group-hover:opacity-100 transition-opacity`}>
              Learn more <ChevronRight className="w-4 h-4" />
            </div>
          </div>
        ))}
      </div>
    </div>
  </section>
);

export default TechnologySection;
