"""MomentumDesk — Comprehensive Illustrated Visual Guide & Glossary.

Pure Light-theme HTML + crisp inline SVG diagrams (zero external dependencies):
  1. Quick-Start 4-Step Workflow Diagram
  2. 2-BB Envelope Anatomy (±2.5σ / ±0.7σ / Basis MA)
  3. MSH / MSL Market Structure, BOS & Coil Box Diagram
  4. Strength Meter (SM) & RSI(21) Sweet-Spot Gauge
  5. Dual Stoch MI — Fast (21,3,3) vs Smooth (55,21,21) Comparison
  6. CRS (NIFTY, 50) Spread Leadership Diagram
  7. 4 Market-Phase Lifecycle & Annotated Card Anatomy
  8. 2-BB Spatial Track Pattern Decoder (4 real-world examples)
  9. Coil & Structure Lab Quadrant Map Guide
 10. 100-Point Conviction Score Visual Breakdown
 11. Complete Every-Term Glossary (Badges, Columns, Filters & Options Deck)
 12. Step-by-Step Daily Spot & Options Playbook
"""

from __future__ import annotations

import streamlit.components.v1 as components


def render_user_manual() -> None:
    html = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* { box-sizing: border-box; font-family: ui-sans-serif, -apple-system, "Segoe UI", Roboto, sans-serif; }
