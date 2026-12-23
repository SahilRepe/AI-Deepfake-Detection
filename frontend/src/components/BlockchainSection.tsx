import { Hash, Link, Clock, CheckCircle2, Shield } from "lucide-react";

const blockchainSteps = [
  {
    step: "01",
    title: "Generate Hash",
    desc: "SHA-256 cryptographic fingerprint created from the original media file content",
    icon: <Hash className="w-5 h-5" />,
  },
  {
    step: "02",
    title: "Store on Chain",
    desc: "Hash is permanently recorded on the blockchain via smart contract for immutable verification",
    icon: <Link className="w-5 h-5" />,
  },
  {
    step: "03",
    title: "Timestamp",
    desc: "Blockchain timestamp provides cryptographic proof of when the media was verified",
    icon: <Clock className="w-5 h-5" />,
  },
  {
    step: "04",
    title: "Tamper Detection",
    desc: "Any future modification of the media produces a different hash, instantly revealing tampering",
    icon: <CheckCircle2 className="w-5 h-5" />,
  },
];

const mockRecords = [
  { hash: "a3f1b2c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2", status: "AUTHENTIC", time: "2 min ago", type: "Video" },
  { hash: "b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5", status: "DEEPFAKE", time: "15 min ago", type: "Image" },
  { hash: "c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6", status: "AUTHENTIC", time: "1 hr ago", type: "Audio" },
];

const BlockchainSection = () => (
  <section id="blockchain" className="py-24 px-4">
    <div className="max-w-7xl mx-auto">
      <div className="text-center mb-16">
        <span className="text-xs font-semibold tracking-widest text-primary uppercase">Tamper-Proof</span>
        <h2 className="font-display text-4xl md:text-5xl font-bold text-foreground mt-3 mb-4">
          Blockchain-Based <span className="text-gradient">Authentication</span>
        </h2>
        <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
          Every authenticated media file receives a cryptographic hash stored immutably on the blockchain, ensuring permanent integrity verification.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-start">
        {/* Steps */}
        <div className="space-y-4">
          {blockchainSteps.map((s, i) => (
            <div key={i} className="flex gap-4 card-surface rounded-xl p-5 hover:border-primary/30 transition-all">
              <div className="flex-shrink-0">
                <div className="w-10 h-10 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center text-primary">
                  {s.icon}
                </div>
              </div>
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-bold text-primary tracking-widest">STEP {s.step}</span>
                </div>
                <h4 className="font-display font-bold text-foreground mb-1">{s.title}</h4>
                <p className="text-muted-foreground text-sm">{s.desc}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Live Ledger */}
        <div className="card-surface rounded-2xl p-6">
          <div className="flex items-center justify-between mb-6">
            <h4 className="font-display font-semibold text-foreground flex items-center gap-2">
              <Shield className="w-5 h-5 text-primary" />
              Verification Ledger
            </h4>
            <span className="flex items-center gap-1.5 text-xs text-primary">
              <span className="w-2 h-2 rounded-full bg-primary animate-pulse" />
              Live
            </span>
          </div>

          <div className="space-y-3">
            {mockRecords.map((r, i) => (
              <div key={i} className="bg-secondary rounded-xl p-4 border border-border">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-medium text-muted-foreground">{r.type}</span>
                    <span className="text-xs text-muted-foreground">·</span>
                    <span className="text-xs text-muted-foreground">{r.time}</span>
                  </div>
                  <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${
                    r.status === "AUTHENTIC" ? "badge-real" : "badge-fake"
                  }`}>
                    {r.status}
                  </span>
                </div>
                <code className="text-xs text-muted-foreground font-mono block truncate">{r.hash}</code>
              </div>
            ))}
          </div>

          <div className="mt-4 p-3 bg-primary/5 border border-primary/20 rounded-xl">
            <p className="text-xs text-muted-foreground text-center">
              <span className="text-primary font-semibold">47,293</span> media files verified on-chain
            </p>
          </div>
        </div>
      </div>
    </div>
  </section>
);

export default BlockchainSection;
