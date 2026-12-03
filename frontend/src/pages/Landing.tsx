import AuthWidget from "./AuthWidget";

export default function Landing() {
  return (
    <div className="landing">
      <header className="nav">
        <div className="container nav-inner">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="22" height="22">
                <path
                  d="M12 2v20M4.5 6.5l15 11M19.5 6.5l-15 11M2 12h20"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                />
              </svg>
            </span>
            TerraFrost
          </div>
          <nav className="nav-links">
            <a href="#the-science">The science</a>
            <a href="#how-it-works">How it works</a>
            <a href="#why-it-matters">Why it matters</a>
          </nav>
          <div className="nav-actions">
            <a href="#auth" className="btn btn-ghost-light">Log in</a>
            <a href="#auth" className="btn btn-primary">Get started</a>
          </div>
        </div>
      </header>

      <section className="hero">
        <div className="container hero-split">
          <div className="hero-copy">
            <p className="eyebrow">Hyperlocal frost &amp; heat-stress prediction</p>
            <h1>
              Know your farm's real frost risk — down to the acre.
            </h1>
            <p className="hero-sub">
              Regional forecasts give you one number for an entire zip code. They miss the terrain
              that actually decides whether you wake up to a frozen crop — cold air pooling in your
              valley, a north-facing slope that never warms up, the field with nothing to hold the
              day's heat. TerraFrost reads your farm's exact elevation, slope, and ground cover, and
              tells you what's really going to happen tonight.
            </p>
            <ul className="hero-checks">
              <li>Real terrain data for your exact coordinates</li>
              <li>Trained on real overnight lows, not guesswork</li>
              <li>Free to register, no credit card</li>
            </ul>
          </div>
          <div className="hero-auth">
            <AuthWidget />
          </div>
        </div>
        <div className="hero-terrain" aria-hidden="true">
          <svg viewBox="0 0 1200 220" preserveAspectRatio="none">
            <g fill="none" stroke="#4fb8dc">
              <path opacity="0.15" strokeWidth="1" d="M-20,150 C130,110 260,175 420,135 S680,95 840,140 S1080,165 1220,125" />
              <path opacity="0.18" strokeWidth="1" d="M-20,168 C130,128 260,193 420,153 S680,113 840,158 S1080,183 1220,143" />
              <path opacity="0.22" strokeWidth="1" d="M-20,186 C130,146 260,211 420,171 S680,131 840,176 S1080,201 1220,161" />
              <path opacity="0.28" strokeWidth="1" d="M-20,204 C130,164 260,229 420,189 S680,149 840,194 S1080,219 1220,179" />
            </g>
            <g fill="none" stroke="#f0b559" opacity="0.5">
              <circle cx="420" cy="153" r="2.5" fill="#f0b559" stroke="none" />
              <circle cx="840" cy="158" r="2.5" fill="#f0b559" stroke="none" />
            </g>
          </svg>
        </div>
      </section>

      <section className="stats">
        <div className="container stats-inner">
          <div>
            <strong>106,793</strong>
            <span>real nights of station data behind the model</span>
          </div>
          <div>
            <strong>13</strong>
            <span>weather stations across Roanoke terrain, valley to ridge</span>
          </div>
          <div>
            <strong>4</strong>
            <span>terrain factors analyzed for every farm: elevation, slope, aspect, land cover</span>
          </div>
        </div>
      </section>

      <section className="science" id="the-science">
        <div className="container">
          <h2>Why one forecast doesn't fit a whole valley</h2>
          <p className="section-sub">
            On a calm, clear night, cold air behaves like water — it sinks and pools in low
            ground, while nearby slopes stay several degrees warmer. That's the difference
            regional forecasts can't see.
          </p>
          <div className="science-diagram">
            <svg viewBox="0 0 900 380" width="100%" role="img" aria-label="Elevation profile chart showing temperature at hillside, valley floor, and ridge for the same night">
              <defs>
                <linearGradient id="terrainFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stopColor="#4fb8dc" stopOpacity="0.22" />
                  <stop offset="1" stopColor="#4fb8dc" stopOpacity="0" />
                </linearGradient>
              </defs>

              <g stroke="#22394e" strokeWidth="1">
                <line x1="40" y1="90" x2="860" y2="90" />
                <line x1="40" y1="160" x2="860" y2="160" />
                <line x1="40" y1="230" x2="860" y2="230" />
                <line x1="40" y1="300" x2="860" y2="300" />
              </g>

              <path
                d="M40,150 C120,108 260,86 340,108 C400,124 432,205 480,248 C528,228 558,158 620,138 C682,118 722,86 760,78 C800,72 832,88 860,98"
                fill="none" stroke="#86d3ec" strokeWidth="2.5" strokeLinecap="round"
              />
              <path
                d="M40,150 C120,108 260,86 340,108 C400,124 432,205 480,248 C528,228 558,158 620,138 C682,118 722,86 760,78 C800,72 832,88 860,98 L860,300 L40,300 Z"
                fill="url(#terrainFill)"
              />

              <g>
                <line x1="340" y1="108" x2="340" y2="55" stroke="#f0b559" strokeWidth="1" strokeDasharray="3 3" />
                <circle cx="340" cy="108" r="5" fill="#f0b559" />
                <text x="340" y="42" fill="#fff" fontSize="19" fontWeight="700" textAnchor="middle" fontFamily="Fraunces, serif">34°F</text>
                <text x="340" y="61" fill="#b6e8f7" fontSize="11.5" textAnchor="middle" fontFamily="Inter, sans-serif">hillside — safe</text>
              </g>

              <g>
                <line x1="760" y1="78" x2="760" y2="55" stroke="#f0b559" strokeWidth="1" strokeDasharray="3 3" />
                <circle cx="760" cy="78" r="5" fill="#f0b559" />
                <text x="760" y="42" fill="#fff" fontSize="19" fontWeight="700" textAnchor="middle" fontFamily="Fraunces, serif">36°F</text>
                <text x="760" y="61" fill="#b6e8f7" fontSize="11.5" textAnchor="middle" fontFamily="Inter, sans-serif">ridge — safe</text>
              </g>

              <g>
                <line x1="480" y1="248" x2="480" y2="330" stroke="#ff8a7a" strokeWidth="1" strokeDasharray="3 3" />
                <circle cx="480" cy="248" r="5" fill="#ff8a7a" />
                <text x="480" y="350" fill="#ff8a7a" fontSize="19" fontWeight="700" textAnchor="middle" fontFamily="Fraunces, serif">29°F</text>
                <text x="480" y="368" fill="#ff8a7a" fontSize="11.5" textAnchor="middle" fontFamily="Inter, sans-serif">valley floor — frost</text>
              </g>

              <text x="40" y="24" fill="rgba(255,255,255,0.4)" fontSize="11" fontFamily="Inter, sans-serif" letterSpacing="0.04em">ELEVATION PROFILE — SAME NIGHT, SAME REGIONAL FORECAST</text>
            </svg>
          </div>
          <p className="science-caption">
            Same night, same regional forecast, three very different outcomes — driven entirely
            by where the cold air ends up.
          </p>
        </div>
      </section>

      <section className="features" id="why-it-matters">
        <div className="container">
          <h2>Built on real terrain science</h2>
          <p className="section-sub">
            Not a black box. Every prediction is grounded in physical terrain effects that are
            well understood — we just apply them to your exact coordinates.
          </p>
          <div className="feature-grid">
            <div className="feature-card">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M3 19l6-10 4 6 2-3 6 7H3z" />
                  <circle cx="17" cy="6" r="2" />
                </svg>
              </div>
              <h3>Real terrain, not zip codes</h3>
              <p>
                Elevation, slope, and which way your land faces — pulled from the same government
                survey data used for topographic maps, at your exact pin.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 2v20M12 2l-3 3M12 2l3 3M12 22l-3-3M12 22l3-3M3.5 6.5l17 11M3.5 6.5l4 .5M3.5 6.5l1.5 3.5M20.5 17.5l-4-.5M20.5 17.5l-1.5-3.5M20.5 6.5l-17 11M20.5 6.5l-4 .5M20.5 6.5l-1.5 3.5M3.5 17.5l4-.5M3.5 17.5l1.5-3.5" />
                </svg>
              </div>
              <h3>Trained on real cold nights</h3>
              <p>
                Our model learned from decades of actual overnight lows across terrain that
                ranges from valley floor to ridge line — not a guessed formula.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M3 17l5-6 4 3 5-8 4 5" />
                  <path d="M3 20h18" />
                </svg>
              </div>
              <h3>See the reasoning</h3>
              <p>
                Every result shows the regional forecast, the terrain adjustment, and the final
                estimate — so you can see exactly why, not just a risk label.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 3C8 6 5 9 5 13a7 7 0 0 0 14 0c0-4-3-7-7-10z" />
                  <path d="M12 9v8" />
                </svg>
              </div>
              <h3>Built for small farms</h3>
              <p>
                Precision-ag tools are priced for large operations. This is for the market
                gardener, the backyard orchard, the vineyard on a slope no big service covers.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="how" id="how-it-works">
        <div className="container">
          <h2>How it works</h2>
          <div className="how-steps">
            <div className="how-step">
              <span className="how-num">1</span>
              <h3>Drop a pin</h3>
              <p>Mark your farm on the map, or type your address.</p>
            </div>
            <div className="how-step">
              <span className="how-num">2</span>
              <h3>We read the terrain</h3>
              <p>Elevation, slope, aspect, and land cover, fetched automatically for that exact spot.</p>
            </div>
            <div className="how-step">
              <span className="how-num">3</span>
              <h3>Get your real forecast</h3>
              <p>Tomorrow's regional low, adjusted for your terrain, with a clear risk level.</p>
            </div>
          </div>
        </div>
      </section>

      <section className="cta">
        <div className="container cta-inner">
          <h2>Your farm's terrain is unique. Your forecast should be too.</h2>
          <a href="#auth" className="btn btn-primary btn-lg">Register your farm — free</a>
        </div>
      </section>

      <footer className="footer">
        <div className="container footer-inner">
          <div className="brand brand-footer">
            <span className="brand-mark" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="18" height="18">
                <path
                  d="M12 2v20M4.5 6.5l15 11M19.5 6.5l-15 11M2 12h20"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                />
              </svg>
            </span>
            TerraFrost
          </div>
          <p>Built on public data from NOAA, USGS, and Open-Meteo.</p>
        </div>
      </footer>
    </div>
  );
}
