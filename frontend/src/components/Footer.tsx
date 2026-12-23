import { Shield, Github, Twitter, Globe } from "lucide-react";

const Footer = () => {
  return (
    <footer className="border-t border-border py-12 px-4">
      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          <div className="md:col-span-2">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-9 h-9 rounded-lg bg-primary flex items-center justify-center">
                <Shield className="w-5 h-5 text-primary-foreground" />
              </div>
              <div>
                <span className="font-display font-bold text-lg text-foreground">
                  AI DeepFake
                </span>
                <span className="font-display font-bold text-lg text-primary ml-1">
                  Detection
                </span>
              </div>
            </div>

            <p className="text-muted-foreground text-sm leading-relaxed max-w-xs">
              AI-powered deepfake detection system protecting digital
              authenticity through multi-modal analysis and blockchain
              verification.
            </p>

            <div className="flex items-center gap-3 mt-5">
              {[Github, Twitter, Globe].map((Icon, i) => (
                <a
                  key={i}
                  href="#"
                  className="w-9 h-9 rounded-lg bg-secondary hover:bg-primary/10 border border-border hover:border-primary/30 flex items-center justify-center text-muted-foreground hover:text-primary transition-all"
                >
                  <Icon className="w-4 h-4" />
                </a>
              ))}
            </div>
          </div>

          <div>
            <h5 className="font-display font-semibold text-foreground mb-4 text-sm">
              Product
            </h5>
            <ul className="space-y-2.5">
              {[
                "Features",
                "Technology",
                "Blockchain Auth",
                "API Access",
                "Pricing",
              ].map((l) => (
                <li key={l}>
                  <a
                    href="#"
                    className="text-muted-foreground hover:text-foreground text-sm transition-colors"
                  >
                    {l}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h5 className="font-display font-semibold text-foreground mb-4 text-sm">
              Legal & Support
            </h5>
            <ul className="space-y-2.5">
              {[
                "Privacy Policy",
                "Terms of Service",
                "Documentation",
                "Contact Us",
                "Cybercrime Report",
              ].map((l) => (
                <li key={l}>
                  <a
                    href="#"
                    className="text-muted-foreground hover:text-foreground text-sm transition-colors"
                  >
                    {l}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="pt-8 border-t border-border flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-muted-foreground text-sm">
            © 2026 AI DeepFake Detection. All rights reserved.
          </p>

          <div className="flex items-center gap-2 text-xs text-muted-foreground">
            <span className="w-2 h-2 rounded-full bg-primary animate-pulse" />
            System operational · 99.9% uptime
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
