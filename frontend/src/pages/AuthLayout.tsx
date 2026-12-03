import { Link } from "react-router-dom";
import type { ReactNode } from "react";

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="auth-page">
      <div className="auth-terrain" aria-hidden="true">
        <svg viewBox="0 0 1200 220" preserveAspectRatio="none">
          <path
            d="M0,180 L120,110 L220,150 L340,60 L460,130 L600,40 L760,140 L900,90 L1040,160 L1200,100 L1200,220 L0,220 Z"
            fill="#16293b"
          />
          <path
            d="M0,210 L160,160 L300,190 L480,120 L640,180 L820,130 L1000,195 L1200,150 L1200,220 L0,220 Z"
            fill="#0e1e2c"
          />
        </svg>
      </div>
      <Link to="/" className="auth-brand">
        <span className="brand-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20">
            <path
              d="M12 2v20M4.5 6.5l15 11M19.5 6.5l-15 11M2 12h20"
              stroke="currentColor"
              strokeWidth="1.6"
              strokeLinecap="round"
            />
          </svg>
        </span>
        TerraFrost
      </Link>
      <div className="auth-card">{children}</div>
    </div>
  );
}
