import { FileText, AlertTriangle, Download, TrendingUp, Clock, Shield } from "lucide-react";
import { Button } from "@/components/ui/button";

const mockReports = [
  {
    id: "RPT-2024-001",
    fileName: "suspect_video.mp4",
    verdict: "DEEPFAKE",
    confidence: 97.3,
    date: "Feb 20, 2026",
    type: "Video",
    flags: ["Facial blend artifacts", "Temporal inconsistency", "Lip-sync mismatch"],
  },
  {
    id: "RPT-2024-002",
    fileName: "press_conference.jpg",
    verdict: "AUTHENTIC",
    confidence: 94.1,
    date: "Feb 19, 2026",
    type: "Image",
    flags: [],
  },
  {
    id: "RPT-2024-003",
    fileName: "audio_clip.wav",
    verdict: "DEEPFAKE",
    confidence: 88.7,
    date: "Feb 19, 2026",
    type: "Audio",
    flags: ["Synthetic voice patterns", "MFCC anomalies"],
  },
];

const stats = [
  { label: "Total Analyses", value: "1.2M+", icon: <TrendingUp className="w-5 h-5" /> },
  { label: "Deepfakes Found", value: "284K", icon: <AlertTriangle className="w-5 h-5" /> },
  { label: "Avg. Response", value: "2.3s", icon: <Clock className="w-5 h-5" /> },
  { label: "Accuracy Rate", value: "99.2%", icon: <Shield className="w-5 h-5" /> },
];

const ReportsSection = () => (
  <section id="reports" className="py-24 px-4 relative">
    <div className="absolute inset-0 hex-pattern opacity-10" />
    <div className="max-w-7xl mx-auto relative">
      <div className="text-center mb-16">
        <span className="text-xs font-semibold tracking-widest text-primary uppercase">Analytics & Reports</span>
        <h2 className="font-display text-4xl md:text-5xl font-bold text-foreground mt-3 mb-4">
          Forensic <span className="text-gradient">Analysis Reports</span>
        </h2>
        <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
          Generate comprehensive forensic reports for law enforcement, cybercrime investigations, and media authentication.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-12">
        {stats.map((s, i) => (
          <div key={i} className="card-surface rounded-2xl p-5 text-center">
            <div className="w-10 h-10 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center text-primary mx-auto mb-3">
              {s.icon}
            </div>
            <div className="font-display text-3xl font-black text-foreground">{s.value}</div>
            <div className="text-xs text-muted-foreground mt-1">{s.label}</div>
          </div>
        ))}
      </div>

      {/* Report Table */}
      <div className="card-surface rounded-2xl overflow-hidden">
        <div className="p-6 border-b border-border flex items-center justify-between">
          <h4 className="font-display font-semibold text-foreground flex items-center gap-2">
            <FileText className="w-5 h-5 text-primary" />
            Recent Detection Reports
          </h4>
          <Button variant="outline" size="sm" className="border-border text-muted-foreground hover:text-foreground gap-2">
            <Download className="w-4 h-4" />
            Export All
          </Button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-border">
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">Report ID</th>
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">File</th>
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">Type</th>
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">Verdict</th>
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">Confidence</th>
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">Date</th>
                <th className="text-left text-xs font-semibold text-muted-foreground px-6 py-3 uppercase tracking-wider">Action</th>
              </tr>
            </thead>
            <tbody>
              {mockReports.map((r, i) => (
                <tr key={i} className="border-b border-border/50 hover:bg-secondary/30 transition-colors">
                  <td className="px-6 py-4 font-mono text-xs text-muted-foreground">{r.id}</td>
                  <td className="px-6 py-4 text-sm text-foreground font-medium">{r.fileName}</td>
                  <td className="px-6 py-4">
                    <span className="text-xs px-2.5 py-1 rounded-full bg-secondary text-muted-foreground">{r.type}</span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${
                      r.verdict === "AUTHENTIC" ? "badge-real" : "badge-fake"
                    }`}>
                      {r.verdict}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      <div className="flex-1 h-1.5 bg-secondary rounded-full w-20">
                        <div
                          className={`h-full rounded-full ${r.verdict === "DEEPFAKE" ? "progress-fake" : "progress-real"}`}
                          style={{ width: `${r.confidence}%` }}
                        />
                      </div>
                      <span className="text-sm font-semibold text-foreground">{r.confidence}%</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-muted-foreground">{r.date}</td>
                  <td className="px-6 py-4">
                    <Button variant="ghost" size="sm" className="text-primary hover:bg-primary/10 gap-1.5 text-xs h-7">
                      <Download className="w-3 h-3" />
                      PDF
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </section>
);

export default ReportsSection;