html { scroll-behavior: smooth; }
body { margin: 0; padding: 0 4px 36px; background: #f8fafc; color: #1e293b; line-height: 1.56; }

/* Sticky frosted navigation toolbar (matches RibbonFilter manual UX) */
.nav-bar {
  position: sticky; top: 0; z-index: 60;
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
  background: rgba(255, 255, 255, 0.96); backdrop-filter: blur(8px);
  border: 1px solid #e2e8f0; border-radius: 11px;
  padding: 7px 10px; margin: 2px 0 12px 0;
  box-shadow: 0 3px 12px rgba(15, 23, 42, 0.06);
}
.nav-group { display: inline-flex; align-items: center; gap: 4px; }
.nav-sep { width: 1px; height: 18px; background: #e2e8f0; margin: 0 2px; }
.nav-btn {
  appearance: none; cursor: pointer;
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
  height: 28px; padding: 0 10px; border-radius: 7px;
  border: 1px solid #cbd5e1; background: #f8fafc; color: #334155;
  font-size: 11.4px; font-weight: 800; line-height: 1; white-space: nowrap;
  transition: background 0.12s, border-color 0.12s, color 0.12s, opacity 0.12s;
}
.nav-btn:hover:not(:disabled) { background: #f0f9ff; border-color: #7dd3fc; color: #0284c7; }
.nav-btn:active:not(:disabled) { transform: translateY(0.5px); }
.nav-btn:disabled { opacity: 0.38; cursor: not-allowed; background: #f8fafc; }
.nav-btn.primary { background: #eff6ff; border-color: #bfdbfe; color: #0369a1; }
.nav-btn.primary:hover:not(:disabled) { background: #dbeafe; border-color: #93c5fd; }
.nav-select {
  height: 28px; max-width: 215px; border-radius: 7px;
  border: 1px solid #cbd5e1; background: #ffffff; color: #0f172a;
  font-size: 11.4px; font-weight: 700; padding: 0 8px; cursor: pointer;
}
.nav-select:focus { outline: 2px solid #bae6fd; outline-offset: 1px; }
.nav-pos {
  font-size: 10.6px; font-weight: 800; color: #475569;
  background: #f1f5f9; border: 1px solid #e2e8f0;
  border-radius: 999px; padding: 3px 9px; white-space: nowrap;
}
.nav-hint { margin-left: auto; font-size: 10.3px; color: #64748b; white-space: nowrap; }
.nav-hint kbd, kbd {
  display: inline-block; padding: 1px 5px; font-size: 9.8px; font-weight: 700;
  color: #334155; background: #f1f5f9; border: 1px solid #cbd5e1;
  border-bottom-width: 2px; border-radius: 4px; white-space: nowrap;
}
.foot-nav {
  display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
  background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px;
  padding: 10px 14px; margin-top: 10px;
}

/* Quick-jump pill strip (no longer sticky; .nav-bar is sticky) */
.toc {
  display: flex; flex-wrap: wrap; align-items: center; gap: 5px;
  margin-bottom: 14px;
}
.toc a {
  text-decoration: none; font-size: 11px; font-weight: 800; color: #0369a1;
  background: #f0f9ff; border: 1px solid #bae6fd; padding: 3.5px 9px;
  border-radius: 999px; white-space: nowrap; transition: all 0.12s;
}
.toc a:hover { background: #e0f2fe; border-color: #7dd3fc; color: #0c4a6e; }
.toc a.active { background: #0284c7; border-color: #0284c7; color: #ffffff; }
.toc-title { font-size: 10.5px; font-weight: 900; color: #64748b; text-transform: uppercase; letter-spacing: .06em; margin-right: 4px; }
.sec.flash {
  border-color: #38bdf8 !important;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.25) !important;
}

/* Hero */
.hero {
  background: linear-gradient(135deg, #f0f9ff 0%, #ffffff 48%, #ecfdf5 100%);
  border: 1px solid #bae6fd; border-radius: 16px; padding: 22px 24px;
  margin-bottom: 14px; box-shadow: 0 2px 10px rgba(2, 132, 199, 0.06);
}
.hero h1 { margin: 0; font-size: 22px; font-weight: 900; color: #0f172a; letter-spacing: -0.02em; }
.hero h1 span { color: #0284c7; }
.hero p { margin: 6px 0 0; font-size: 13.2px; color: #475569; max-width: 920px; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 11px; }
.chip {
  font-size: 10.8px; font-weight: 800; padding: 3px 10px; border-radius: 999px;
  background: #ffffff; border: 1px solid #cbd5e1; color: #334155;
}

/* Section cards */
.sec {
  background: #ffffff; border: 1px solid #e2e8f0; border-radius: 15px;
  padding: 18px 22px; margin-bottom: 14px; scroll-margin-top: 56px;
  box-shadow: 0 1px 5px rgba(15, 23, 42, 0.04);
}
.sec-h {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  border-bottom: 1.5px solid #f1f5f9; padding-bottom: 8px; margin: 0 0 12px;
}
.sec-h h2 { margin: 0; font-size: 16px; font-weight: 900; color: #0f172a; display: flex; align-items: center; gap: 8px; }
.num {
  display: inline-flex; align-items: center; justify-content: center;
  width: 24px; height: 24px; border-radius: 7px; font-size: 12px; font-weight: 900;
  background: #e0f2fe; color: #0369a1; flex-shrink: 0;
}
.sec-tag {
  font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: .05em;
  color: #64748b; background: #f1f5f9; padding: 3px 8px; border-radius: 999px; white-space: nowrap;
}
.lead { font-size: 12.6px; color: #475569; margin: -4px 0 12px; }

/* Diagram frames */
.diag {
  background: #fbfdff; border: 1px solid #e2e8f0; border-radius: 12px;
  padding: 12px; margin: 10px 0 12px; overflow-x: auto;
}
.diag svg { display: block; width: 100%; height: auto; max-width: 100%; }
.diag-cap { font-size: 11px; color: #64748b; font-weight: 700; text-align: center; margin-top: 6px; }

/* Grids */
.g2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 12px; }
.g3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }
.g4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px; }

.box {
  background: #f8fafc; border: 1px solid #e2e8f0; border-top: 3px solid #0284c7;
  border-radius: 11px; padding: 11px 13px; font-size: 12.2px;
}
.box.em { border-top-color: #059669; background: #f6fef9; border-color: #d1fae5; }
.box.ro { border-top-color: #e11d48; background: #fff8f8; border-color: #fecdd3; }
.box.vi { border-top-color: #7c3aed; background: #faf7ff; border-color: #ddd6fe; }
.box.am { border-top-color: #d97706; background: #fffcf3; border-color: #fde68a; }
.box b { display: block; color: #0f172a; font-size: 12.8px; margin-bottom: 4px; }

.callout {
  background: #eff6ff; border-left: 4px solid #0284c7; border-radius: 8px;
  padding: 10px 13px; font-size: 12.2px; color: #0c4a6e; margin-top: 10px;
}
.callout.warn { background: #fffbeb; border-left-color: #d97706; color: #92400e; }
.callout.tip { background: #ecfdf5; border-left-color: #059669; color: #065f46; }

/* Tables */
table { width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 8px; }
th, td { padding: 7.5px 10px; border-bottom: 1px solid #e2e8f0; text-align: left; vertical-align: top; }
th { background: #f8fafc; color: #475569; font-weight: 900; font-size: 10.6px; text-transform: uppercase; letter-spacing: .04em; white-space: nowrap; }
tr:hover td { background: #f8fbff; }

/* Pills & Code */
.pill { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 10.6px; font-weight: 800; white-space: nowrap; }
.pg { background: #ecfdf5; color: #047857; border: 1px solid #a7f3d0; }
.pr { background: #fff1f2; color: #be123c; border: 1px solid #fecdd3; }
.pb { background: #eff6ff; color: #0369a1; border: 1px solid #bae6fd; }
.pv { background: #f5f3ff; color: #6d28d9; border: 1px solid #ddd6fe; }
.pa { background: #fffbeb; color: #b45309; border: 1px solid #fde68a; }
.ps { background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }
code { background: #f1f5f9; border: 1px solid #e2e8f0; padding: 1px 5px; border-radius: 5px; font-size: 11.2px; color: #0369a1; font-weight: 700; }

/* Glossary search */
.gl-search {
  width: 100%; max-width: 360px; padding: 7px 11px; border: 1px solid #cbd5e1;
  border-radius: 9px; font-size: 12.2px; margin-bottom: 8px; color: #0f172a; background: #fff;
}
.gl-search:focus { outline: 2px solid #bae6fd; border-color: #0284c7; }
</style>
</head>
<body>

  <!-- STICKY NAVIGATION TOOLBAR (Back / Forward / Prev / Jump / Next / Top) -->
  <div class="nav-bar">
    <div class="nav-group">
      <button type="button" class="nav-btn" id="btn-back" title="Go back in history (Alt+←)">← Back</button>
      <button type="button" class="nav-btn" id="btn-fwd" title="Go forward in history (Alt+→)">Forward →</button>
    </div>
    <span class="nav-sep"></span>
    <div class="nav-group">
      <button type="button" class="nav-btn primary" id="btn-prev" title="Previous section ([)">‹ Prev</button>
      <select class="nav-select" id="jump-sel" aria-label="Jump to section">
        <option value="s-start">1. Quick Start Workflow</option>
        <option value="s-2bb">2. BB Momentum (BBM)</option>
        <option value="s-struct">3. MSH / MSL &amp; Coil Box</option>
        <option value="s-sm">4. Strength Meter &amp; RSI</option>
        <option value="s-smi">5. Dual Stoch MI</option>
        <option value="s-crs">6. CRS (NIFTY, 50)</option>
        <option value="s-lanes">7. 4 Lanes &amp; Card Anatomy</option>
        <option value="s-track">8. BBM Track Decoder</option>
        <option value="s-coil">9. Coil Lab Quadrant</option>
        <option value="s-score">10. Score (0–100)</option>
        <option value="s-tabs">11. What Each Tab Does</option>
        <option value="s-gloss">12. A–Z Glossary</option>
        <option value="s-play">13. Daily Playbook</option>
      </select>
      <button type="button" class="nav-btn primary" id="btn-next" title="Next section (])">Next ›</button>
    </div>
    <span class="nav-sep"></span>
    <span class="nav-pos" id="sec-pos">1 / 13</span>
    <button type="button" class="nav-btn" id="btn-top" title="Scroll back to top (Home)">↑ Top</button>
    <span class="nav-hint">Keys: <kbd>Alt</kbd>+<kbd>←/→</kbd> history · <kbd>[</kbd>/<kbd>]</kbd> section · <kbd>Home</kbd> top</span>
  </div>

  <!-- HERO -->
  <div class="hero">
    <h1>📘 Momentum<span>Desk</span> — BB Momentum Illustrated Manual</h1>
    <p><b>BBM = BB Momentum.</b> Everything you need to master this scanner: how the 2 Bollinger Bands, MSH/MSL structure, Strength Meter (SM), Dual Stoch MI, and CRS (NIFTY, 50) work together on live NSE F&amp;O Spot &amp; Options.</p>
    <div class="chips">
      <span class="chip">BB Momentum (BBM ±2.5σ / ±0.7σ)</span>
      <span class="chip">MSH / MSL Market Structure</span>
      <span class="chip">Strength Meter (SM) &amp; RSI(21)</span>
      <span class="chip">Dual Stoch MI (21,3,3 &amp; 55,21,21)</span>
      <span class="chip">CRS (NIFTY, 50)</span>
      <span class="chip">13 Visual Diagrams</span>
    </div>
  </div>

  <!-- QUICK-JUMP PILLS -->
  <div class="toc">
    <span class="toc-title">Jump:</span>
    <a href="#s-start">1. Quick Start</a>
    <a href="#s-2bb">2. BB Momentum</a>
    <a href="#s-struct">3. MSH / MSL</a>
    <a href="#s-sm">4. Strength Meter</a>
    <a href="#s-smi">5. Dual Stoch MI</a>
    <a href="#s-crs">6. CRS (NIFTY)</a>
    <a href="#s-lanes">7. 4 Lanes &amp; Card</a>
    <a href="#s-track">8. BBM Track</a>
    <a href="#s-coil">9. Coil Lab</a>
    <a href="#s-score">10. Score (0-100)</a>
    <a href="#s-tabs">11. All Tabs</a>
    <a href="#s-gloss">12. Glossary</a>
    <a href="#s-play">13. Daily Playbook</a>
  </div>

  <!-- SECTION 1: QUICK START -->
  <div class="sec" id="s-start">
    <div class="sec-h"><h2><span class="num">1</span> How to Use MomentumDesk (4-Step Workflow)</h2><span class="sec-tag">Start Here</span></div>
    <p class="lead">The entire terminal runs from a single slim top bar — open the left sidebar (<code>»</code>) only once in the morning to connect your broker &amp; fetch Bhavcopy.</p>
    <div class="diag">
      <svg viewBox="0 0 920 155">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b"/>
          </marker>
        </defs>
        <!-- Step 1 -->
        <rect x="8" y="14" width="204" height="126" rx="12" fill="#f0f9ff" stroke="#7dd3fc" stroke-width="1.5"/>
        <circle cx="32" cy="38" r="13" fill="#0284c7"/><text x="32" y="42.5" text-anchor="middle" font-size="12" font-weight="900" fill="#fff">1</text>
        <text x="53" y="42" font-size="12.5" font-weight="900" fill="#0f172a">Connect Broker</text>
        <text x="20" y="68" font-size="10.8" fill="#334155">Click top-left » sidebar</text>
        <text x="20" y="85" font-size="10.8" fill="#334155">• Upstox Access Token</text>
        <text x="20" y="101" font-size="10.8" fill="#334155">• Definedge 2-Step OTP</text>
        <text x="20" y="117" font-size="10.8" fill="#334155">• AliceBlue OAuth Login</text>

        <line x1="214" y1="77" x2="236" y2="77" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Step 2 -->
        <rect x="240" y="14" width="204" height="126" rx="12" fill="#ecfdf5" stroke="#6ee7b7" stroke-width="1.5"/>
        <circle cx="264" cy="38" r="13" fill="#059669"/><text x="264" y="42.5" text-anchor="middle" font-size="12" font-weight="900" fill="#fff">2</text>
        <text x="285" y="42" font-size="12.5" font-weight="900" fill="#0f172a">Load NSE Files</text>
        <text x="252" y="68" font-size="10.8" fill="#334155">Open NSE.json &amp; Bhavcopy</text>
        <text x="252" y="85" font-size="10.8" fill="#334155">• Update NSE.json (daily)</text>
        <text x="252" y="101" font-size="10.8" fill="#334155">• Fetch or Upload FO / CM</text>
        <text x="252" y="117" font-size="10.8" fill="#047857" font-weight="700">✓ Auto-detects FO vs CM</text>

        <line x1="446" y1="77" x2="468" y2="77" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Step 3 -->
        <rect x="472" y="14" width="204" height="126" rx="12" fill="#f5f3ff" stroke="#c4b5fd" stroke-width="1.5"/>
        <circle cx="496" cy="38" r="13" fill="#7c3aed"/><text x="496" y="42.5" text-anchor="middle" font-size="12" font-weight="900" fill="#fff">3</text>
        <text x="517" y="42" font-size="12.5" font-weight="900" fill="#0f172a">Set Top Controls</text>
        <text x="484" y="68" font-size="10.8" fill="#334155">Pick right from top bar:</text>
        <text x="484" y="85" font-size="10.8" fill="#334155">• Universe: All F&amp;O (230)</text>
        <text x="484" y="101" font-size="10.8" fill="#334155">• TF: 3 / 5 / 15 / 60 / D</text>
        <text x="484" y="117" font-size="10.8" fill="#334155">• Stoch MI: Fast / Smooth / Dual</text>

        <line x1="678" y1="77" x2="700" y2="77" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Step 4 -->
        <rect x="704" y="14" width="208" height="126" rx="12" fill="#fffbeb" stroke="#fcd34d" stroke-width="1.5"/>
        <circle cx="728" cy="38" r="13" fill="#d97706"/><text x="728" y="42.5" text-anchor="middle" font-size="12" font-weight="900" fill="#fff">4</text>
        <text x="749" y="42" font-size="12.5" font-weight="900" fill="#0f172a">Scan → Hover → Trade</text>
        <text x="716" y="68" font-size="10.8" fill="#334155">• Hover ANY card/row for</text>
        <text x="724" y="84" font-size="10.8" fill="#0f172a" font-weight="700">live 4-Pane Chart popup!</text>
        <text x="716" y="101" font-size="10.8" fill="#334155">• Check R:R in Workbench</text>
        <text x="716" y="117" font-size="10.8" fill="#334155">• Confirm CE/PE on Options</text>
      </svg>
    </div>
    <div class="callout tip"><b>💡 Quick Live Tip:</b> Click the <b>»</b> button at the top-left to connect your broker, verify green checkmarks on <b>NSE.json</b> / <b>Options</b> / <b>Spot</b>, and switch <b>Stoch MI Profile</b> or <b>Show MSH / MSL on Hover Chart</b> under <b>BBM &amp; Engine Tuning</b>.</div>
  </div>

  <!-- SECTION 2: 2 BOLLINGER BANDS -->
  <div class="sec" id="s-2bb">
    <div class="sec-h"><h2><span class="num">2</span> BB Momentum (BBM) — Core Volatility Envelope</h2><span class="sec-tag">Indicator 1 of 5</span></div>
    <p class="lead">Standard Bollinger Bands only use one pair of lines. MomentumDesk uses <b>two nested bands</b> around <code>Basis = SMA(21)</code> using TradingView's exact population standard deviation (<code>ddof=0</code>) — separating <b>chop</b>, <b>clean momentum</b>, and <b>overextended climax</b> automatically.</p>
    <div class="diag">
      <svg viewBox="0 0 965 265">
        <!-- Outer shaded zones -->
        <rect x="60" y="18" width="760" height="36" fill="rgba(217,119,6,0.08)"/>
        <rect x="60" y="54" width="760" height="54" fill="rgba(5,150,105,0.08)"/>
        <rect x="60" y="108" width="760" height="48" fill="rgba(124,58,237,0.08)"/>
        <rect x="60" y="156" width="760" height="54" fill="rgba(225,29,72,0.07)"/>
        <rect x="60" y="210" width="760" height="36" fill="rgba(217,119,6,0.08)"/>

        <!-- Horizontal band lines -->
        <line x1="60" y1="54" x2="820" y2="54" stroke="#089981" stroke-width="1.6" stroke-dasharray="6,3"/>
        <line x1="60" y1="108" x2="820" y2="108" stroke="#089981" stroke-width="2.0"/>
        <line x1="60" y1="132" x2="820" y2="132" stroke="#2563eb" stroke-width="2.2"/>
        <line x1="60" y1="156" x2="820" y2="156" stroke="#f23645" stroke-width="2.0"/>
        <line x1="60" y1="210" x2="820" y2="210" stroke="#f23645" stroke-width="1.6" stroke-dasharray="6,3"/>

        <!-- Right labels -->
        <text x="828" y="58" font-size="10.2" font-weight="900" fill="#047857">+2.5σ Outer Upper</text>
        <text x="828" y="112" font-size="10.2" font-weight="900" fill="#089981">+0.7σ Inner Upper</text>
        <text x="828" y="136" font-size="10.2" font-weight="900" fill="#2563eb">0σ Basis SMA(21)</text>
        <text x="828" y="160" font-size="10.2" font-weight="900" fill="#e11d48">−0.7σ Inner Lower</text>
        <text x="828" y="214" font-size="10.2" font-weight="900" fill="#be123c">−2.5σ Outer Lower</text>

        <!-- Zone descriptions on left -->
        <text x="68" y="40" font-size="9.5" font-weight="800" fill="#b45309">EXT ▲ CLIMAX ZONE (&gt; +2.5σ) · Avoid chasing! (−12 pts penalty)</text>
        <text x="68" y="72" font-size="9.5" font-weight="800" fill="#047857">UP MOMENTUM SWEET SPOT (+0.7σ to +2.5σ) · Best long zone</text>
        <text x="68" y="126" font-size="9.2" font-weight="800" fill="#6d28d9">NO MOMENTUM / COIL ZONE (−0.7σ to +0.7σ) · Choppy inside! Wait for exit</text>
        <text x="68" y="200" font-size="9.5" font-weight="800" fill="#be123c">DOWN MOMENTUM SWEET SPOT (−2.5σ to −0.7σ) · Best short zone</text>
        <text x="68" y="232" font-size="9.5" font-weight="800" fill="#b45309">EXT ▼ CLIMAX ZONE (&lt; −2.5σ) · Mean-reversion risk! (−12 pts penalty)</text>

        <!-- Illustrative Price Wave -->
        <path d="M 90,224 Q 140,226 190,192 T 290,145 Q 340,122 390,142 Q 430,152 470,128 L 520,96 Q 580,68 650,74 L 710,36 Q 750,30 795,62"
              fill="none" stroke="#0f172a" stroke-width="2.6" stroke-linecap="round"/>

        <!-- Annotated Dots -->
        <circle cx="95" cy="224" r="5" fill="#d97706" stroke="#fff" stroke-width="1.5"/>
        <rect x="74" y="176" width="90" height="20" rx="5" fill="#fffbeb" stroke="#fcd34d"/>
        <text x="119" y="189" text-anchor="middle" font-size="8.8" font-weight="800" fill="#b45309">1. Oversold Turn</text>

        <circle cx="388" cy="141" r="5" fill="#7c3aed" stroke="#fff" stroke-width="1.5"/>
        <rect x="332" y="164" width="108" height="20" rx="5" fill="#f5f3ff" stroke="#c4b5fd"/>
        <text x="386" y="177" text-anchor="middle" font-size="8.8" font-weight="800" fill="#6d28d9">2. Coiling Inside ±0.7σ</text>

        <circle cx="512" cy="103" r="5.5" fill="#059669" stroke="#fff" stroke-width="1.5"/>
        <rect x="444" y="76" width="105" height="20" rx="5" fill="#ecfdf5" stroke="#6ee7b7"/>
        <text x="496" y="89" text-anchor="middle" font-size="8.8" font-weight="800" fill="#047857">3. Ignition Exit ▲</text>

        <circle cx="712" cy="36" r="5.5" fill="#d97706" stroke="#fff" stroke-width="1.5"/>
        <rect x="646" y="12" width="102" height="19" rx="5" fill="#fffbeb" stroke="#fcd34d"/>
        <text x="697" y="24.5" text-anchor="middle" font-size="8.6" font-weight="800" fill="#b45309">4. Climax / Book!</text>
      </svg>
      <div class="diag-cap">Diagram 1 — Every candle automatically maps into one of 5 volatility zones measured in standard deviations (Z-Score σ) from Basis MA.</div>
    </div>
    <div class="g3">
      <div class="box em"><b>Up Momentum</b><code>Close &gt; +0.7σ</code><br>Price broke outside the Inner Upper band. Buyers control volatility. Highest R:R when <code>+0.7σ &lt; Z ≤ +2.5σ</code>.</div>
      <div class="box vi"><b>No Momentum (Inside Coil)</b><code>−0.7σ ≤ Close ≤ +0.7σ</code><br>Price is trapped inside the noise channel. Avoid random entries — watch for tight squeeze breakout!</div>
      <div class="box ro"><b>Down Momentum</b><code>Close &lt; −0.7σ</code><br>Price broke below the Inner Lower band. Sellers dominate. Sweet spot is <code>−2.5σ ≤ Z &lt; −0.7σ</code>.</div>
    </div>
  </div>

  <!-- SECTION 3: MSH / MSL MARKET STRUCTURE -->
  <div class="sec" id="s-struct">
    <div class="sec-h"><h2><span class="num">3</span> MSH / MSL Market Structure, BOS &amp; Coil Box</h2><span class="sec-tag">Indicator 2 of 5</span></div>
    <p class="lead">Price action gives context to the bands. MomentumDesk tracks <b>strict (2,2)</b> and <b>relaxed (1,1)</b> pivots confirmed by a candle break, deletes levels once negated (<b>BOS</b>), and measures the live range between active floor (<code>MSL</code>) and ceiling (<code>MSH</code>).</p>
    <div class="diag">
      <svg viewBox="0 0 920 250">
        <!-- Background coil box -->
        <rect x="290" y="74" width="320" height="104" fill="rgba(124,58,237,0.06)" stroke="#a78bfa" stroke-dasharray="4,3"/>
        <text x="450" y="131" text-anchor="middle" font-size="11" font-weight="900" fill="#7c3aed">COIL BOX: Box Tight% = (MSH − MSL) / LTP × 100</text>
        <text x="450" y="147" text-anchor="middle" font-size="9.5" fill="#6d28d9">Smaller % = tighter spring before explosive move!</text>

        <!-- MSH & MSL horizontal ray lines -->
        <line x1="80" y1="74" x2="860" y2="74" stroke="#e11d48" stroke-width="1.5" stroke-dasharray="6,4"/>
        <rect x="752" y="61" width="108" height="22" rx="5" fill="#ffe4e6" stroke="#fda4af"/>
        <text x="806" y="75.5" text-anchor="middle" font-size="9.5" font-weight="900" fill="#be123c">TRIGGER = MSH ▲</text>

        <line x1="80" y1="178" x2="860" y2="178" stroke="#059669" stroke-width="1.5" stroke-dasharray="6,4"/>
        <rect x="752" y="166" width="108" height="22" rx="5" fill="#d1fae5" stroke="#6ee7b7"/>
        <text x="806" y="180.5" text-anchor="middle" font-size="9.5" font-weight="900" fill="#047857">FLOOR = MSL</text>

        <!-- Target Outer Upper BB -->
        <line x1="600" y1="28" x2="860" y2="28" stroke="#0284c7" stroke-width="1.4" stroke-dasharray="4,3"/>
        <text x="858" y="22" text-anchor="end" font-size="9.3" font-weight="900" fill="#0284c7">TARGET: Outer Upper BB (+2.5σ)</text>

        <!-- Price path -->
        <path d="M 90,118 L 150,74 L 220,164 L 290,126 L 350,86 L 415,178 L 490,104 L 555,152 L 620,66 L 680,44 L 720,30"
              fill="none" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>

        <!-- MSH badge -->
        <rect x="130" y="45" width="40" height="19" rx="4" fill="#f4b6b6"/>
        <text x="150" y="58" text-anchor="middle" font-size="9.5" font-weight="900" fill="#7f1d1d">MSH</text>
        <circle cx="150" cy="74" r="4.5" fill="#e11d48"/>

        <!-- Lower MSH badge -->
        <rect x="330" y="58" width="40" height="19" rx="4" fill="#f4b6b6"/>
        <text x="350" y="71" text-anchor="middle" font-size="9.5" font-weight="900" fill="#7f1d1d">MSH</text>

        <!-- MSL badge -->
        <rect x="395" y="188" width="40" height="19" rx="4" fill="#bbf7d0"/>
        <text x="415" y="201" text-anchor="middle" font-size="9.5" font-weight="900" fill="#065f46">MSL</text>
        <circle cx="415" cy="178" r="4.5" fill="#059669"/>

        <!-- BOS Breakout marker -->
        <circle cx="620" cy="66" r="7" fill="#059669" stroke="#fff" stroke-width="2"/>
        <rect x="572" y="34" width="96" height="22" rx="5" fill="#059669"/>
        <text x="620" y="48.5" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fff">BOS ▲ IGNITION!</text>
        <text x="620" y="92" text-anchor="middle" font-size="8.8" font-weight="700" fill="#047857">Close &gt; MSH negates</text>
        <text x="620" y="103" text-anchor="middle" font-size="8.8" font-weight="700" fill="#047857">bearish structure!</text>

        <!-- Reward / Risk bracket -->
        <line x1="690" y1="74" x2="690" y2="28" stroke="#059669" stroke-width="2"/>
        <text x="700" y="55" font-size="9" font-weight="800" fill="#059669">Reward</text>
        <line x1="690" y1="74" x2="690" y2="126" stroke="#e11d48" stroke-width="2"/>
        <text x="700" y="106" font-size="9" font-weight="800" fill="#e11d48">Risk (to Basis)</text>
      </svg>
      <div class="diag-cap">Diagram 2 — Active MSH acts as overhead resistance, MSL acts as floor support. Closing through MSH fires <b>BOS ▲</b> (and closing below MSL fires <b>BOS ▼</b>).</div>
    </div>
    <div class="g2">
      <div class="box ro"><b>How MSH (Market Structure High) is formed</b>A pivot high (1-bar or 2-bar) confirmed by a bearish bar break (<code>low &lt; low[1]</code>). Stays active as resistance until a candle <b>closes above it</b>.</div>
      <div class="box em"><b>How MSL (Market Structure Low) is formed</b>A pivot low (1-bar or 2-bar) confirmed by a bullish bar break (<code>high &gt; high[1]</code>). Stays active as support until a candle <b>closes below it</b>.</div>
    </div>
  </div>

  <!-- SECTION 4: STRENGTH METER & RSI(21) -->
  <div class="sec" id="s-sm">
    <div class="sec-h"><h2><span class="num">4</span> Strength Meter (SM) &amp; RSI(21) Sweet Spot</h2><span class="sec-tag">Indicator 3 of 5</span></div>
    <p class="lead"><code>SM Strength = RSI(EMA(Close, 14), 14)</code> smooths out candle noise so you catch true internal momentum shifts, compared against its <code>Meter = EMA(Strength, 21)</code> signal line. Below it sits classic <code>RSI(21)</code> highlighting the sweet-spot zone.</p>
    <div class="diag">
      <svg viewBox="0 0 920 205">
        <!-- Left: SM chart -->
        <rect x="20" y="14" width="545" height="175" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
        <rect x="20" y="14" width="230" height="175" fill="rgba(225,29,72,0.045)"/>
        <rect x="250" y="14" width="315" height="175" fill="rgba(5,150,105,0.055)"/>
        <line x1="20" y1="48" x2="565" y2="48" stroke="#f23645" stroke-dasharray="4,3"/>
        <line x1="20" y1="100" x2="565" y2="100" stroke="#94a3b8" stroke-dasharray="3,3"/>
        <line x1="20" y1="152" x2="565" y2="152" stroke="#089981" stroke-dasharray="4,3"/>
        <text x="556" y="44" text-anchor="end" font-size="9" font-weight="800" fill="#be123c">80 Strong / OB</text>
        <text x="556" y="96" text-anchor="end" font-size="9" font-weight="800" fill="#64748b">50 Balance</text>
        <text x="556" y="148" text-anchor="end" font-size="9" font-weight="800" fill="#047857">20 Weak / OS</text>
        <!-- Meter (purple) -->
        <path d="M 35,98 Q 120,126 220,154 Q 320,162 420,120 T 550,62" fill="none" stroke="#9333ea" stroke-width="2.2"/>
        <!-- Strength (blue) -->
        <path d="M 35,112 Q 115,150 185,168 Q 225,172 250,156 Q 315,112 405,74 T 550,36" fill="none" stroke="#0284c7" stroke-width="2.5"/>
        <circle cx="250" cy="156" r="5.5" fill="#059669" stroke="#fff" stroke-width="1.6"/>
        <rect x="256" y="128" width="136" height="20" rx="5" fill="#ecfdf5" stroke="#6ee7b7"/>
        <text x="324" y="141" text-anchor="middle" font-size="8.8" font-weight="900" fill="#047857">Bullish Cross (SM ▲)</text>
        <text x="32" y="30" font-size="10.2" font-weight="900" fill="#0f172a">Strength Meter: <tspan fill="#0284c7">Strength</tspan> vs <tspan fill="#9333ea">Meter EMA(21)</tspan></text>

        <!-- Right: RSI(21) horizontal gauge -->
        <rect x="590" y="14" width="310" height="175" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
        <text x="610" y="38" font-size="11.5" font-weight="900" fill="#0f172a">RSI(21) Sweet-Spot Gauge</text>
        <text x="610" y="55" font-size="10" fill="#64748b">Best momentum trends live inside the star ★ bands:</text>
        <rect x="610" y="80" width="270" height="28" rx="7" fill="#f1f5f9" stroke="#cbd5e1"/>
        <!-- Zones: 0..35, 35..45 bear sweet, 45..55 neutral, 55..65 bull sweet, 65..100 -->
        <rect x="610" y="80" width="94.5" height="28" rx="7" fill="#fee2e2"/>
        <rect x="704.5" y="80" width="27" height="28" fill="#f43f5e"/>
        <rect x="731.5" y="80" width="27" height="28" fill="#e2e8f0"/>
        <rect x="758.5" y="80" width="27" height="28" fill="#10b981"/>
        <rect x="785.5" y="80" width="94.5" height="28" rx="7" fill="#dcfce7"/>
        <text x="610" y="122" font-size="9" fill="#64748b" font-weight="700">0</text>
        <text x="704.5" y="122" text-anchor="middle" font-size="9" fill="#be123c" font-weight="900">35</text>
        <text x="731.5" y="122" text-anchor="middle" font-size="9" fill="#475569" font-weight="900">45</text>
        <text x="758.5" y="122" text-anchor="middle" font-size="9" fill="#047857" font-weight="900">55</text>
        <text x="785.5" y="122" text-anchor="middle" font-size="9" fill="#047857" font-weight="900">65</text>
        <text x="880" y="122" text-anchor="end" font-size="9" fill="#64748b" font-weight="700">100</text>
        <text x="610" y="147" font-size="10" fill="#047857" font-weight="800">★ 55–65: Bullish Sweet Spot (+8 pts)</text>
        <text x="610" y="164" font-size="10" fill="#be123c" font-weight="800">★ 35–45: Bearish Sweet Spot (+8 pts)</text>
        <text x="610" y="180" font-size="9.5" fill="#64748b">Customizable in » sidebar (RSI Low / High)</text>
      </svg>
      <div class="diag-cap">Diagram 3 — When Strength (blue) crosses above Meter (purple) from below 20, expect sustained upward momentum.</div>
    </div>
  </div>

  <!-- SECTION 5: DUAL STOCH MI -->
  <div class="sec" id="s-smi">
    <div class="sec-h"><h2><span class="num">5</span> Dual Stoch MI — Fast (21,3,3) vs Smooth (55,21,21)</h2><span class="sec-tag">Indicator 4 of 5</span></div>
    <p class="lead">Your terminal supports <b>two complementary Stochastic Momentum Index speeds</b> — switch between <b>Fast</b>, <b>Smooth</b>, or <b>Dual (Both)</b> right from the top bar! Highest conviction happens when <b>BOTH</b> point in the same direction (<code>SMI+ ▲</code> or <code>SMI+ ▼</code>).</p>
    <div class="diag">
      <svg viewBox="0 0 920 190">
        <!-- Fast card -->
        <rect x="16" y="12" width="430" height="166" rx="11" fill="#ffffff" stroke="#bae6fd" stroke-width="1.5"/>
        <text x="32" y="34" font-size="12" font-weight="900" fill="#0284c7">⚡ FAST Stoch MI (21, 3, 3) — Entry Timing</text>
        <rect x="30" y="68" width="402" height="58" fill="rgba(2,132,199,0.045)"/>
        <line x1="30" y1="68" x2="432" y2="68" stroke="#089981" stroke-dasharray="3,2"/>
        <line x1="30" y1="97" x2="432" y2="97" stroke="#94a3b8"/>
        <line x1="30" y1="126" x2="432" y2="126" stroke="#f23645" stroke-dasharray="3,2"/>
        <text x="428" y="64" text-anchor="end" font-size="8.5" fill="#047857" font-weight="800">+40</text>
        <text x="428" y="94" text-anchor="end" font-size="8.5" fill="#64748b" font-weight="800">0</text>
        <text x="428" y="123" text-anchor="end" font-size="8.5" fill="#be123c" font-weight="800">-40</text>
        <path d="M 35,128 Q 75,142 110,92 Q 150,52 190,110 Q 230,136 270,82 Q 320,46 375,58 L 425,48" fill="none" stroke="#0284c7" stroke-width="2.2"/>
        <path d="M 35,132 Q 80,138 118,98 Q 158,64 198,108 Q 240,128 282,88 Q 330,58 380,62 L 425,54" fill="none" stroke="#f59e0b" stroke-width="1.8"/>
        <text x="32" y="162" font-size="10.2" fill="#475569"><tspan font-weight="800">Best for:</tspan> Catching fast intraday turns &amp; pinpointing entry bars (+11 pts).</text>

        <!-- Smooth card -->
        <rect x="474" y="12" width="430" height="166" rx="11" fill="#ffffff" stroke="#ddd6fe" stroke-width="1.5"/>
        <text x="490" y="34" font-size="12" font-weight="900" fill="#7c3aed">🌊 SMOOTH Stoch MI (55, 21, 21) — Swing Wave</text>
        <rect x="488" y="68" width="402" height="58" fill="rgba(124,58,237,0.045)"/>
        <line x1="488" y1="68" x2="890" y2="68" stroke="#089981" stroke-dasharray="3,2"/>
        <line x1="488" y1="97" x2="890" y2="97" stroke="#94a3b8"/>
        <line x1="488" y1="126" x2="890" y2="126" stroke="#f23645" stroke-dasharray="3,2"/>
        <text x="886" y="64" text-anchor="end" font-size="8.5" fill="#047857" font-weight="800">+40</text>
        <text x="886" y="94" text-anchor="end" font-size="8.5" fill="#64748b" font-weight="800">0</text>
        <text x="886" y="123" text-anchor="end" font-size="8.5" fill="#be123c" font-weight="800">-40</text>
        <path d="M 493,134 Q 580,140 650,118 Q 730,90 800,66 T 885,54" fill="none" stroke="#9333ea" stroke-width="2.4"/>
        <path d="M 493,140 Q 590,144 670,124 Q 750,100 815,82 T 885,72" fill="none" stroke="#e11d48" stroke-width="1.8" stroke-dasharray="4,2"/>
        <text x="490" y="162" font-size="10.2" fill="#475569"><tspan font-weight="800">Best for:</tspan> Filtering out whipsaws &amp; riding clean swing regimes (+8 pts).</text>
      </svg>
      <div class="diag-cap">Diagram 4 — Fast finds <i>when</i> to enter; Smooth tells you <i>which side</i> the institutional wave is flowing. When both turn green = <b>SMI+ ▲</b>!</div>
    </div>
  </div>

  <!-- SECTION 6: CRS (NIFTY, 50) -->
  <div class="sec" id="s-crs">
    <div class="sec-h"><h2><span class="num">6</span> CRS (NIFTY, 50) — Comparative Relative Strength</h2><span class="sec-tag">Indicator 5 of 5</span></div>
    <p class="lead"><code>CRS = Stock Close ÷ NIFTY Close</code> plotted against <code>SMA(CRS, 50)</code>. Always buy stocks <b>outperforming NIFTY</b> (green spread fill) and short stocks <b>underperforming NIFTY</b> (red spread fill) — even on sideways index days, leaders run hardest.</p>
    <div class="diag">
      <svg viewBox="0 0 920 155">
        <line x1="30" y1="20" x2="890" y2="20" stroke="#f1f5f9"/>
        <line x1="30" y1="130" x2="890" y2="130" stroke="#f1f5f9"/>
        <!-- Red lagging zone -->
        <polygon points="40,68 160,92 280,112 390,94 390,82 280,76 160,72 40,66" fill="rgba(242,54,69,0.18)"/>
        <!-- Green leading zone -->
        <polygon points="390,82 500,66 640,42 780,30 880,22 880,62 780,68 640,76 500,80 390,82" fill="rgba(8,153,129,0.22)"/>
        <!-- SMA 50 -->
        <path d="M 40,66 L 160,72 L 280,76 L 390,82 L 500,80 L 640,76 L 780,68 L 880,62" fill="none" stroke="#2962FF" stroke-width="2.1"/>
        <!-- CRS line -->
        <path d="M 40,68 L 160,92 L 280,112 L 390,82 L 500,66 L 640,42 L 780,30 L 880,22" fill="none" stroke="#0f172a" stroke-width="2.4"/>
        <circle cx="390" cy="82" r="5.5" fill="#059669" stroke="#fff" stroke-width="1.6"/>
        <text x="195" y="132" text-anchor="middle" font-size="10" font-weight="800" fill="#be123c">CRS &lt; SMA50 (Laggard · Short Bias ↓)</text>
        <text x="665" y="110" text-anchor="middle" font-size="10" font-weight="800" fill="#047857">CRS &gt; SMA50 (Leader · Long Bias ↑)</text>
        <text x="390" y="106" text-anchor="middle" font-size="9" font-weight="900" fill="#047857">Leadership Flip!</text>
      </svg>
    </div>
  </div>

  <!-- SECTION 7: 4 LANES & CARD ANATOMY -->
  <div class="sec" id="s-lanes">
    <div class="sec-h"><h2><span class="num">7</span> Signal Desk: 4 Market-Phase Lanes &amp; Card Anatomy</h2><span class="sec-tag">Visual Board</span></div>
    <p class="lead">Every stock naturally cycles through these 4 lanes. <b>Double-click</b> (or double-tap) any card to open it in <b>Chart Workbench</b>, <b>right-click</b> (or long-press) for TradingView &amp; Copy options, or <b>hover / tap</b> to pop up its instant <b>4-Pane Light Chart</b>.</p>
    <div class="diag">
      <svg viewBox="0 0 920 112">
        <defs>
          <marker id="ar2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b"/>
          </marker>
        </defs>
        <rect x="14" y="18" width="196" height="72" rx="11" fill="#f5f3ff" stroke="#c4b5fd" stroke-width="1.8"/>
        <text x="112" y="45" text-anchor="middle" font-size="12" font-weight="900" fill="#6d28d9">🌀 INSIDE-BB COIL</text>
        <text x="112" y="63" text-anchor="middle" font-size="10" fill="#475569">Trapped in ±0.7σ · Tight Box%</text>
        <text x="112" y="78" text-anchor="middle" font-size="9.5" font-weight="800" fill="#7c3aed">Action: Watchlist Only</text>

        <line x1="212" y1="54" x2="240" y2="54" stroke="#64748b" stroke-width="2" marker-end="url(#ar2)"/>

        <rect x="244" y="18" width="196" height="72" rx="11" fill="#ecfdf5" stroke="#6ee7b7" stroke-width="1.8"/>
        <text x="342" y="45" text-anchor="middle" font-size="12" font-weight="900" fill="#047857">🚀 IGNITION</text>
        <text x="342" y="63" text-anchor="middle" font-size="10" fill="#475569">BOS ▲/▼ or Squeeze Release</text>
        <text x="342" y="78" text-anchor="middle" font-size="9.5" font-weight="800" fill="#059669">Action: PRIME ENTRY</text>

        <line x1="442" y1="54" x2="470" y2="54" stroke="#64748b" stroke-width="2" marker-end="url(#ar2)"/>

        <rect x="474" y="18" width="196" height="72" rx="11" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.8"/>
        <text x="572" y="45" text-anchor="middle" font-size="12" font-weight="900" fill="#0369a1">⚡ MOMENTUM</text>
        <text x="572" y="63" text-anchor="middle" font-size="10" fill="#475569">Inside ±0.7σ .. ±2.5σ Wave</text>
        <text x="572" y="78" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0284c7">Action: Ride / Trail</text>

        <line x1="672" y1="54" x2="700" y2="54" stroke="#64748b" stroke-width="2" marker-end="url(#ar2)"/>

        <rect x="704" y="18" width="200" height="72" rx="11" fill="#fffbeb" stroke="#fcd34d" stroke-width="1.8"/>
        <text x="804" y="45" text-anchor="middle" font-size="12" font-weight="900" fill="#b45309">⚠️ EXTREME</text>
        <text x="804" y="63" text-anchor="middle" font-size="10" fill="#475569">Outside ±2.5σ Outer BB</text>
        <text x="804" y="78" text-anchor="middle" font-size="9.5" font-weight="800" fill="#d97706">Action: Book / Don't Chase</text>
      </svg>
    </div>

    <!-- Annotated Card Anatomy -->
    <div class="diag">
      <svg viewBox="0 0 920 205">
        <!-- Sample card in center -->
        <rect x="290" y="22" width="320" height="158" rx="14" fill="#ffffff" stroke="#0284c7" stroke-width="2"/>
        <text x="310" y="50" font-size="17" font-weight="900" fill="#0f172a">HAL</text>
        <rect x="498" y="34" width="92" height="22" rx="11" fill="#ecfdf5" stroke="#a7f3d0"/>
        <text x="544" y="49" text-anchor="middle" font-size="10.2" font-weight="900" fill="#047857">BOS-IGN ▲</text>
        <text x="310" y="76" font-size="13.5" font-weight="700" fill="#334155">₹4,380.25</text>
        <text x="590" y="76" text-anchor="end" font-size="13.5" font-weight="800" fill="#059669">+2.14%</text>
        <!-- Mini 3-zone BBM strip -->
        <rect x="310" y="92" width="105" height="12" rx="4" fill="#fecdd3"/>
        <rect x="415" y="92" width="70" height="12" fill="#ddd6fe" stroke="#7c3aed" stroke-width="0.9"/>
        <rect x="485" y="92" width="105" height="12" rx="4" fill="#a7f3d0"/>
        <rect x="310" y="92" width="280" height="12" rx="6" fill="none" stroke="#475569" stroke-width="1.1"/>
        <line x1="450" y1="88" x2="450" y2="108" stroke="#1d4ed8" stroke-width="1.6"/>
        <line x1="382" y1="87" x2="382" y2="109" stroke="#047857" stroke-width="2.2"/>
        <line x1="548" y1="87" x2="548" y2="109" stroke="#be123c" stroke-width="2.2"/>
        <circle cx="515" cy="98" r="6" fill="#047857" stroke="#fff" stroke-width="1.8"/>
        <!-- Lamps -->
        <rect x="310" y="122" width="42" height="20" rx="5" fill="#ecfdf5" stroke="#6ee7b7"/><text x="331" y="135.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#047857">BBM</text>
        <rect x="358" y="122" width="34" height="20" rx="5" fill="#ecfdf5" stroke="#6ee7b7"/><text x="375" y="135.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#047857">SM</text>
        <rect x="398" y="122" width="38" height="20" rx="5" fill="#ecfdf5" stroke="#6ee7b7"/><text x="417" y="135.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#047857">SMI</text>
        <rect x="442" y="122" width="40" height="20" rx="5" fill="#ecfdf5" stroke="#6ee7b7"/><text x="462" y="135.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#047857">CRS</text>
        <rect x="488" y="122" width="56" height="20" rx="5" fill="#fffbeb" stroke="#fcd34d"/><text x="516" y="135.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#b45309">RSI 61.2</text>
        <!-- Bottom meta -->
        <text x="310" y="164" font-size="11.2" font-weight="700" fill="#64748b">+1.82σ · Box 0.7%</text>
        <text x="590" y="164" text-anchor="end" font-size="11.2" font-weight="800" fill="#0f172a">R:R 2.1x · 92</text>

        <!-- Callout lines LEFT -->
        <line x1="210" y1="45" x2="290" y2="45" stroke="#0284c7" stroke-width="1.3"/>
        <text x="204" y="42" text-anchor="end" font-size="10.2" font-weight="900" fill="#0f172a">Symbol (hover for chart!)</text>
        <text x="204" y="55" text-anchor="end" font-size="9.2" fill="#64748b">Dbl-click: Workbench · Tap: Preview</text>

        <line x1="210" y1="98" x2="310" y2="98" stroke="#7c3aed" stroke-width="1.3"/>
        <text x="204" y="95" text-anchor="end" font-size="10.2" font-weight="900" fill="#0f172a">Live BBM Track</text>
        <text x="204" y="108" text-anchor="end" font-size="9.2" fill="#64748b">Green tick=MSL · Red tick=MSH</text>

        <line x1="210" y1="132" x2="310" y2="132" stroke="#059669" stroke-width="1.3"/>
        <text x="204" y="129" text-anchor="end" font-size="10.2" font-weight="900" fill="#0f172a">4 Confluence Lamps</text>
        <text x="204" y="142" text-anchor="end" font-size="9.2" fill="#64748b">Green=Bull · Red=Bear · Gray=Flat</text>

        <!-- Callout lines RIGHT -->
        <line x1="590" y1="45" x2="680" y2="45" stroke="#059669" stroke-width="1.3"/>
        <text x="686" y="42" font-size="10.2" font-weight="900" fill="#0f172a">Setup / Regime Tag</text>
        <text x="686" y="55" font-size="9.2" fill="#64748b">SQZ-IGN, BOS-IGN, COIL, CLIMAX</text>

        <line x1="590" y1="98" x2="680" y2="98" stroke="#059669" stroke-width="1.3"/>
        <text x="686" y="95" font-size="10.2" font-weight="900" fill="#0f172a">Price Dot in σ Space</text>
        <text x="686" y="108" font-size="9.2" fill="#64748b">Relative to Basis (blue line)</text>

        <line x1="590" y1="160" x2="680" y2="160" stroke="#0284c7" stroke-width="1.3"/>
        <text x="686" y="157" font-size="10.2" font-weight="900" fill="#0f172a">R:R Ratio &amp; Score (0–100)</text>
        <text x="686" y="170" font-size="9.2" fill="#64748b">Reward to Outer BB ÷ Risk to Basis</text>
      </svg>
      <div class="diag-cap">Diagram 5 — Anatomy of every Signal Desk Trading Card. All 4 lamps green = <b>full institutional bullish alignment</b>!</div>
    </div>
  </div>

  <!-- SECTION 8: 2-BB TRACK DECODER -->
  <div class="sec" id="s-track">
    <div class="sec-h"><h2><span class="num">8</span> Reading the BBM Track (4 Real-World Patterns)</h2><span class="sec-tag">Dual-Band Matrix</span></div>
    <div class="g2">
      <div class="box em">
        <b>① Clean Long Momentum (BUY ZONE)</b>
        <svg viewBox="0 0 260 28" style="width:100%;margin:6px 0;"><rect x="18" y="8" width="84" height="12" rx="4" fill="#fecdd3"/><rect x="102" y="8" width="56" height="12" fill="#ddd6fe" stroke="#7c3aed" stroke-width="0.9"/><rect x="158" y="8" width="84" height="12" rx="4" fill="#a7f3d0"/><rect x="18" y="8" width="224" height="12" rx="6" fill="none" stroke="#475569" stroke-width="1.1"/><line x1="130" y1="4" x2="130" y2="24" stroke="#1d4ed8" stroke-width="1.6"/><line x1="88" y1="3" x2="88" y2="25" stroke="#047857" stroke-width="2.1"/><line x1="224" y1="3" x2="224" y2="25" stroke="#be123c" stroke-width="2.1"/><circle cx="182" cy="14" r="5.5" fill="#047857" stroke="#fff" stroke-width="1.6"/></svg>
        Dot is above <code>+0.7σ</code> (past purple coil) with plenty of room before the red <code>MSH</code> ceiling &amp; <code>+2.5σ</code> Outer BB.
      </div>
      <div class="box vi">
        <b>② Coiled Spring (WATCHLIST)</b>
        <svg viewBox="0 0 260 28" style="width:100%;margin:6px 0;"><rect x="18" y="8" width="84" height="12" rx="4" fill="#fecdd3"/><rect x="102" y="8" width="56" height="12" fill="#ddd6fe" stroke="#7c3aed" stroke-width="0.9"/><rect x="158" y="8" width="84" height="12" rx="4" fill="#a7f3d0"/><rect x="18" y="8" width="224" height="12" rx="6" fill="none" stroke="#475569" stroke-width="1.1"/><line x1="130" y1="4" x2="130" y2="24" stroke="#1d4ed8" stroke-width="1.6"/><line x1="108" y1="3" x2="108" y2="25" stroke="#047857" stroke-width="2.1"/><line x1="152" y1="3" x2="152" y2="25" stroke="#be123c" stroke-width="2.1"/><circle cx="132" cy="14" r="5.5" fill="#475569" stroke="#fff" stroke-width="1.6"/></svg>
        Green <code>MSL</code> and red <code>MSH</code> are squeezed tight around Basis inside <code>±0.7σ</code>. Set alerts on both sides!
      </div>
      <div class="box ro">
        <b>③ Clean Short Breakdown (SELL / PE ZONE)</b>
        <svg viewBox="0 0 260 28" style="width:100%;margin:6px 0;"><rect x="18" y="8" width="84" height="12" rx="4" fill="#fecdd3"/><rect x="102" y="8" width="56" height="12" fill="#ddd6fe" stroke="#7c3aed" stroke-width="0.9"/><rect x="158" y="8" width="84" height="12" rx="4" fill="#a7f3d0"/><rect x="18" y="8" width="224" height="12" rx="6" fill="none" stroke="#475569" stroke-width="1.1"/><line x1="130" y1="4" x2="130" y2="24" stroke="#1d4ed8" stroke-width="1.6"/><line x1="36" y1="3" x2="36" y2="25" stroke="#047857" stroke-width="2.1"/><line x1="175" y1="3" x2="175" y2="25" stroke="#be123c" stroke-width="2.1"/><circle cx="80" cy="14" r="5.5" fill="#be123c" stroke="#fff" stroke-width="1.6"/></svg>
        Dot dropped below <code>−0.7σ</code> with wide room down toward <code>−2.5σ</code> Outer Lower BB and green <code>MSL</code> floor.
      </div>
      <div class="box am">
        <b>④ Climax / Overextended (EXT! CAUTION)</b>
        <svg viewBox="0 0 260 28" style="width:100%;margin:6px 0;"><rect x="4" y="8" width="20" height="12" rx="3" fill="#fef3c7"/><rect x="230" y="8" width="26" height="12" rx="3" fill="#fef3c7"/><rect x="24" y="8" width="74" height="12" rx="4" fill="#fecdd3"/><rect x="98" y="8" width="54" height="12" fill="#ddd6fe" stroke="#7c3aed" stroke-width="0.9"/><rect x="152" y="8" width="78" height="12" rx="4" fill="#a7f3d0"/><rect x="24" y="8" width="206" height="12" rx="6" fill="none" stroke="#475569" stroke-width="1.1"/><line x1="125" y1="4" x2="125" y2="24" stroke="#1d4ed8" stroke-width="1.6"/><circle cx="246" cy="14" r="5.5" fill="#d97706" stroke="#fff" stroke-width="1.6"/></svg>
        Dot is outside the entire blue Outer BB (<code>&gt; +2.5σ</code>). High snap-back probability — trail profits, avoid fresh buys!
      </div>
    </div>
  </div>

  <!-- SECTION 9: COIL LAB QUADRANT -->
  <div class="sec" id="s-coil">
    <div class="sec-h"><h2><span class="num">9</span> Coil &amp; Structure Lab — Quadrant Map Guide</h2><span class="sec-tag">Pre-Breakout Radar</span></div>
    <div class="diag">
      <svg viewBox="0 0 920 205">
        <rect x="30" y="16" width="420" height="80" rx="8" fill="#faf5ff" stroke="#ddd6fe"/>
        <rect x="466" y="16" width="420" height="80" rx="8" fill="#ecfdf5" stroke="#a7f3d0"/>
        <rect x="30" y="106" width="420" height="80" rx="8" fill="#fff1f2" stroke="#fecdd3"/>
        <rect x="466" y="106" width="420" height="80" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>

        <text x="240" y="46" text-anchor="middle" font-size="12" font-weight="900" fill="#6d28d9">TOP-LEFT: SQUEEZED NEAR MSL FLOOR</text>
        <text x="240" y="65" text-anchor="middle" font-size="10.5" fill="#475569">BB Width ≤ 30%ile &amp; Price near 0% (MSL)</text>
        <text x="240" y="82" text-anchor="middle" font-size="9.8" font-weight="800" fill="#be123c">Watch for breakdown below MSL (PE / Short)</text>

        <text x="676" y="46" text-anchor="middle" font-size="12" font-weight="900" fill="#047857">TOP-RIGHT: SQUEEZED NEAR MSH CEILING</text>
        <text x="676" y="65" text-anchor="middle" font-size="10.5" fill="#475569">BB Width ≤ 30%ile &amp; Price near 100% (MSH)</text>
        <text x="676" y="82" text-anchor="middle" font-size="9.8" font-weight="800" fill="#047857">Watch for breakout above MSH (CE / Long)</text>

        <text x="240" y="136" text-anchor="middle" font-size="12" font-weight="900" fill="#be123c">BOTTOM-LEFT: EXPANDED BEAR WAVE</text>
        <text x="240" y="155" text-anchor="middle" font-size="10.5" fill="#475569">Volatility already expanded · Price low in box</text>
        <text x="240" y="172" text-anchor="middle" font-size="9.8" font-weight="800" fill="#64748b">Trail shorts; don't chase fresh entries</text>

        <text x="676" y="136" text-anchor="middle" font-size="12" font-weight="900" fill="#0369a1">BOTTOM-RIGHT: EXPANDED BULL WAVE</text>
        <text x="676" y="155" text-anchor="middle" font-size="10.5" fill="#475569">Volatility already expanded · Price high in box</text>
        <text x="676" y="172" text-anchor="middle" font-size="9.8" font-weight="800" fill="#64748b">Trail longs toward Outer Upper BB</text>
      </svg>
    </div>
  </div>

  <!-- SECTION 10: 100-POINT CONVICTION SCORE -->
  <div class="sec" id="s-score">
    <div class="sec-h"><h2><span class="num">10</span> Conviction Score Breakdown (0 – 100 Points)</h2><span class="sec-tag">Scoring Engine</span></div>
    <p class="lead">The engine scores <b>both Bull and Bear sides independently</b> and displays the winning side along with its exact trade bias (<code>LONG ▲</code> or <code>SHORT ▼</code>).</p>
    <div class="diag">
      <svg viewBox="0 0 920 206">
        <!-- Stacked bar -->
        <rect x="24" y="16" width="261" height="28" rx="4" fill="#0284c7"/><text x="154" y="34" text-anchor="middle" font-size="10.5" font-weight="900" fill="#fff">BBM · 30</text>
        <rect x="287" y="16" width="200" height="28" rx="4" fill="#7c3aed"/><text x="387" y="34" text-anchor="middle" font-size="10.5" font-weight="900" fill="#fff">Dual SMI · 23</text>
        <rect x="489" y="16" width="148" height="28" rx="4" fill="#059669"/><text x="563" y="34" text-anchor="middle" font-size="10.5" font-weight="900" fill="#fff">SM · 17</text>
        <rect x="639" y="16" width="104" height="28" rx="4" fill="#0f172a"/><text x="691" y="34" text-anchor="middle" font-size="10.5" font-weight="900" fill="#fff">CRS · 12</text>
        <rect x="745" y="16" width="87" height="28" rx="4" fill="#e11d48"/><text x="788" y="34" text-anchor="middle" font-size="10" font-weight="900" fill="#fff">BOS · 10</text>
        <rect x="834" y="16" width="66" height="28" rx="4" fill="#d97706"/><text x="867" y="34" text-anchor="middle" font-size="10" font-weight="900" fill="#fff">RSI · 8</text>

        <!-- Detail rows -->
        <text x="28" y="72" font-size="11.2" font-weight="800" fill="#0284c7">■ BB Momentum (30 pts)</text>
        <text x="240" y="72" font-size="11" fill="#475569">Up/Dn Momentum inside ±2.5σ (+22; EXT +11) · Aligned side of Basis SMA (+8)</text>
        <text x="28" y="94" font-size="11.2" font-weight="800" fill="#7c3aed">■ Dual Stoch MI (23 pts)</text>
        <text x="240" y="94" font-size="11" fill="#475569">Fast (21,3,3) aligned (+11) · Smooth (55,21,21) aligned (+8) · Fast &gt; 0 / &lt; 0 (+4)</text>
        <text x="28" y="116" font-size="11.2" font-weight="800" fill="#059669">■ Strength Meter (17 pts)</text>
        <text x="240" y="116" font-size="11" fill="#475569">SM Strength above/below Meter EMA(21) in bias direction (+17)</text>
        <text x="28" y="138" font-size="11.2" font-weight="800" fill="#0f172a">■ CRS vs NIFTY(50) (12 pts)</text>
        <text x="240" y="138" font-size="11" fill="#475569">CRS &gt; SMA(50) (+9) · 3-bar rising/falling slope aligned (+3)</text>
        <text x="28" y="160" font-size="11.2" font-weight="800" fill="#e11d48">■ Structure / BO (10 pts)</text>
        <text x="240" y="160" font-size="11" fill="#475569">Fresh MSH/MSL BOS (+10) OR Previous Day/Week/Month PH/PL Breakout (+6)</text>
        <text x="28" y="182" font-size="11.2" font-weight="800" fill="#d97706">■ RSI(21) (8 pts) &amp; Guard</text>
        <text x="240" y="182" font-size="11" fill="#475569">Sweet spot 55–65 bull / 35–45 bear (+8; else &gt;50 / &lt;50 +4) · <tspan fill="#be123c" font-weight="800">EXT (|Z| &gt; 2.5σ): −12 pts</tspan></text>
      </svg>
    </div>
  </div>

  <!-- SECTION 11: EVERY TAB EXPLAINED -->
  <div class="sec" id="s-tabs">
    <div class="sec-h"><h2><span class="num">11</span> What Each Tab Does</h2><span class="sec-tag">Site Map</span></div>
    <div class="g3">
      <div class="box em"><b>🧭 Signal Desk</b>Your visual home base. Regime Funnel bar + 4-Lane Kanban Board. <b>Hover / tap</b> for a 4-Pane Chart; <b>double-click</b> for Workbench; <b>right-click</b> for TradingView &amp; Copy.</div>
      <div class="box"><b>⚡ Dual-Band Matrix</b>Full-universe table with spatial BBM tracks, 9 full-width filter pills, Dual SMI columns, CSV export, and <b>hover charts on every row</b>.</div>
      <div class="box vi"><b>🎯 Coil &amp; Structure Lab</b>Scatter map highlighting ultra-tight <code>MSH ↔ MSL</code> squeeze boxes + hoverable Trigger Watchlist sorted by tightest <code>Box%</code>.</div>
      <div class="box"><b>🔬 Chart Workbench</b>Full-width crisp 4-Pane SVG terminal + <b>Trade Blueprint</b> (Trigger / Basis Stop / Outer Target / R:R) + full Indicator Stack checklist.</div>
      <div class="box am"><b>📊 Options Deck</b>Pairs all 230 F&amp;O Spot stocks with Near/Next month ATM <code>CE</code> &amp; <code>PE</code> contracts. Flags <b>DOUBLE CONFIRMED</b> trades!</div>
      <div class="box"><b>⚙️ Left Sidebar (»)</b>Broker login (Upstox/Definedge/AliceBlue), <code>NSE.json</code> updater, CM/FO Bhavcopy fetcher/uploader, and BB/RSI/Strike/Lot tuning.</div>
    </div>
  </div>

  <!-- SECTION 12: COMPLETE GLOSSARY -->
  <div class="sec" id="s-gloss">
    <div class="sec-h"><h2><span class="num">12</span> Complete A–Z Glossary (Every Name &amp; Term Explained)</h2><span class="sec-tag">Reference</span></div>
    <input class="gl-search" id="gl-q" type="text" placeholder="🔍 Search any term e.g. BOS, SMI, Coil, Box, DOUBLE...">
    <table id="gl-tbl">
      <thead><tr><th>Name / Tag</th><th>Where Shown</th><th>Meaning &amp; How to Use It</th></tr></thead>
      <tbody>
        <tr><td><code>BBM (BB Momentum)</code></td><td>Title, Cards, Workbench</td><td><b>BB Momentum:</b> Price above <code>+0.7σ</code> = Up Momentum, below <code>−0.7σ</code> = Down Momentum, inside = No Momentum.</td></tr>
        <tr><td><span class="pill pg">SQZ-IGN ▲/▼</span></td><td>Signal Desk, Matrix</td><td><b>Squeeze Ignition:</b> Tight BB squeeze releasing outside <code>±0.7σ</code> Inner BB with momentum. Highest R:R launch setup!</td></tr>
        <tr><td><span class="pill pg">BOS-IGN ▲/▼</span></td><td>Signal Desk, Matrix</td><td><b>Break of Structure Ignition:</b> Fresh close through active <code>MSH</code> (bull) or <code>MSL</code> (bear) paired with BB Momentum exit.</td></tr>
        <tr><td><span class="pill pb">UP / DN WAVE</span></td><td>Signal Desk, Matrix</td><td>Clean trend wave operating inside the <code>±0.7σ .. ±2.5σ</code> sweet spot.</td></tr>
        <tr><td><span class="pill pv">SQUEEZE COIL</span></td><td>Signal Desk, Coil Lab</td><td>Price trapped inside <code>±0.7σ</code> with tight BB Width percentile (≤25%) or tight <code>Box% &lt; 2.2%</code>. Prepare breakout alerts.</td></tr>
        <tr><td><span class="pill pv">RANGE COIL</span></td><td>Signal Desk, Matrix</td><td>No Momentum inside <code>±0.7σ</code> with wider range. Skip until it tightens or breaks out.</td></tr>
        <tr><td><span class="pill pa">CLIMAX ▲/▼</span></td><td>Signal Desk, Matrix</td><td>Price closed beyond Outer BB (<code>|Z| &gt; 2.5σ</code>). Applies <code>−12</code> pt exhaustion penalty — avoid chasing!</td></tr>
        <tr><td><code>Z-σ (Z-Score)</code></td><td>Cards, Matrix, Workbench</td><td>Exact distance of Close from Basis <code>SMA(21)</code> in standard deviations (<code>(Close − Basis) ÷ stdev</code>).</td></tr>
        <tr><td><code>Box Tight%</code></td><td>Cards, Matrix, Coil Lab</td><td><code>(MSH − MSL) ÷ LTP × 100</code>. Under <code>1.5%</code> on intraday = tightly coiled spring!</td></tr>
        <tr><td><code>BB%ile</code></td><td>Coil Lab, Workbench</td><td>Percentile rank of current BB Width over the last 60 bars. <code>0–25%</code> = extreme compression (squeeze).</td></tr>
        <tr><td><code>SM / Strength Meter</code></td><td>Cards, Matrix, Pane 2</td><td><code>RSI(EMA(Close,14), 14)</code> vs <code>EMA(SM, 21)</code>. Green ▲ = bullish crossover/lead.</td></tr>
        <tr><td><code>SMI-F(21)</code></td><td>Matrix, Workbench</td><td>Fast Stochastic Momentum Index <code>(21, 3, 3)</code>. Sharp entry-timing oscillator (<code>+40 / 0 / −40</code>).</td></tr>
        <tr><td><code>SMI-S(55)</code></td><td>Matrix, Workbench</td><td>Smooth Stochastic Momentum Index <code>(55, 21, 21)</code>. Big-picture swing wave filter.</td></tr>
        <tr><td><span class="pill pb">SMI+ ▲ / ▼</span></td><td>Matrix Filter Pills</td><td><b>Dual Aligned:</b> BOTH Fast <code>(21,3,3)</code> AND Smooth <code>(55,21,21)</code> agree in the same direction!</td></tr>
        <tr><td><code>RSI21 ★</code></td><td>Cards, Matrix, Pane 2</td><td>Wilder's <code>RSI(21)</code>. The star <code>★</code> highlights the sweet spot (<code>55–65</code> bull or <code>35–45</code> bear).</td></tr>
        <tr><td><code>CRS50%</code></td><td>Cards, Matrix, Pane 4</td><td><code>%</code> spread of <code>Close / NIFTY</code> vs its <code>SMA(50)</code>. Positive <code>↑</code> = true market leader!</td></tr>
        <tr><td><code>Trigger / Stop / Target</code></td><td>Workbench, Hover Popup</td><td><b>Trigger:</b> Active MSH/MSL or Inner BB. <b>Stop:</b> Basis SMA(21). <b>Target:</b> Outer BB (<code>±2.5σ</code>).</td></tr>
        <tr><td><code>R:R Ratio</code></td><td>Cards, Matrix, Workbench</td><td><code>|Target − LTP| ÷ |LTP − Stop|</code>. Prefer setups ≥ <code>1.5x</code> before entering.</td></tr>
        <tr><td><code>PH / PL / P50 / PO / PC</code></td><td>Workbench, Engine</td><td>Previous period (<code>PD</code>/<code>PW</code>/<code>PM</code>) High, Low, 50% Midpoint, Open, and Close.</td></tr>
        <tr><td><span class="pill pg">DOUBLE</span> / <code>BUY CE/PE</code></td><td>Options Deck</td><td><b>DOUBLE CONFIRMED:</b> Both F&amp;O Spot AND its ATM Option (CE for longs, PE for shorts) confirm BB Momentum simultaneously!</td></tr>
        <tr><td><code>Min Strike / Max Lot</code></td><td>Left Sidebar (»)</td><td>Filters Option contracts to liquid preferred strikes &amp; manageable lot sizes (<code>0 = Off</code>).</td></tr>
      </tbody>
    </table>
  </div>

  <!-- SECTION 13: DAILY PLAYBOOK -->
  <div class="sec" id="s-play">
    <div class="sec-h"><h2><span class="num">13</span> Daily Intraday &amp; Options Playbook</h2><span class="sec-tag">Checklist</span></div>
    <div class="g2">
      <div class="box em">
        <b>🌅 Morning Prep (9:00 – 9:15 AM)</b>
        1. Open <code>»</code> sidebar → log in to broker &amp; click <b>Update NSE.json</b>.<br>
        2. Fetch latest <b>FO</b> &amp; <b>CM</b> Bhavcopy (or upload CSV/ZIP).<br>
        3. Check <b>Coil &amp; Structure Lab</b> for top-tight <code>Box%</code> stocks right at <code>MSL</code> or <code>MSH</code> triggers.
      </div>
      <div class="box">
        <b>⚡ Live Execution (9:20 AM – 3:15 PM)</b>
        1. Start on <b>Signal Desk</b> → scan the <b>🚀 Ignition</b> lane first.<br>
        2. Hover every candidate to verify <b>4-Pane alignment</b>: exiting <code>±0.7σ</code>, <code>SM ▲</code>, <code>Dual SMI</code> turning together, <code>CRS &gt; SMA50</code>.<br>
        3. Open <b>Chart Workbench</b> → check <code>R:R ≥ 1.5x</code>.<br>
        4. For options, confirm <b>DOUBLE</b> on <b>Options Deck</b> before buying ATM <code>CE</code> / <code>PE</code>!
      </div>
    </div>
    <div class="callout warn"><b>⚠️ Golden Risk Rule:</b> Never chase stocks sitting in the <b>⚠️ EXTREME (<code>|Z| &gt; 2.5σ</code>)</b> lane! Wait for a pullback to Basis <code>SMA(21)</code> or rotate into a fresh <b>🚀 IGNITION</b> card instead.</div>
  </div>

  <!-- FOOTER NAVIGATION -->
  <div class="foot-nav">
    <div class="nav-group">
      <button type="button" class="nav-btn" id="foot-back">← Back</button>
      <button type="button" class="nav-btn" id="foot-fwd">Forward →</button>
    </div>
    <div class="nav-group">
      <button type="button" class="nav-btn primary" id="foot-prev">‹ Prev Section</button>
      <button type="button" class="nav-btn primary" id="foot-next">Next Section ›</button>
    </div>
    <button type="button" class="nav-btn" id="foot-top">↑ Back to Top</button>
  </div>

<script>
// Live glossary search
const gq = document.getElementById("gl-q");
if (gq) {
  gq.addEventListener("input", () => {
    const q = gq.value.trim().toLowerCase();
    document.querySelectorAll("#gl-tbl tbody tr").forEach(tr => {
      tr.style.display = (!q || tr.textContent.toLowerCase().includes(q)) ? "" : "none";
    });
  });
}

// RibbonFilter-style history Back/Forward, Prev/Next, Jump dropdown, Scroll sync & Keyboard shortcuts
(function () {
  var sections = Array.from(document.querySelectorAll(".sec[id]"));
  if (!sections.length) return;
  var ids = sections.map(function (s) { return s.id; });
  var tocLinks = Array.from(document.querySelectorAll('.toc a[href^="#"]'));
  var jumpSel = document.getElementById("jump-sel");
  var posBadge = document.getElementById("sec-pos");

  var btnBack = document.getElementById("btn-back");
  var btnFwd = document.getElementById("btn-fwd");
  var btnPrev = document.getElementById("btn-prev");
  var btnNext = document.getElementById("btn-next");
  var btnTop = document.getElementById("btn-top");
  var footBack = document.getElementById("foot-back");
  var footFwd = document.getElementById("foot-fwd");
  var footPrev = document.getElementById("foot-prev");
  var footNext = document.getElementById("foot-next");
  var footTop = document.getElementById("foot-top");

  var historyStack = [ids[0]];
  var histIdx = 0;
  var currentId = ids[0];
  var lockScrollSync = false;
  var lockTimer = null;
  var flashTimer = null;

  function updateUI() {
    var idx = Math.max(0, ids.indexOf(currentId));
    var canBack = histIdx > 0;
    var canFwd = histIdx < historyStack.length - 1;
    var canPrev = idx > 0;
    var canNext = idx < ids.length - 1;

    btnBack.disabled = footBack.disabled = !canBack;
    btnFwd.disabled = footFwd.disabled = !canFwd;
    btnPrev.disabled = footPrev.disabled = !canPrev;
    btnNext.disabled = footNext.disabled = !canNext;

    if (jumpSel && jumpSel.value !== currentId) jumpSel.value = currentId;
    if (posBadge) posBadge.textContent = (idx + 1) + " / " + ids.length;
    tocLinks.forEach(function (a) {
      a.classList.toggle("active", (a.getAttribute("href") || "").slice(1) === currentId);
    });
  }

  function flashSection(el) {
    sections.forEach(function (s) { s.classList.remove("flash"); });
    if (!el) return;
    el.classList.add("flash");
    clearTimeout(flashTimer);
    flashTimer = setTimeout(function () { el.classList.remove("flash"); }, 900);
  }

  function goToSection(id, pushHistory, doFlash) {
    var el = document.getElementById(id);
    if (!el) return;
    if (pushHistory && historyStack[histIdx] !== id) {
      historyStack = historyStack.slice(0, histIdx + 1);
      historyStack.push(id);
      histIdx = historyStack.length - 1;
    }
    currentId = id;
    lockScrollSync = true;
    clearTimeout(lockTimer);
    updateUI();
    var navEl = document.querySelector(".nav-bar");
    var navH = navEl ? navEl.offsetHeight : 48;
    var targetY = Math.max(0, el.getBoundingClientRect().top + window.scrollY - navH - 10);
    window.scrollTo({ top: targetY, behavior: "smooth" });
    if (doFlash) flashSection(el);
    lockTimer = setTimeout(function () { lockScrollSync = false; }, 850);
  }

  function goBack() { if (histIdx > 0) { histIdx -= 1; goToSection(historyStack[histIdx], false, true); } }
  function goForward() { if (histIdx < historyStack.length - 1) { histIdx += 1; goToSection(historyStack[histIdx], false, true); } }
  function goPrev() { var i = ids.indexOf(currentId); if (i > 0) goToSection(ids[i - 1], true, true); }
  function goNext() { var i = ids.indexOf(currentId); if (i < ids.length - 1) goToSection(ids[i + 1], true, true); }
  function goTop() {
    lockScrollSync = true;
    clearTimeout(lockTimer);
    if (historyStack[histIdx] !== ids[0]) {
      historyStack = historyStack.slice(0, histIdx + 1);
      historyStack.push(ids[0]);
      histIdx = historyStack.length - 1;
    }
    currentId = ids[0];
    updateUI();
    window.scrollTo({ top: 0, behavior: "smooth" });
    lockTimer = setTimeout(function () { lockScrollSync = false; }, 850);
  }

  btnBack.addEventListener("click", goBack); footBack.addEventListener("click", goBack);
  btnFwd.addEventListener("click", goForward); footFwd.addEventListener("click", goForward);
  btnPrev.addEventListener("click", goPrev); footPrev.addEventListener("click", goPrev);
  btnNext.addEventListener("click", goNext); footNext.addEventListener("click", goNext);
  btnTop.addEventListener("click", goTop); footTop.addEventListener("click", goTop);
  if (jumpSel) jumpSel.addEventListener("change", function () { goToSection(jumpSel.value, true, true); });

  tocLinks.forEach(function (a) {
    a.addEventListener("click", function (ev) {
      var id = (a.getAttribute("href") || "").slice(1);
      if (id && document.getElementById(id)) { ev.preventDefault(); goToSection(id, true, true); }
    });
  });

  var tick = null;
  window.addEventListener("scroll", function () {
    if (lockScrollSync || tick) return;
    tick = setTimeout(function () {
      tick = null;
      var bestId = ids[0];
      var navEl = document.querySelector(".nav-bar");
      var offset = (navEl ? navEl.offsetHeight : 48) + 68;
      for (var i = 0; i < sections.length; i++) {
        if (sections[i].getBoundingClientRect().top <= offset) bestId = sections[i].id;
      }
      if (bestId !== currentId) { currentId = bestId; updateUI(); }
    }, 80);
  }, { passive: true });

  window.addEventListener("keydown", function (ev) {
    var tag = (ev.target && ev.target.tagName) ? ev.target.tagName.toLowerCase() : "";
    if (tag === "input" || tag === "textarea" || tag === "select") return;
    if (ev.altKey && ev.key === "ArrowLeft") { ev.preventDefault(); goBack(); }
    else if (ev.altKey && ev.key === "ArrowRight") { ev.preventDefault(); goForward(); }
    else if (ev.key === "[") { ev.preventDefault(); goPrev(); }
    else if (ev.key === "]") { ev.preventDefault(); goNext(); }
    else if (ev.key === "Home") { ev.preventDefault(); goTop(); }
  });

  updateUI();
})();
</script>
</body>
</html>"""
    components.html(html, height=740, scrolling=True)
