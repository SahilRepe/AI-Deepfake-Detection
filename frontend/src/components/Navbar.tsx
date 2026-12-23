import { Shield, Menu, X, History as HistoryIcon, Home } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { useNavigate, useLocation } from "react-router-dom";

const Navbar = () => {
  const [menuOpen, setMenuOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const isHomePage = location.pathname === "/";

  const links = ["Features", "Technology", "Blockchain", "Reports", "About"];

  const handleLinkClick = (link: string) => {
    if (isHomePage) {
      const element = document.getElementById(link.toLowerCase());
      if (element) {
        element.scrollIntoView({ behavior: "smooth" });
      }
    } else {
      navigate(`/#${link.toLowerCase()}`);
    }
    setMenuOpen(false);
  };

  const handleHomeClick = () => {
    navigate("/");
    setMenuOpen(false);
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 border-b border-border/50 backdrop-blur-md bg-background/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div
            className="flex items-center gap-3 cursor-pointer"
            onClick={handleHomeClick}
          >
            <div className="w-9 h-9 rounded-lg bg-primary flex items-center justify-center animate-pulse-glow">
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

          {/* Desktop Links */}
          <div className="hidden md:flex items-center gap-8">
            {links.map((link) => (
              <button
                key={link}
                onClick={() => handleLinkClick(link)}
                className="nav-link text-sm font-medium hover:text-primary transition-colors"
              >
                {link}
              </button>
            ))}

            {/* History Link */}
            <button
              onClick={() => navigate("/history")}
              className={`flex items-center gap-1 text-sm font-medium transition-colors ${
                location.pathname === "/history"
                  ? "text-primary"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <HistoryIcon className="w-4 h-4" />
              History
            </button>
          </div>

          {/* CTA */}
          <div className="hidden md:flex items-center gap-3"></div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden text-muted-foreground"
            onClick={() => setMenuOpen(!menuOpen)}
          >
            {menuOpen ? (
              <X className="w-6 h-6" />
            ) : (
              <Menu className="w-6 h-6" />
            )}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {menuOpen && (
        <div className="md:hidden border-t border-border bg-card px-4 py-4 space-y-3">
          {links.map((link) => (
            <button
              key={link}
              onClick={() => handleLinkClick(link)}
              className="block w-full text-left nav-link text-sm font-medium py-2 hover:text-primary transition-colors"
            >
              {link}
            </button>
          ))}

          <button
            onClick={() => {
              navigate("/history");
              setMenuOpen(false);
            }}
            className={`w-full text-left flex items-center gap-2 py-2 text-sm font-medium ${
              location.pathname === "/history"
                ? "text-primary"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <HistoryIcon className="w-4 h-4" />
            History
          </button>

          <div className="flex gap-3 pt-2"></div>
        </div>
      )}
    </nav>
  );
};

export default Navbar;
