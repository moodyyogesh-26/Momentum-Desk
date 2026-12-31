"""MomentumDesk — Light-Mode Dual-BB × MSH/MSL × Dual-SMI × CRS Terminal.

Original trading-desk architecture designed around:
  - BB Momentum (Outer ±2.5σ / Inner ±0.7σ + Basis MA)
  - MSH / MSL Market Structure (Coil Box Tightness, BOS, Trigger/Stop/Target R:R)
  - Strength Meter (SM) + RSI(21) sweet spot
  - Dual Stoch MI: Fast (21,3,3) & Smooth (55,21,21)
  - CRS (NIFTY, 50) relative strength spread

Reuses broker_api.py & nse_data.py solely for broker auth, NSE.json, Bhavcopy & candles.
"""

from __future__ import annotations

import html as html_lib
import json
import math
import os
from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from bbm_engine import (
    BB_LEN,
    BB_MULT_INNER,
    BB_MULT_OUTER,
    IST,
    LANE_ORDER,
    MA_TYPES,
    PERIOD_OPTIONS,
    RSI21_SWEET_HIGH,
    RSI21_SWEET_LOW,
    SCAN_TF_OPTIONS,
    SMI_FAST,
    SMI_PROFILES,
    SMI_SMOOTH,
    SORT_OPTIONS,
    STOCK_GROUPS,
    _ts_to_epoch_ns,
    analyze_symbol_from_candles,
    analyze_symbol_from_ohlc,
    build_workbench_chart_data,
    sort_scanner_df,
)
from broker_api import (
    fetch_candles_batch,
    fetch_intraday_update_batch,
    fetch_ltp,
    get_aliceblue_login_url,
    login_aliceblue_get_session,
    login_definedge_step1,
    login_definedge_step2,
)
from manual import render_user_manual
from nse_data import (
    FILES,
    download_nse_json,
    ensure_fresh_nse_json,
    extract_cm_ohlc_from_bhavcopy,
    fetch_nse_bhavcopy_range,
    fetch_single_nse_bhavcopy,
    get_ist_now,
    load_api_creds,
    load_ltp_cache,
    load_meta,
    load_nse_instruments,
    process_fo_bhavcopy,
    process_uploaded_files,
    resolve_benchmark_instrument,
    resolve_index_instruments,
    resolve_stock_instruments,
    save_api_creds,
    save_ltp_cache,
    save_meta,
)

# Crisp Light Terminal Favicon
DECK_ICON_SVG = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E"
    "%3Crect width='40' height='40' rx='9' fill='%23ffffff' stroke='%23cbd5e1' stroke-width='2'/%3E"
    "%3Crect x='5' y='11' width='30' height='18' rx='9' fill='%23e0f2fe' stroke='%230284c7' stroke-width='1.8'/%3E"
    "%3Crect x='11' y='15' width='18' height='10' rx='5' fill='%23d1fae5' stroke='%23059669' stroke-width='1.4'/%3E"
    "%3Ccircle cx='28' cy='20' r='3.5' fill='%230284c7'/%3E"
    "%3C/svg%3E"
)

st.set_page_config(
    page_title="Momentum Desk",
    page_icon=DECK_ICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =====================================================================
# CRISP DAYLIGHT INSTITUTIONAL TERMINAL CSS
# =====================================================================
def _inject_obsidian_css() -> None:
    st.markdown(
        """
<style>
    :root {
        --bg: #f6f8fc;
        --panel: #ffffff;
        --panel2: #f1f5f9;
        --line: #e2e8f0;
        --line2: #cbd5e1;
        --txt: #0f172a;
        --muted: #64748b;
        --em: #059669;
        --rose: #e11d48;
        --cyan: #0284c7;
        --vio: #7c3aed;
        --amb: #d97706;
        --blue: #2563eb;
    }
    html, body, [data-testid="stAppViewContainer"], .main {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%) !important;
        color: var(--txt) !important;
    }
    [data-testid="stHeader"] {
        background: rgba(248, 250, 252, 0.90) !important;
        backdrop-filter: blur(10px) !important;
        border-bottom: 1px solid #e2e8f0 !important;
    }
    [data-testid="stSidebar"] {
        background: #ffffff !important;
        border-right: 1px solid #e2e8f0 !important;
    }
    .block-container {
        padding: 3.1rem 1.25rem 1.6rem 1.25rem !important;
        max-width: 100% !important;
    }
    div[data-testid="stButton"] > button,
    div[data-testid="stDownloadButton"] > button {
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
        font-size: 0.80rem !important;
        white-space: nowrap !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
        transition: border-color 0.15s, background 0.15s !important;
    }
    div[data-testid="stButton"] > button:hover,
    div[data-testid="stDownloadButton"] > button:hover {
        border-color: #0284c7 !important;
        background: #f0f9ff !important;
        color: #0369a1 !important;
    }
    button[data-baseweb="tab"] {
        color: #475569 !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        padding: 0.48rem 1.0rem !important;
        border-radius: 8px 8px 0 0 !important;
        white-space: nowrap !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #0284c7 !important;
        background: #eff6ff !important;
    }
    [data-baseweb="tab-highlight"] {
        background: linear-gradient(90deg, #059669, #0284c7) !important;
        height: 2.5px !important;
    }
    [data-baseweb="tab-border"] { background: #e2e8f0 !important; }
    label, [data-testid="stWidgetLabel"] p { color: #475569 !important; font-size: 0.74rem !important; font-weight: 700 !important; }
    [data-testid="stCaptionContainer"] { color: #64748b !important; }

    /* Command bar */
    .dk-brand {
        display: flex; align-items: center; gap: 10px; padding: 2px 0;
    }
    .dk-logo {
        width: 34px; height: 34px; border-radius: 9px;
        background: linear-gradient(135deg, #e0f2fe, #d1fae5);
        border: 1px solid #bae6fd;
        display: flex; align-items: center; justify-content: center;
        flex-shrink: 0;
        box-shadow: 0 2px 8px rgba(2, 132, 199, 0.12);
    }
    .dk-title {
        font-size: 1.08rem; font-weight: 900; letter-spacing: 0.03em;
        color: #0f172a; line-height: 1.05;
    }
    .dk-title span { color: #0284c7; }
    .dk-sub { font-size: 0.65rem; color: #64748b; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; margin-top: 2px; }

    .dk-pill {
        display: inline-flex; align-items: center; gap: 5px;
        padding: 3.5px 10px; border-radius: 999px;
        font-size: 0.70rem; font-weight: 800; letter-spacing: 0.02em;
        border: 1px solid #cbd5e1; background: #ffffff; color: #334155;
        white-space: nowrap;
    }
    .dk-pill-live { background: #ecfdf5; border-color: #6ee7b7; color: #047857; }
    .dk-pill-demo { background: #fffbeb; border-color: #fcd34d; color: #b45309; }
    .dk-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }

    /* Regime Funnel Bar */
    .dk-funnel-wrap {
        background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px;
        padding: 11px 15px; margin: 0.25rem 0 0.75rem 0;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }
    .dk-funnel-hdr {
        display: flex; justify-content: space-between; align-items: center;
        font-size: 0.71rem; font-weight: 800; text-transform: uppercase;
        letter-spacing: 0.06em; color: #475569; margin-bottom: 7px; flex-wrap: wrap; gap: 8px;
    }
    .dk-funnel-bar {
        display: flex; width: 100%; height: 10px; border-radius: 999px;
        overflow: hidden; background: #e2e8f0; gap: 2px;
    }
    .dk-funnel-legend {
        display: flex; gap: 14px; margin-top: 7px; flex-wrap: wrap;
        font-size: 0.72rem; font-weight: 700; color: #334155;
    }
    .dk-fdot { width: 8px; height: 8px; border-radius: 2px; display: inline-block; margin-right: 5px; vertical-align: middle; }

    /* 4-Lane Kanban Board */
    .dk-lane-hdr {
        display: flex; align-items: center; justify-content: space-between;
        padding: 7px 11px; border-radius: 10px; margin-bottom: 8px;
        border: 1px solid #e2e8f0; background: #ffffff;
        font-size: 0.74rem; font-weight: 900; letter-spacing: 0.05em; text-transform: uppercase;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .dk-cnt {
        padding: 1px 7px; border-radius: 999px; font-size: 0.69rem;
        background: #f1f5f9; color: #334155;
    }
    .dk-card {
        background: #ffffff;
        border: 1px solid #e2e8f0; border-radius: 11px;
        padding: 10px 11px; margin-bottom: 8px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        transition: transform 0.12s, border-color 0.12s, box-shadow 0.12s;
    }
    .dk-card:hover { border-color: #93c5fd; box-shadow: 0 4px 12px rgba(2, 132, 199, 0.09); }
    .dk-c-top { display: flex; justify-content: space-between; align-items: baseline; gap: 6px; }
    .dk-sym { font-size: 0.92rem; font-weight: 900; color: #0f172a; letter-spacing: 0.01em; }
    .dk-tag {
        font-size: 0.63rem; font-weight: 900; padding: 1.5px 6.5px; border-radius: 999px;
        letter-spacing: 0.03em; white-space: nowrap;
    }
    .dk-c-price {
        display: flex; justify-content: space-between; align-items: baseline;
        font-size: 0.76rem; font-variant-numeric: tabular-nums; margin: 3px 0 6px 0;
    }
    .dk-c-meta {
        display: flex; justify-content: space-between; align-items: center;
        font-size: 0.67rem; color: #64748b; font-weight: 700; margin-top: 6px;
        font-variant-numeric: tabular-nums;
    }
    .dk-lamps { display: flex; gap: 4px; margin-top: 6px; flex-wrap: wrap; }
    .dk-lamp {
        font-size: 0.60rem; font-weight: 800; padding: 1.5px 5.5px; border-radius: 5px;
        border: 1px solid #e2e8f0; background: #f8fafc; color: #94a3b8; letter-spacing: 0.02em;
    }
    .dk-lamp.on-g { background: #ecfdf5; border-color: #6ee7b7; color: #047857; }
    .dk-lamp.on-r { background: #fff1f2; border-color: #fda4af; color: #be123c; }
    .dk-lamp.on-a { background: #fffbeb; border-color: #fcd34d; color: #b45309; }

    /* Trade Blueprint Panel */
    .dk-bp {
        background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px;
        padding: 13px 14px; margin-bottom: 10px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .dk-bp-title {
        font-size: 0.72rem; font-weight: 900; text-transform: uppercase;
        letter-spacing: 0.05em; color: #0284c7; margin-bottom: 8px;
        border-bottom: 1px solid #e2e8f0; padding-bottom: 5px;
        white-space: nowrap;
    }
    .dk-bp-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }
    .dk-bp-cell {
        background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px;
        padding: 7px 9px;
    }
    .dk-bp-k { font-size: 0.62rem; text-transform: uppercase; color: #64748b; font-weight: 800; letter-spacing: 0.05em; }
    .dk-bp-v { font-size: 0.96rem; font-weight: 900; color: #0f172a; font-variant-numeric: tabular-nums; margin-top: 1px; }
    .dk-chk-row {
        display: flex; justify-content: space-between; align-items: center;
        padding: 5.5px 0; border-bottom: 1px solid #f1f5f9; font-size: 0.76rem;
    }
    .dk-chk-row:last-child { border-bottom: none; }
    .dk-chk-lbl { color: #64748b; font-weight: 700; }
    .dk-chk-val { font-weight: 800; color: #0f172a; font-variant-numeric: tabular-nums; }

    /* Empty onboarding card */
    .dk-empty {
        background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
        border: 1px solid #bae6fd; border-radius: 14px; padding: 28px;
        text-align: center; margin: 1rem 0;
    }
    .dk-empty h3 { margin: 0 0 6px; color: #0f172a; font-weight: 900; font-size: 1.2rem; }
    .dk-empty p { margin: 0; color: #475569; font-size: 0.88rem; }
    /* Compact tiny refresh button on top-right of brand bar */
    .st-key-dk_refresh_btn {
        display: flex !important;
        justify-content: flex-end !important;
    }
    .st-key-dk_refresh_btn button {
        width: 34px !important;
        min-width: 34px !important;
        height: 32px !important;
        min-height: 32px !important;
        padding: 0 !important;
        font-size: 1.05rem !important;
        line-height: 1 !important;
        border-radius: 8px !important;
    }
</style>
        """,
        unsafe_allow_html=True,
    )


# =====================================================================
# DEMO DATASET (NSE F&O sample basket incl. ACUTAAS BOS + TCS Coil!)
# =====================================================================
@st.cache_data(show_spinner=False)
def _build_demo_dataset(
    scan_tf: str = "15",
    bb_ma_type: str = "SMA",
    bb_len: int = BB_LEN,
    bb_outer_mult: float = BB_MULT_OUTER,
    bb_inner_mult: float = BB_MULT_INNER,
):
    rng = np.random.default_rng(19)
    base = pd.Timestamp("2026-12-22 09:15:00", tz=IST)
    ts_list: List[pd.Timestamp] = []
    for d in range(10):
        day = base + pd.Timedelta(days=d)
        if day.weekday() >= 5:
            continue
        for b in range(25):
            ts_list.append(day + pd.Timedelta(minutes=15 * b))
    n = len(ts_list)

    def _mk(closes: np.ndarray, spread_frac: float = 0.0023, vol_base: float = 42000.0) -> pd.DataFrame:
        c = np.asarray(closes, dtype=float)
        o = np.r_[c[0], c[:-1]]
        sp = c * spread_frac * (0.65 + rng.random(len(c)) * 0.9)
        h = np.maximum(o, c) + sp
        l = np.minimum(o, c) - sp
        v = vol_base * (0.6 + rng.random(len(c)) * 1.1)
        return pd.DataFrame({"timestamp": ts_list, "open": o, "high": h, "low": l, "close": c, "volume": v})

    bench_c = 24100 + np.cumsum(rng.normal(0.7, 15.0, n))
    df_bench = _mk(bench_c, spread_frac=0.0011, vol_base=0.0)

    specs = [
        ("ACUTAAS",    4510, "bos_up"),     # Downtrend -> Base -> MSH BOS Up Momo!
        ("TCS",        4120, "coil_box"),   # Inside-BB Coil, No Momentum, Smooth SMI 55/21/21 rolling
        ("DIXON",     14200, "sqz_up"),
        ("HAL",        4380, "wave_up"),
        ("TRENT",      6850, "wave_up"),
        ("COFORGE",    8120, "bos_up"),
        ("BHARTIARTL", 1640, "ext_up"),
        ("BAJAJ-AUTO", 9320, "tight_coil"),
        ("SIEMENS",    7150, "tight_coil"),
        ("MARUTI",    12400, "range_coil"),
        ("ADANIENT",   2540, "bos_dn"),
        ("INFY",       1885, "wave_dn"),
        ("LUPIN",      2190, "ext_dn"),
        ("ICICIBANK",  1285, "wave_dn"),
        ("HDFCBANK",   1730, "sqz_dn"),
        ("RELIANCE",   1265, "range_coil"),
    ]
    candles: Dict[str, pd.DataFrame] = {}
    rows: List[Dict[str, Any]] = []
    for sym, start, kind in specs:
        t = np.linspace(0, 1, n)
        if kind == "bos_up":
            s1 = np.linspace(0.0, 0.006, int(n * 0.35))
            s2 = np.linspace(0.006, -0.072, int(n * 0.50))
            rem = n - len(s1) - len(s2)
            s3 = np.r_[np.full(rem - 7, -0.071), np.linspace(-0.070, -0.050, 7)]
            c = start * (1.0 + np.r_[s1, s2, s3] + rng.normal(0, 0.0011, n))
        elif kind == "coil_box":
            s1 = np.linspace(0.0, -0.025, int(n * 0.65))
            rem = n - len(s1)
            s2 = np.r_[np.linspace(-0.025, -0.017, rem // 2), np.full(rem - rem // 2, -0.021) + np.sin(np.arange(rem - rem // 2) * 0.5) * 0.0012]
            c = start * (1.0 + np.r_[s1, s2] + rng.normal(0, 0.0008, n))
        elif kind == "sqz_up":
            c = start * (1.0 + np.r_[np.linspace(0, 0.012, n - 28), np.full(24, 0.012) + rng.normal(0, 0.0004, 24), np.array([0.016, 0.021, 0.027, 0.032])])
        elif kind == "sqz_dn":
            c = start * (1.0 + np.r_[np.linspace(0, -0.012, n - 28), np.full(24, -0.012) + rng.normal(0, 0.0004, 24), np.array([-0.016, -0.022, -0.027, -0.033])])
        elif kind == "wave_up":
            c = start * (1.0 + np.linspace(0, 0.055, n) + np.sin(t * 11) * 0.003 + rng.normal(0, 0.001, n))
        elif kind == "wave_dn":
            c = start * (1.0 + np.linspace(0, -0.055, n) + np.sin(t * 11) * 0.003 + rng.normal(0, 0.001, n))
        elif kind == "ext_up":
            dr = np.linspace(0, 0.022, n)
            dr[-4:] += np.array([0.011, 0.026, 0.044, 0.065])
            c = start * (1.0 + dr)
        elif kind == "ext_dn":
            dr = np.linspace(0, -0.022, n)
            dr[-4:] -= np.array([0.011, 0.026, 0.044, 0.065])
            c = start * (1.0 + dr)
        elif kind == "bos_dn":
            s1 = np.linspace(0, 0.055, int(n * 0.80))
            rem = n - len(s1)
            s2 = np.r_[np.full(rem - 7, 0.054), np.linspace(0.053, 0.025, 7)]
            c = start * (1.0 + np.r_[s1, s2] + rng.normal(0, 0.0012, n))
        elif kind == "tight_coil":
            c = start * (1.0 + np.r_[np.linspace(0, 0.015, n - 32), np.full(32, 0.015) + np.sin(np.arange(32) * 0.52) * 0.0005])
        else:
            c = start * (1.0 + np.sin(t * 18) * 0.007 + rng.normal(0, 0.0014, n))

        df_c = _mk(c, spread_frac=0.0011 if "coil" in kind else 0.0022)
        candles[sym] = df_c
        rec = analyze_symbol_from_candles(
            sym, df_c, df_bench=df_bench, scan_tf=scan_tf,
            bb_len=bb_len, bb_ma_type=bb_ma_type,
            bb_outer_mult=bb_outer_mult, bb_inner_mult=bb_inner_mult,
        )
        rec["Tradingview Scrip"] = f"NSE:{sym},"
        rows.append(rec)

    return pd.DataFrame(rows), candles, df_bench


# =====================================================================
# SVG VISUALS (Dark Obsidian 2-BB Strip, Coil Scatter, 4-Pane Terminal)
# =====================================================================
def _mini_2bb_strip_svg(r: Dict[str, Any], outer_m: float = 2.5, inner_m: float = 0.7, w: int = 230, h: int = 22) -> str:
    """High-contrast 3-zone BBM Track showing price dot + MSL floor tick + MSH ceiling tick."""
    z = r.get("Z-Score")
    if z is None or (isinstance(z, float) and math.isnan(z)):
        return f'<svg width="{w}" height="{h}"></svg>'
    z = float(z)
    lim = max(3.2, outer_m + 0.65)
    xp = lambda v: max(5.0, min(w - 5.0, (v + lim) / (2.0 * lim) * (w - 10.0) + 5.0))
    x_lo_o, x_hi_o = xp(-outer_m), xp(outer_m)
    x_lo_i, x_hi_i = xp(-inner_m), xp(inner_m)
    x_b, x_dot = xp(0.0), xp(z)
    dot_c = "#047857" if z > inner_m else ("#be123c" if z < -inner_m else "#475569")
    if abs(z) > outer_m:
        dot_c = "#d97706"

    # Estimate MSH/MSL positions in σ space from price distance
    ltp = float(r.get("LTP", 0) or 0)
    up_o, lo_o = r.get("BB Upper"), r.get("BB Lower")
    sd_est = ((float(up_o) - float(lo_o)) / (2.0 * outer_m)) if (up_o and lo_o and float(up_o) > float(lo_o)) else 0.0
    ticks = ""
    if sd_est > 1e-9 and ltp > 0:
        if r.get("MSL") is not None:
            xm = xp((float(r["MSL"]) - float(r["BB Basis"])) / sd_est)
            ticks += f'<line x1="{xm:.1f}" y1="2.5" x2="{xm:.1f}" y2="{h-2.5:.1f}" stroke="#047857" stroke-width="2.1" stroke-linecap="round"/>'
        if r.get("MSH") is not None:
            xh = xp((float(r["MSH"]) - float(r["BB Basis"])) / sd_est)
            ticks += f'<line x1="{xh:.1f}" y1="2.5" x2="{xh:.1f}" y2="{h-2.5:.1f}" stroke="#be123c" stroke-width="2.1" stroke-linecap="round"/>'

    bh = 10.0
    by = (h - bh) / 2.0
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display:block;width:100%;height:{h}px;">'
        # Subtle extreme wings outside ±Outer BB so extreme excursions stand out
        f'<rect x="3" y="{by:.1f}" width="{max(0.0, x_lo_o-3):.1f}" height="{bh:.1f}" rx="3" fill="#fef3c7" fill-opacity="0.75"/>'
        f'<rect x="{x_hi_o:.1f}" y="{by:.1f}" width="{max(0.0, w-3-x_hi_o):.1f}" height="{bh:.1f}" rx="3" fill="#fef3c7" fill-opacity="0.75"/>'
        # Distinct 3-zone BB bands: Down (-Outer..-Inner), Coil (-Inner..+Inner), Up (+Inner..+Outer)
        f'<rect x="{x_lo_o:.1f}" y="{by:.1f}" width="{max(0.0, x_lo_i-x_lo_o):.1f}" height="{bh:.1f}" rx="3" fill="#fecdd3"/>'
        f'<rect x="{x_lo_i:.1f}" y="{by:.1f}" width="{max(0.0, x_hi_i-x_lo_i):.1f}" height="{bh:.1f}" fill="#ddd6fe" stroke="#7c3aed" stroke-width="0.9"/>'
        f'<rect x="{x_hi_i:.1f}" y="{by:.1f}" width="{max(0.0, x_hi_o-x_hi_i):.1f}" height="{bh:.1f}" rx="3" fill="#a7f3d0"/>'
        # Crisp dark outer BB border + strong Basis centerline
        f'<rect x="{x_lo_o:.1f}" y="{by:.1f}" width="{max(0.0, x_hi_o-x_lo_o):.1f}" height="{bh:.1f}" rx="4" fill="none" stroke="#475569" stroke-width="1.05"/>'
        f'<line x1="{x_b:.1f}" y1="3" x2="{x_b:.1f}" y2="{h-3:.1f}" stroke="#1d4ed8" stroke-width="1.5"/>'
        f'{ticks}'
        f'<circle cx="{x_dot:.1f}" cy="{h/2:.1f}" r="5.0" fill="{dot_c}" stroke="#ffffff" stroke-width="1.7"/>'
        f'</svg>'
    )


def _build_coil_scatter_svg(df: pd.DataFrame) -> str:
    """Light-mode Coil & Structure Quadrant Map: X = Position in [MSL..MSH], Y = BB Width %ile."""
    sub = df.dropna(subset=["box_pos", "bw_rank"])
    if sub.empty:
        return '<div style="padding:30px;text-align:center;color:#64748b;">Need active MSH &amp; MSL levels to map coils.</div>'
    W, H = 980, 325
    lp, rp, tp, bp = 52, 60, 28, 36
    pw, ph = W - lp - rp, H - tp - bp
    xs = lambda v: lp + max(0.0, min(100.0, float(v))) / 100.0 * pw
    ys = lambda v: tp + max(0.0, min(100.0, float(v))) / 100.0 * ph

    out = [f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;display:block;box-shadow:0 1px 4px rgba(15,23,42,0.04);">']
    out.append(f'<rect x="{lp}" y="{tp}" width="{pw}" height="{ys(30)-tp:.1f}" fill="rgba(124,58,237,0.05)"/>')
    out.append(f'<line x1="{lp}" y1="{ys(30):.1f}" x2="{W-rp}" y2="{ys(30):.1f}" stroke="#7c3aed" stroke-dasharray="4,4" stroke-opacity="0.45"/>')
    out.append(f'<line x1="{xs(50):.1f}" y1="{tp}" x2="{xs(50):.1f}" y2="{H-bp}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
    for yv in (0, 25, 50, 75, 100):
        y = ys(yv)
        out.append(f'<line x1="{lp}" y1="{y:.1f}" x2="{W-rp}" y2="{y:.1f}" stroke="#f1f5f9" stroke-width="0.9"/>')
        out.append(f'<text x="{lp-8}" y="{y+3.5:.1f}" text-anchor="end" font-size="9.5" fill="#64748b">{yv}%</text>')
    for xv, lb in [(0, "0% (MSL Floor)"), (50, "50% Mid"), (100, "100% (MSH Ceiling)")]:
        out.append(f'<text x="{xs(xv):.1f}" y="{H-bp+18}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#475569">{lb}</text>')
    out.append(f'<text x="{lp+8}" y="{tp-8}" font-size="9.0" font-weight="800" fill="#7c3aed">⚡ SQUEEZE ZONE (BB Width ≤ 30%ile)</text>')
    out.append(f'<text x="{W-rp}" y="{tp-8}" text-anchor="end" font-size="8.8" font-weight="700" fill="#059669">PRESSING MSH ▲</text>')
    out.append(f'<text x="{lp+10}" y="{H-bp-18}" font-size="8.6" font-weight="700" fill="#e11d48" fill-opacity="0.72">HUGGING MSL ▼</text>')

    placed: List[tuple] = []
    for r in sub.to_dict("records"):
        cx, cy = xs(r["box_pos"]), ys(r["bw_rank"])
        bt = r.get("Box Tight%") or 5.0
        rad = 6.5 if bt < 1.5 else (5.5 if bt < 3.0 else 4.5)
        col = "#7c3aed" if r["Lane"] == "COIL" else ("#059669" if r["Bias"] == 1 else "#e11d48")
        sym = str(r["Symbol"])
        tw = max(32.0, len(sym) * 5.6)
        lx, ly = cx, cy - rad - 4
        for dx, dy in [(0, -rad - 4), (0, rad + 11), (rad + tw * 0.52, 3), (-rad - tw * 0.52, 3), (0, -rad - 15)]:
            tx = max(lp + tw * 0.5, min(W - rp - tw * 0.5, cx + dx))
            ty = max(tp + 10, min(H - bp - 4, cy + dy))
            bx = (tx - tw * 0.52, ty - 9, tx + tw * 0.52, ty + 2)
            if not any(not (bx[2] < b[0] or bx[0] > b[2] or bx[3] < b[1] or bx[1] > b[3]) for b in placed):
                placed.append(bx)
                lx, ly = tx, ty
                break
        out.append(f'<g class="cnode" data-sym="{html_lib.escape(sym)}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad}" fill="{col}" fill-opacity="0.88" stroke="#ffffff" stroke-width="1.3"/>')
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="8.7" font-weight="800" fill="#0f172a" stroke="#ffffff" stroke-width="2.6" paint-order="stroke">{html_lib.escape(sym)}</text></g>')
    out.append("</svg>")
    return "".join(out)


def _build_4pane_svg(
    ch: Optional[Dict[str, Any]],
    smi_mode: str = "Fast (21,3,3)",
    width: int = 920,
    height: int = 560,
    show_struct: bool = True,
    show_bb_fill: bool = False,
    smi_fast: Tuple[int, int, int] = SMI_FAST,
    smi_smooth: Tuple[int, int, int] = SMI_SMOOTH,
) -> str:
    """Crisp Daylight Light 4-Pane Chart (BB Momentum + MSH/MSL, SM + RSI21, Dual Stoch MI, CRS)."""
    if not ch or not ch.get("bars") or len(ch["bars"]) < 5:
        return f'<div style="height:{height}px;display:flex;align-items:center;justify-content:center;background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;color:#64748b;">No candles available for chart</div>'
    bars = ch["bars"]
    n = len(bars)
    lp, rp = 10, 62
    pw = width - lp - rp
    step = pw / n
    cx = lambda i: lp + (i + 0.5) * step

    p1_t, p1_h = 18, int(height * 0.46)
    p2_t, p2_h = p1_t + p1_h + 12, int(height * 0.145)
    p3_t, p3_h = p2_t + p2_h + 12, int(height * 0.15)
    p4_t, p4_h = p3_t + p3_h + 12, height - (p3_t + p3_h + 12) - 20

    vals = [b[k] for b in bars for k in (2, 3, 5, 9) if b[k] is not None]
    lo, hi = min(vals), max(vals)
    pd_ = max(0.01, (hi - lo) * 0.065)
    lo -= pd_
    hi += pd_
    yp = lambda v: p1_t + (hi - v) / (hi - lo) * p1_h

    def _pth(k: int, fn) -> str:
        d = []
        for i, b in enumerate(bars):
            if b[k] is not None:
                d.append(f'{"L" if d else "M"}{cx(i):.1f},{fn(b[k]):.1f}')
        return "".join(d)

    def _fill(ka: int, kb: int, fn, col: str) -> str:
        a, b_ = [], []
        for i, bar in enumerate(bars):
            if bar[ka] is not None and bar[kb] is not None:
                a.append(f"{cx(i):.1f},{fn(bar[ka]):.1f}")
                b_.append(f"{cx(i):.1f},{fn(bar[kb]):.1f}")
        if len(a) < 2:
            return ""
        b_.reverse()
        return f'<polygon points="{" ".join(a + b_)}" fill="{col}"/>'

    out = [f'<svg viewBox="0 0 {width} {height}" style="width:100%;height:auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;display:block;box-shadow:0 2px 8px rgba(15,23,42,0.04);">']

    _last_c_raw = bars[-1][4] if bars and bars[-1][4] is not None else None
    _ray_ys = [yp(_last_c_raw)] if (_last_c_raw is not None and lo <= _last_c_raw <= hi) else []
    for g in range(5):
        y = p1_t + p1_h / 4.0 * g
        pv = hi - (hi - lo) / 4.0 * g
        out.append(f'<line x1="{lp}" y1="{y:.1f}" x2="{width-rp}" y2="{y:.1f}" stroke="#f1f5f9" stroke-width="0.9"/>')
        if not any(abs(y - ry) < 13.0 for ry in _ray_ys):
            out.append(f'<text x="{width-rp+6}" y="{y+3.5:.1f}" font-size="9.5" fill="#64748b">{pv:,.2f}</text>')
    # Pure 2 Bollinger Bands (Outer ±2.5σ + Inner ±0.7σ + Basis MA) with optional 3-zone cloud fill
    if show_bb_fill:
        out.append(_fill(5, 6, yp, "rgba(16,185,129,0.14)"))
        out.append(_fill(6, 8, yp, "rgba(124,58,237,0.13)"))
        out.append(_fill(8, 9, yp, "rgba(244,63,94,0.14)"))
    out.append(f'<path d="{_pth(5, yp)}" fill="none" stroke="#047857" stroke-opacity="0.72" stroke-width="1.25"/>')
    out.append(f'<path d="{_pth(9, yp)}" fill="none" stroke="#be123c" stroke-opacity="0.72" stroke-width="1.25"/>')
    out.append(f'<path d="{_pth(6, yp)}" fill="none" stroke="#059669" stroke-width="1.5"/>')
    out.append(f'<path d="{_pth(8, yp)}" fill="none" stroke="#e11d48" stroke-width="1.5"/>')
    out.append(f'<path d="{_pth(7, yp)}" fill="none" stroke="#1d4ed8" stroke-width="1.55"/>')

    cw = max(1.8, step * 0.56)
    for i, b in enumerate(bars):
        if None in (b[1], b[2], b[3], b[4]):
            continue
        x = cx(i)
        up = b[4] >= b[1]
        out.append(f'<line x1="{x:.1f}" y1="{yp(b[2]):.1f}" x2="{x:.1f}" y2="{yp(b[3]):.1f}" stroke="#1e293b" stroke-width="0.9"/>')
        y1, y2 = yp(max(b[1], b[4])), yp(min(b[1], b[4]))
        out.append(f'<rect x="{x-cw/2:.1f}" y="{y1:.1f}" width="{cw:.1f}" height="{max(1.2, y2-y1):.1f}" fill="{"#ffffff" if up else "#334155"}" stroke="#1e293b" stroke-width="0.8"/>')

    # Unified live Price Line + right-axis price pill (same style as floating hover chart)
    _last_b = bars[-1]
    if _last_b and _last_b[4] is not None and lo <= _last_b[4] <= hi:
        _lc = float(_last_b[4])
        _lo = float(_last_b[1]) if _last_b[1] is not None else _lc
        _yp_last = yp(_lc)
        _lp_col = "#047857" if _lc >= _lo else "#be123c"
        _lp_txt = f"{_lc:,.1f}" if _lc >= 1000 else f"{_lc:,.2f}"
        out.append(f'<line x1="{lp}" y1="{_yp_last:.1f}" x2="{width-rp}" y2="{_yp_last:.1f}" stroke="{_lp_col}" stroke-dasharray="4,3" stroke-width="1.15" stroke-opacity="0.9"/>')
        out.append(f'<rect x="{width-rp+2}" y="{_yp_last-8.5:.1f}" width="57" height="17" rx="3.5" fill="{_lp_col}"/>')
        out.append(f'<text x="{width-rp+30.5:.1f}" y="{_yp_last+3.2:.1f}" text-anchor="middle" font-size="8.6" font-weight="800" fill="#ffffff">{_lp_txt}</text>')

    if show_struct:
        for bi, lvl, typ in (ch.get("pins") or [])[-12:]:
            if 0 <= bi < n and lvl is not None:
                x, y = cx(bi), yp(lvl)
                if typ == 1:
                    out.append(f'<rect x="{x-12:.1f}" y="{max(p1_t, y-14):.1f}" width="24" height="11" rx="3" fill="#f4b6b6"/>')
                    out.append(f'<text x="{x:.1f}" y="{max(p1_t+8.5, y-5.5):.1f}" text-anchor="middle" font-size="7.1" font-weight="900" fill="#7f1d1d">MSH</text>')
                else:
                    out.append(f'<rect x="{x-12:.1f}" y="{min(p1_t+p1_h-11, y+3):.1f}" width="24" height="11" rx="3" fill="#bbf7d0"/>')
                    out.append(f'<text x="{x:.1f}" y="{min(p1_t+p1_h-2.5, y+11.5):.1f}" text-anchor="middle" font-size="7.1" font-weight="900" fill="#065f46">MSL</text>')

    tf_raw = str(ch.get("tf") or "").strip()
    tf_badge = ("1D" if tf_raw.upper() == "D" else (f"{tf_raw}m" if tf_raw.isdigit() else tf_raw)) if tf_raw else ""
    if tf_badge:
        out.append(f'<rect x="{lp+4}" y="{p1_t+4}" width="{max(32, len(tf_badge)*7+14)}" height="18" rx="4.5" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="0.9"/>')
        out.append(f'<text x="{lp+4 + max(32, len(tf_badge)*7+14)/2:.1f}" y="{p1_t+16}" text-anchor="middle" font-size="9.5" font-weight="900" fill="#0f172a">{html_lib.escape(tf_badge)}</text>')
    mom = ch.get("mom", "No Momentum")
    mbg = "#ecfdf5" if mom == "Up Momentum" else ("#fff1f2" if mom == "Down Momentum" else "#f1f5f9")
    mc = "#047857" if mom == "Up Momentum" else ("#be123c" if mom == "Down Momentum" else "#334155")
    out.append(f'<rect x="{width-rp-104}" y="{p1_t+4}" width="98" height="19" rx="5" fill="{mbg}" stroke="{mc}" stroke-opacity="0.35" stroke-width="0.9"/>')
    out.append(f'<text x="{width-rp-55}" y="{p1_t+17}" text-anchor="middle" font-size="9.5" font-weight="900" fill="{mc}">{html_lib.escape(mom)}</text>')

    # PANE 2: Strength Meter (SM) + RSI(21) badge
    p2_pt, p2_ph = p2_t + 14, max(24, p2_h - 15)
    y2 = lambda v: p2_pt + (100.0 - v) / 100.0 * p2_ph
    out.append(f'<line x1="{lp}" y1="{p2_t-5}" x2="{width-rp}" y2="{p2_t-5}" stroke="#e2e8f0" stroke-width="0.9"/>')
    for i, b in enumerate(bars):
        if b[12] == 1:
            out.append(f'<rect x="{cx(i)-step/2:.1f}" y="{p2_pt}" width="{step:.1f}" height="{p2_ph}" fill="rgba(8,153,129,0.08)"/>')
        elif b[12] == -1:
            out.append(f'<rect x="{cx(i)-step/2:.1f}" y="{p2_pt}" width="{step:.1f}" height="{p2_ph}" fill="rgba(242,54,69,0.07)"/>')
    for lv, col in [(80, "#f23645"), (50, "#94a3b8"), (20, "#089981")]:
        out.append(f'<line x1="{lp}" y1="{y2(lv):.1f}" x2="{width-rp}" y2="{y2(lv):.1f}" stroke="{col}" stroke-opacity="0.55" stroke-dasharray="3,3" stroke-width="0.8"/>')
        out.append(f'<text x="{width-rp+6}" y="{y2(lv)+3:.1f}" font-size="8.2" fill="#64748b">{lv}</text>')
    out.append(f'<path d="{_pth(10, y2)}" fill="none" stroke="#0284c7" stroke-width="1.35"/>')
    out.append(f'<path d="{_pth(11, y2)}" fill="none" stroke="#9333ea" stroke-width="1.25"/>')
    out.append(f'<text x="{lp+4}" y="{p2_t+9.5}" font-size="8.9" font-weight="800" fill="#0f172a">Strength Meter <tspan fill="#0284c7">{ch.get("sm_str","—")}</tspan> · <tspan fill="#9333ea">{ch.get("sm_mtr","—")}</tspan></text>')
    rv = ch.get("rsi21")
    if rv is not None:
        rc = "#047857" if (55 < rv <= 65) else ("#be123c" if (35 <= rv < 45) else "#0f172a")
        out.append(f'<rect x="{width//2-30}" y="{p2_pt+p2_ph//2-13}" width="60" height="25" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>')
        out.append(f'<text x="{width//2}" y="{p2_pt+p2_ph//2+3}" text-anchor="middle" font-size="9.0" font-weight="900" fill="{rc}">RSI {rv:.1f}</text>')

    # PANE 3: Dual Stoch MI
    p3_pt, p3_ph = p3_t + 14, max(24, p3_h - 15)
    y3 = lambda v: p3_pt + (110.0 - v) / 220.0 * p3_ph
    out.append(f'<line x1="{lp}" y1="{p3_t-5}" x2="{width-rp}" y2="{p3_t-5}" stroke="#e2e8f0" stroke-width="0.9"/>')
    out.append(f'<rect x="{lp}" y="{y3(40):.1f}" width="{pw}" height="{y3(-40)-y3(40):.1f}" fill="rgba(41,98,255,0.04)"/>')
    for lv, col in [(40, "#089981"), (0, "#94a3b8"), (-40, "#f23645")]:
        out.append(f'<line x1="{lp}" y1="{y3(lv):.1f}" x2="{width-rp}" y2="{y3(lv):.1f}" stroke="{col}" stroke-opacity="0.55" stroke-dasharray="2,2" stroke-width="0.8"/>')
        out.append(f'<text x="{width-rp+6}" y="{y3(lv)+3:.1f}" font-size="8.2" fill="#64748b">{lv}</text>')
    lbl_parts = []
    _sf_lbl = f"{int(smi_fast[0])},{int(smi_fast[1])},{int(smi_fast[2])}"
    _ss_lbl = f"{int(smi_smooth[0])},{int(smi_smooth[1])},{int(smi_smooth[2])}"
    if smi_mode in ("Fast (21,3,3)", "Dual (Both)"):
        out.append(f'<path d="{_pth(13, y3)}" fill="none" stroke="#0284c7" stroke-width="1.3"/>')
        out.append(f'<path d="{_pth(14, y3)}" fill="none" stroke="#f59e0b" stroke-width="1.15"/>')
        lbl_parts.append(f'Fast({_sf_lbl}) <tspan fill="#0284c7">{ch.get("smi_f","—")}</tspan>/<tspan fill="#d97706">{ch.get("smi_fs","—")}</tspan>')
    if smi_mode in ("Smooth (55,21,21)", "Dual (Both)"):
        out.append(f'<path d="{_pth(15, y3)}" fill="none" stroke="#9333ea" stroke-width="1.5" stroke-dasharray="{"4,2" if smi_mode=="Dual (Both)" else ""}"/>')
        out.append(f'<path d="{_pth(16, y3)}" fill="none" stroke="#e11d48" stroke-width="1.2" stroke-opacity="0.85"/>')
        lbl_parts.append(f'Smooth({_ss_lbl}) <tspan fill="#9333ea">{ch.get("smi_s","—")}</tspan>/<tspan fill="#e11d48">{ch.get("smi_ss","—")}</tspan>')
    out.append(f'<text x="{lp+4}" y="{p3_t+9.5}" font-size="8.8" font-weight="800" fill="#0f172a">Stoch MI · {" &nbsp;|&nbsp; ".join(lbl_parts)}</text>')

    # PANE 4: CRS (NIFTY, 50) with soft emerald/rose spread fill
    p4_pt, p4_ph = p4_t + 16, max(24, p4_h - 16)
    out.append(f'<line x1="{lp}" y1="{p4_t-5}" x2="{width-rp}" y2="{p4_t-5}" stroke="#e2e8f0" stroke-width="0.9"/>')
    c_vals = [b[k] for b in bars for k in (17, 18) if b[k] is not None]
    if c_vals and max(c_vals) > min(c_vals):
        cmn, cmx = min(c_vals), max(c_vals)
        cp = (cmx - cmn) * 0.14
        cmn -= cp
        cmx += cp
        y4 = lambda v: p4_pt + (cmx - v) / (cmx - cmn) * p4_ph
        for i in range(n - 1):
            a1, b1, a2, b2 = bars[i][17], bars[i][18], bars[i + 1][17], bars[i + 1][18]
            if None not in (a1, b1, a2, b2):
                fc = "rgba(8,153,129,0.20)" if a1 >= b1 else "rgba(242,54,69,0.16)"
                out.append(f'<polygon points="{cx(i):.1f},{y4(a1):.1f} {cx(i+1):.1f},{y4(a2):.1f} {cx(i+1):.1f},{y4(b2):.1f} {cx(i):.1f},{y4(b1):.1f}" fill="{fc}"/>')
        out.append(f'<path d="{_pth(18, y4)}" fill="none" stroke="#2962FF" stroke-width="1.15"/>')
        out.append(f'<path d="{_pth(17, y4)}" fill="none" stroke="#0f172a" stroke-width="1.35"/>')
        out.append(f'<text x="{width-rp+6}" y="{p4_pt+8}" font-size="8.2" fill="#64748b">{cmx:.3f}</text>')
        out.append(f'<text x="{width-rp+6}" y="{p4_pt+p4_ph-1}" font-size="8.2" fill="#64748b">{cmn:.3f}</text>')
    out.append(f'<text x="{lp+4}" y="{p4_t+9.5}" font-size="8.9" font-weight="800" fill="#0f172a">CRS (NIFTY,50) <tspan fill="#0f172a">{ch.get("crs","—")}</tspan> · <tspan fill="#2962FF">{ch.get("crs_ma","—")}</tspan></text>')

    tk = max(1, n // 9)
    for i in range(0, n, tk):
        out.append(f'<text x="{cx(i):.1f}" y="{height-4}" text-anchor="middle" font-size="8.5" fill="#64748b">{bars[i][0]}</text>')
    out.append("</svg>")
    return "".join(out)


# Shared Floating Parent-Window 4-Pane Light Hover Chart Portal JS
_HOVER_PORTAL_JS = r"""
const pWin = (() => {
  try { if (window.parent && window.parent !== window && window.parent.document && window.parent.document.body) return window.parent; } catch (e) {}
  return window;
})();
const pDoc = pWin.document;
let pSt = pDoc.getElementById("bbm-dk-pop-css");
if (!pSt) { pSt = pDoc.createElement("style"); pSt.id = "bbm-dk-pop-css"; pDoc.head.appendChild(pSt); }
pSt.textContent = `
#bbm-dk-pop, #bbm-dk-pop *, #bbm-dk-ctx, #bbm-dk-ctx *, #bbm-dk-toast { box-sizing:border-box; font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif; }
#bbm-dk-pop {
  display:none; position:fixed; z-index:2147483000; pointer-events:none;
  width:min(562px, calc(100vw - 18px)); max-height:calc(100vh - 20px); overflow:auto;
  background:#ffffff; border:1px solid #cbd5e1; border-radius:13px;
  box-shadow:0 20px 46px rgba(15,23,42,0.22); padding:10px 11px; color:#0f172a;
}
#bbm-dk-pop.pinned { pointer-events:auto; }
#bbm-dk-pop .h { display:flex; justify-content:space-between; align-items:center; gap:8px; border-bottom:1px solid #e2e8f0; padding-bottom:5px; margin-bottom:6px; font-size:12px; flex-wrap:wrap; }
#bbm-dk-pop .hr { display:flex; align-items:center; gap:6px; }
#bbm-dk-pop .xbtn {
  border:1px solid #e2e8f0; background:#f8fafc; color:#475569; border-radius:6px;
  width:24px; height:24px; line-height:20px; font-size:13px; font-weight:800; cursor:pointer; padding:0;
}
#bbm-dk-pop .xbtn:hover { background:#fee2e2; color:#b91c1c; border-color:#fecaca; }
#bbm-dk-pop .t { font-weight:900; color:#0f172a; }
#bbm-dk-pop .m { font-size:10.5px; font-weight:700; color:#475569; }
#bbm-dk-pop .f { font-size:10.2px; color:#64748b; margin-top:5px; display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; align-items:center; }
#bbm-dk-pop .acts { display:flex; gap:6px; margin-top:7px; flex-wrap:wrap; }
#bbm-dk-pop .abtn {
  flex:1 1 auto; min-width:92px; border:1px solid #cbd5e1; background:#f8fafc; color:#0f172a;
  border-radius:8px; padding:7px 9px; font-size:11.5px; font-weight:800; cursor:pointer; text-align:center;
}
#bbm-dk-pop .abtn.p { background:#0284c7; border-color:#0284c7; color:#ffffff; }
#bbm-dk-pop .abtn:active { transform:scale(0.98); }
#bbm-dk-ctx {
  display:none; position:fixed; z-index:2147483100; min-width:218px;
  background:#ffffff; border:1px solid #cbd5e1; border-radius:11px;
  box-shadow:0 16px 38px rgba(15,23,42,0.22); padding:5px; color:#0f172a;
}
#bbm-dk-ctx .ch { padding:5px 9px 6px; font-size:11px; font-weight:900; color:#0f172a; border-bottom:1px solid #f1f5f9; margin-bottom:3px; display:flex; justify-content:space-between; gap:8px; }
#bbm-dk-ctx .ch span { color:#0284c7; font-weight:800; font-size:10px; }
#bbm-dk-ctx .ci {
  display:flex; align-items:center; gap:8px; width:100%; border:none; background:transparent;
  padding:7px 9px; border-radius:7px; font-size:12px; font-weight:650; color:#1e293b;
  cursor:pointer; text-align:left; transition:background 0.1s;
}
#bbm-dk-ctx .ci:hover { background:#f0f9ff; color:#0369a1; }
#bbm-dk-ctx .sep { height:1px; background:#f1f5f9; margin:3px 6px; }
#bbm-dk-toast {
  display:none; position:fixed; bottom:24px; left:50%; transform:translateX(-50%);
  z-index:2147483200; background:#0f172a; color:#ffffff; padding:8px 16px;
  border-radius:999px; font-size:12px; font-weight:700; box-shadow:0 10px 26px rgba(15,23,42,0.28);
  pointer-events:none;
}
`;
let pop = pDoc.getElementById("bbm-dk-pop");
if (!pop) { pop = pDoc.createElement("div"); pop.id = "bbm-dk-pop"; pDoc.body.appendChild(pop); }
let ctx = pDoc.getElementById("bbm-dk-ctx");
if (!ctx) { ctx = pDoc.createElement("div"); ctx.id = "bbm-dk-ctx"; pDoc.body.appendChild(ctx); }
let toast = pDoc.getElementById("bbm-dk-toast");
if (!toast) { toast = pDoc.createElement("div"); toast.id = "bbm-dk-toast"; pDoc.body.appendChild(toast); }
if (!pWin.__bbmDkGlobal) {
  pWin.__bbmDkGlobal = true;
  pDoc.addEventListener("scroll", (e) => {
    if (pop.classList.contains("pinned") && pop.contains(e.target)) return;
    pop.style.display = "none"; pop.classList.remove("pinned"); ctx.style.display = "none";
  }, true);
  pDoc.addEventListener("mousedown", (e) => {
    if (!ctx.contains(e.target)) ctx.style.display = "none";
    if (pop.classList.contains("pinned") && !pop.contains(e.target)) { pop.style.display = "none"; pop.classList.remove("pinned"); }
  }, true);
  pDoc.addEventListener("touchstart", (e) => {
    if (!ctx.contains(e.target)) ctx.style.display = "none";
    if (pop.classList.contains("pinned") && !pop.contains(e.target)) { pop.style.display = "none"; pop.classList.remove("pinned"); }
  }, { capture: true, passive: true });
  pDoc.addEventListener("keydown", (e) => { if (e.key === "Escape") { pop.style.display = "none"; pop.classList.remove("pinned"); ctx.style.display = "none"; } }, true);
}
function hideOverlays() { pop.style.display = "none"; pop.classList.remove("pinned"); ctx.style.display = "none"; }
function showToast(msg) {
  toast.textContent = msg;
  toast.style.display = "block";
  clearTimeout(pWin.__bbmDkToastT);
  pWin.__bbmDkToastT = setTimeout(() => { toast.style.display = "none"; }, 1650);
}
function copyText(txt, label) {
  const done = () => showToast("Copied " + (label || txt));
  try {
    if (pWin.navigator && pWin.navigator.clipboard && pWin.navigator.clipboard.writeText) {
      pWin.navigator.clipboard.writeText(txt).then(done).catch(() => fallbackCopy(txt, done));
      return;
    }
  } catch (e) {}
  fallbackCopy(txt, done);
}
function fallbackCopy(txt, cb) {
  try {
    const ta = pDoc.createElement("textarea");
    ta.value = txt; ta.style.position = "fixed"; ta.style.opacity = "0";
    pDoc.body.appendChild(ta); ta.focus(); ta.select();
    pDoc.execCommand("copy"); pDoc.body.removeChild(ta);
  } catch (e) {}
  if (cb) cb();
}
function openInWorkbench(sym) {
  hideOverlays();
  if (!sym) return;
  const target = String(sym).trim().toUpperCase();
  if (pWin.__bbmWbTimer) { pWin.clearTimeout(pWin.__bbmWbTimer); pWin.__bbmWbTimer = null; }
  const findWbTab = () => {
    const cands = Array.from(pDoc.querySelectorAll('button[role="tab"], [data-baseweb="tab"], [data-testid="stTab"]'));
    return cands.find(b => (b.textContent || "").includes("Chart Workbench")) || null;
  };
  const isTabActive = (el) => {
    if (!el) return false;
    if (el.getAttribute("aria-selected") === "true") return true;
    const par = el.closest('[role="tab"]');
    return !!(par && par.getAttribute("aria-selected") === "true");
  };
  const clickWbTab = () => {
    const wb = findWbTab();
    if (!wb) return false;
    if (!isTabActive(wb)) {
      const btn = wb.matches('button') ? wb : (wb.querySelector('button') || wb);
      try { btn.focus(); } catch (e) {}
      try { btn.dispatchEvent(new pWin.PointerEvent("pointerdown", { bubbles: true, cancelable: true, view: pWin })); } catch (e) {}
      btn.dispatchEvent(new pWin.MouseEvent("mousedown", { bubbles: true, cancelable: true, view: pWin }));
      btn.dispatchEvent(new pWin.MouseEvent("mouseup", { bubbles: true, cancelable: true, view: pWin }));
      btn.click();
    }
    return isTabActive(findWbTab());
  };
  const findSelectBox = () => {
    const boxes = Array.from(pDoc.querySelectorAll('[data-testid="stSelectbox"]'));
    return boxes.find(el => (el.textContent || "").includes("Select Instrument")) || null;
  };
  const readCurrentSym = (box) => {
    if (!box) return "";
    const inp = box.querySelector('input');
    const valNode = box.querySelector('[data-baseweb="select"] [aria-selected="true"]')
      || box.querySelector('[data-baseweb="select"] div > div');
    const txt = (valNode && valNode.textContent ? valNode.textContent : "").trim();
    if (txt) return txt.toUpperCase();
    return inp && inp.value ? inp.value.trim().toUpperCase() : "";
  };
  const ensureTabAfter = (left) => {
    if (left <= 0) return;
    clickWbTab();
    pWin.__bbmWbTimer = pWin.setTimeout(() => ensureTabAfter(left - 1), 180);
  };
  let stage = "tab";
  let tries = 0;
  let picked = false;
  const tick = () => {
    tries++;
    const active = clickWbTab();
    if (stage === "tab") {
      if (!active && tries < 20) {
        pWin.__bbmWbTimer = pWin.setTimeout(tick, 80);
        return;
      }
      stage = "select";
      tries = 0;
    }
    if (!picked) {
      const box = findSelectBox();
      if (!box) {
        if (tries < 30) { pWin.__bbmWbTimer = pWin.setTimeout(tick, 70); }
        return;
      }
      const cur = readCurrentSym(box);
      if (cur === target) {
        picked = true;
        showToast("Opened " + target + " in Workbench");
        ensureTabAfter(4);
        return;
      }
      const ctrl = box.querySelector('[data-baseweb="select"]') || box.querySelector('input');
      const input = box.querySelector('input');
      if (!ctrl || !input) {
        if (tries < 30) { pWin.__bbmWbTimer = pWin.setTimeout(tick, 70); }
        return;
      }
      picked = true;
      ctrl.click();
      try { input.focus(); } catch (e) {}
      const setter = Object.getOwnPropertyDescriptor(pWin.HTMLInputElement.prototype, "value")?.set;
      if (setter) setter.call(input, target); else input.value = target;
      input.dispatchEvent(new pWin.Event("input", { bubbles: true }));
      let otries = 0;
      const clickOpt = () => {
        otries++;
        const opts = Array.from(pDoc.querySelectorAll('li[role="option"], ul[role="listbox"] li'));
        const exact = opts.find(o => (o.textContent || "").trim().toUpperCase() === target);
        if (exact) {
          exact.dispatchEvent(new pWin.MouseEvent("mousedown", { bubbles: true, cancelable: true, view: pWin }));
          exact.click();
          showToast("Opened " + target + " in Workbench");
          ensureTabAfter(6);
          return;
        }
        if (otries < 16) {
          pWin.__bbmWbTimer = pWin.setTimeout(clickOpt, 60);
        } else {
          input.dispatchEvent(new pWin.KeyboardEvent("keydown", { key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true }));
          input.dispatchEvent(new pWin.KeyboardEvent("keyup", { key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true }));
          showToast("Opened " + target + " in Workbench");
          ensureTabAfter(6);
        }
      };
      pWin.__bbmWbTimer = pWin.setTimeout(clickOpt, 85);
    }
  };
  pWin.__bbmWbTimer = pWin.setTimeout(tick, 30);
}
function showCtxMenu(meta, x, y) {
  if (!meta) return;
  pop.style.display = "none";
  const tvUrl = meta.tv_url || ("https://in.tradingview.com/chart/?symbol=NSE:" + encodeURIComponent(meta.sym));
  const tvScrip = meta.tv || ("NSE:" + meta.sym);
  ctx.innerHTML =
    '<div class="ch"><b>' + esc(meta.sym) + '</b><span>' + esc(meta.ltp) + '</span></div>' +
    '<button class="ci" data-act="wb">🔬 Open in Chart Workbench</button>' +
    '<button class="ci" data-act="tv">📈 Open in TradingView</button>' +
    '<div class="sep"></div>' +
    '<button class="ci" data-act="cp_tv">📋 Copy ' + esc(tvScrip) + '</button>';
  ctx.style.display = "block";
  const pt = toP(x, y), vw = pWin.innerWidth || window.innerWidth, vh = pWin.innerHeight || window.innerHeight;
  const cw = ctx.offsetWidth || 226, ch = ctx.offsetHeight || 138;
  let l = pt.x + 2; if (l + cw > vw - 8) l = Math.max(8, vw - cw - 8);
  let t = pt.y + 2; if (t + ch > vh - 8) t = Math.max(8, vh - ch - 8);
  ctx.style.left = l + "px"; ctx.style.top = t + "px";
  ctx.querySelector('[data-act="wb"]').onclick = () => openInWorkbench(meta.sym);
  ctx.querySelector('[data-act="tv"]').onclick = () => { hideOverlays(); pWin.open(tvUrl, "_blank", "noopener"); };
  ctx.querySelector('[data-act="cp_tv"]').onclick = () => { hideOverlays(); copyText(tvScrip, tvScrip); };
}
function toP(x, y) {
  if (pWin === window) return { x, y };
  try { const fe = window.frameElement; if (fe) { const r = fe.getBoundingClientRect(); return { x: r.left + x, y: r.top + y }; } } catch (e) {}
  return { x, y };
}
function esc(s) { return String(s ?? "").replace(/[&<>"']/g, m => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m])); }
function renderLight4Pane(ch, W, H, smiMode) {
  if (!ch || !ch.bars || ch.bars.length < 4) return '<div style="width:'+W+'px;height:'+H+'px;display:flex;align-items:center;justify-content:center;color:#64748b;font-size:11px;">No candle data loaded</div>';
  const b = ch.bars, n = b.length, lp = 7, rp = 52, pw = W - lp - rp, step = pw / n, cx = i => lp + (i + 0.5) * step;
  const p1t = 13, p1h = Math.round(H * 0.455), p2t = p1t + p1h + 9, p2h = Math.round(H * 0.14), p3t = p2t + p2h + 9, p3h = Math.round(H * 0.14), p4t = p3t + p3h + 9, p4h = H - p4t - 18;
  let lo = Infinity, hi = -Infinity;
  for (const r of b) for (const k of [2,3,5,9]) if (r[k] !== null) { if (r[k] < lo) lo = r[k]; if (r[k] > hi) hi = r[k]; }
  const pd = Math.max(0.01, (hi - lo) * 0.06); lo -= pd; hi += pd;
  const yp = v => p1t + (hi - v) / (hi - lo) * p1h;
  const pth = (k, fn) => { let d = ""; for (let i = 0; i < n; i++) if (b[i][k] !== null) d += (d ? "L" : "M") + cx(i).toFixed(1) + "," + fn(b[i][k]).toFixed(1); return d; };
  const out = ['<svg viewBox="0 0 '+W+' '+H+'" style="width:100%;height:auto;max-width:'+W+'px;background:#fff;border:1px solid #e2e8f0;border-radius:8px;display:block;">'];
  const lastBar = b[n - 1];
  const lastC = (lastBar && lastBar[4] !== null) ? Number(lastBar[4]) : null;
  const lastO = (lastBar && lastBar[1] !== null) ? Number(lastBar[1]) : lastC;
  const ypLast = (lastC !== null && lastC >= lo && lastC <= hi) ? yp(lastC) : null;
  for (let g = 0; g <= 2; g++) {
    const y = p1t + p1h / 2 * g, pv = hi - (hi - lo) / 2 * g;
    out.push('<line x1="'+lp+'" y1="'+y.toFixed(1)+'" x2="'+(W-rp)+'" y2="'+y.toFixed(1)+'" stroke="#f1f5f9" stroke-width="0.7"/>');
    if (ypLast === null || Math.abs(y - ypLast) >= 10) {
      out.push('<text x="'+(W-rp+4)+'" y="'+(y+3).toFixed(1)+'" font-size="8" fill="#64748b">'+pv.toFixed(1)+'</text>');
    }
  }
  const fillB = (ka, kb, col) => {
    const a = [], c = [];
    for (let i = 0; i < n; i++) if (b[i][ka] !== null && b[i][kb] !== null) {
      a.push(cx(i).toFixed(1)+","+yp(b[i][ka]).toFixed(1));
      c.push(cx(i).toFixed(1)+","+yp(b[i][kb]).toFixed(1));
    }
    if (a.length < 2) return "";
    c.reverse();
    return '<polygon points="'+a.concat(c).join(" ")+'" fill="'+col+'"/>';
  };
  if (typeof SHOW_BB_FILL !== "undefined" && SHOW_BB_FILL) {
    out.push(fillB(5, 6, "rgba(16,185,129,0.14)"));
    out.push(fillB(6, 8, "rgba(124,58,237,0.13)"));
    out.push(fillB(8, 9, "rgba(244,63,94,0.14)"));
  }
  out.push('<path d="'+pth(5,yp)+'" fill="none" stroke="#047857" stroke-opacity="0.72" stroke-width="1.05"/>');
  out.push('<path d="'+pth(9,yp)+'" fill="none" stroke="#be123c" stroke-opacity="0.72" stroke-width="1.05"/>');
  out.push('<path d="'+pth(6,yp)+'" fill="none" stroke="#059669" stroke-width="1.3"/>');
  out.push('<path d="'+pth(8,yp)+'" fill="none" stroke="#e11d48" stroke-width="1.3"/>');
  out.push('<path d="'+pth(7,yp)+'" fill="none" stroke="#1d4ed8" stroke-width="1.35"/>');
  const cw = Math.max(1.5, step * 0.56);
  for (let i = 0; i < n; i++) {
    const r = b[i]; if (r[1] === null) continue;
    const x = cx(i), up = r[4] >= r[1];
    out.push('<line x1="'+x.toFixed(1)+'" y1="'+yp(r[2]).toFixed(1)+'" x2="'+x.toFixed(1)+'" y2="'+yp(r[3]).toFixed(1)+'" stroke="#1e293b" stroke-width="0.75"/>');
    const y1 = yp(Math.max(r[1], r[4])), y2 = yp(Math.min(r[1], r[4]));
    out.push('<rect x="'+(x-cw/2).toFixed(1)+'" y="'+y1.toFixed(1)+'" width="'+cw.toFixed(1)+'" height="'+Math.max(1, y2-y1).toFixed(1)+'" fill="'+(up?'#fff':'#334155')+'" stroke="#1e293b" stroke-width="0.65"/>');
  }
  if (ypLast !== null) {
    const lpCol = (lastC >= lastO) ? "#047857" : "#be123c";
    const lpTxt = (lastC >= 1000) ? lastC.toFixed(1) : lastC.toFixed(2);
    out.push('<line x1="'+lp+'" y1="'+ypLast.toFixed(1)+'" x2="'+(W-rp)+'" y2="'+ypLast.toFixed(1)+'" stroke="'+lpCol+'" stroke-dasharray="3,2.5" stroke-width="1.05" stroke-opacity="0.9"/>');
    out.push('<rect x="'+(W-rp+2)+'" y="'+(ypLast-6.5).toFixed(1)+'" width="48" height="13" rx="3" fill="'+lpCol+'"/>');
    out.push('<text x="'+(W-rp+26)+'" y="'+(ypLast+2.6).toFixed(1)+'" text-anchor="middle" font-size="7.3" font-weight="800" fill="#ffffff">'+lpTxt+'</text>');
  }
  if ((typeof SHOW_STRUCT === "undefined" || SHOW_STRUCT) && Array.isArray(ch.pins)) {
    const pins = ch.pins.slice(-10);
    for (const p of pins) {
      const bi = p[0], lvl = p[1], typ = p[2];
      if (bi < 0 || bi >= n || lvl === null) continue;
      const px = cx(bi), py = yp(lvl);
      if (typ === 1) {
        const yB = Math.max(p1t, py - 12);
        out.push('<rect x="'+(px-11).toFixed(1)+'" y="'+yB.toFixed(1)+'" width="22" height="10" rx="2.5" fill="#f4b6b6"/>');
        out.push('<text x="'+px.toFixed(1)+'" y="'+(yB+7.5).toFixed(1)+'" text-anchor="middle" font-size="6.3" font-weight="900" fill="#7f1d1d">MSH</text>');
      } else {
        const yB = Math.min(p1t + p1h - 10, py + 2);
        out.push('<rect x="'+(px-11).toFixed(1)+'" y="'+yB.toFixed(1)+'" width="22" height="10" rx="2.5" fill="#bbf7d0"/>');
        out.push('<text x="'+px.toFixed(1)+'" y="'+(yB+7.5).toFixed(1)+'" text-anchor="middle" font-size="6.3" font-weight="900" fill="#065f46">MSL</text>');
      }
    }
  }
  const mc = ch.mom === "Up Momentum" ? "#047857" : (ch.mom === "Down Momentum" ? "#be123c" : "#334155");
  out.push('<text x="'+(W-rp-3)+'" y="'+(p1t+8)+'" text-anchor="end" font-size="8" font-weight="800" fill="'+mc+'">'+esc(ch.mom)+'</text>');
  // P2 SM
  const p2pt = p2t + 10, p2ph = Math.max(18, p2h - 11), ys2 = v => p2pt + (100 - v) / 100 * p2ph;
  out.push('<line x1="'+lp+'" y1="'+(p2t-2)+'" x2="'+(W-rp)+'" y2="'+(p2t-2)+'" stroke="#e2e8f0" stroke-width="0.7"/>');
  out.push('<line x1="'+lp+'" y1="'+ys2(80).toFixed(1)+'" x2="'+(W-rp)+'" y2="'+ys2(80).toFixed(1)+'" stroke="#f23645" stroke-dasharray="2,2" stroke-width="0.6"/>');
  out.push('<line x1="'+lp+'" y1="'+ys2(20).toFixed(1)+'" x2="'+(W-rp)+'" y2="'+ys2(20).toFixed(1)+'" stroke="#089981" stroke-dasharray="2,2" stroke-width="0.6"/>');
  out.push('<path d="'+pth(10,ys2)+'" fill="none" stroke="#0284c7" stroke-width="1.15"/>');
  out.push('<path d="'+pth(11,ys2)+'" fill="none" stroke="#9333ea" stroke-width="1.05"/>');
  out.push('<text x="'+(lp+2)+'" y="'+(p2t+7)+'" font-size="7.5" font-weight="800" fill="#0f172a">SM <tspan fill="#0284c7">'+(ch.sm_str??'-')+'</tspan>/<tspan fill="#9333ea">'+(ch.sm_mtr??'-')+'</tspan> · RSI '+(ch.rsi21??'-')+'</text>');
  // P3 Dual Stoch MI
  const p3pt = p3t + 10, p3ph = Math.max(18, p3h - 11), ys3 = v => p3pt + (110 - v) / 220 * p3ph;
  out.push('<line x1="'+lp+'" y1="'+(p3t-2)+'" x2="'+(W-rp)+'" y2="'+(p3t-2)+'" stroke="#e2e8f0" stroke-width="0.7"/>');
  out.push('<line x1="'+lp+'" y1="'+ys3(0).toFixed(1)+'" x2="'+(W-rp)+'" y2="'+ys3(0).toFixed(1)+'" stroke="#94a3b8" stroke-width="0.6"/>');
  if (smiMode !== "Smooth (55,21,21)") {
    out.push('<path d="'+pth(13,ys3)+'" fill="none" stroke="#0284c7" stroke-width="1.1"/>');
    out.push('<path d="'+pth(14,ys3)+'" fill="none" stroke="#f59e0b" stroke-width="0.95"/>');
  }
  if (smiMode !== "Fast (21,3,3)") {
    out.push('<path d="'+pth(15,ys3)+'" fill="none" stroke="#9333ea" stroke-width="1.2"/>');
    out.push('<path d="'+pth(16,ys3)+'" fill="none" stroke="#e11d48" stroke-width="0.95"/>');
  }
  const _sfl = (typeof SMI_FAST_LBL !== "undefined" && SMI_FAST_LBL) ? "("+SMI_FAST_LBL+")" : "";
  const _ssl = (typeof SMI_SMOOTH_LBL !== "undefined" && SMI_SMOOTH_LBL) ? "("+SMI_SMOOTH_LBL+")" : "";
  out.push('<text x="'+(lp+2)+'" y="'+(p3t+7)+'" font-size="7.5" font-weight="800" fill="#0f172a">SMI F'+_sfl+':<tspan fill="#0284c7">'+(ch.smi_f??'-')+'</tspan> S'+_ssl+':<tspan fill="#9333ea">'+(ch.smi_s??'-')+'</tspan></text>');
  // P4 CRS
  const p4pt = p4t + 11, p4ph = Math.max(18, p4h - 11);
  out.push('<line x1="'+lp+'" y1="'+(p4t-2)+'" x2="'+(W-rp)+'" y2="'+(p4t-2)+'" stroke="#e2e8f0" stroke-width="0.7"/>');
  let rMn = Infinity, rMx = -Infinity;
  for (const r of b) for (const k of [17,18]) if (r[k] !== null) { if (r[k] < rMn) rMn = r[k]; if (r[k] > rMx) rMx = r[k]; }
  if (isFinite(rMn) && rMx > rMn) {
    const rpd = (rMx - rMn) * 0.14; rMn -= rpd; rMx += rpd;
    const ys4 = v => p4pt + (rMx - v) / (rMx - rMn) * p4ph;
    out.push('<path d="'+pth(18,ys4)+'" fill="none" stroke="#2962FF" stroke-width="1.0"/>');
    out.push('<path d="'+pth(17,ys4)+'" fill="none" stroke="#0f172a" stroke-width="1.15"/>');
  }
  out.push('<text x="'+(lp+2)+'" y="'+(p4t+7)+'" font-size="7.5" font-weight="800" fill="#0f172a">CRS50 <tspan fill="#0f172a">'+(ch.crs??'-')+'</tspan></text>');
  const tk = Math.max(1, Math.floor(n / 6));
  for (let i = 0; i < n; i += tk) {
    out.push('<text x="'+cx(i).toFixed(1)+'" y="'+(H-4)+'" text-anchor="middle" font-size="7.4" fill="#64748b">'+esc(b[i][0])+'</text>');
  }
  if ((n - 1) % tk > Math.floor(tk * 0.55)) {
    out.push('<text x="'+cx(n-1).toFixed(1)+'" y="'+(H-4)+'" text-anchor="middle" font-size="7.4" fill="#64748b">'+esc(b[n-1][0])+'</text>');
  }
  out.push('</svg>');
  return out.join("");
}
function showDeckPop(meta, ch, x, y, pinned) {
  if (!meta) return;
  const tfRaw = ch && ch.tf ? String(ch.tf).trim() : "";
  const tfChip = tfRaw ? ' <span style="background:#e0f2fe;color:#0369a1;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:800;">' + esc(tfRaw.toUpperCase() === "D" ? "1D" : (/^\d+$/.test(tfRaw) ? tfRaw + "m" : tfRaw)) + '</span>' : "";
  const tvUrl = meta.tv_url || ("https://in.tradingview.com/chart/?symbol=NSE:" + encodeURIComponent(meta.sym));
  const tvScrip = meta.tv || ("NSE:" + meta.sym);
  const closeHtml = pinned ? '<button type="button" class="xbtn" data-act="close" aria-label="Close">✕</button>' : '';
  const footHtml = pinned
    ? '<div class="f"><span>Trigger: <b>' + esc(meta.trg) + '</b> · Stop: <b>' + esc(meta.stp) + '</b> · Target: <b>' + esc(meta.tgt) + '</b></span></div>' +
      '<div class="acts">' +
      '<button type="button" class="abtn p" data-act="wb">🔬 Workbench</button>' +
      '<button type="button" class="abtn" data-act="tv">📈 TradingView</button>' +
      '<button type="button" class="abtn" data-act="cp">📋 Copy</button>' +
      '</div>'
    : '<div class="f"><span>Trigger: <b>' + esc(meta.trg) + '</b> · Stop: <b>' + esc(meta.stp) + '</b> · Target: <b>' + esc(meta.tgt) + '</b></span><span>Dbl-click: Workbench · Right-click: TV / Copy</span></div>';
  pop.classList.toggle("pinned", !!pinned);
  pop.innerHTML =
    '<div class="h"><span class="t">' + esc(meta.sym) + tfChip + ' · ' + esc(meta.ltp) + ' <span style="color:'+meta.pcol+'">'+esc(meta.pct)+'</span></span>' +
    '<span class="hr"><span class="m">' + esc(meta.tag) + ' · Score ' + meta.score + '</span>' + closeHtml + '</span></div>' +
    renderLight4Pane(ch, 540, 345, SMI_MODE) +
    footHtml;
  pop.style.display = "block";
  if (pinned) {
    centerDeckPop();
    const xBtn = pop.querySelector('[data-act="close"]');
    if (xBtn) xBtn.onclick = (ev) => { ev.stopPropagation(); hideOverlays(); };
    const wBtn = pop.querySelector('[data-act="wb"]');
    if (wBtn) wBtn.onclick = (ev) => { ev.stopPropagation(); openInWorkbench(meta.sym); };
    const tBtn = pop.querySelector('[data-act="tv"]');
    if (tBtn) tBtn.onclick = (ev) => { ev.stopPropagation(); hideOverlays(); pWin.open(tvUrl, "_blank", "noopener"); };
    const cBtn = pop.querySelector('[data-act="cp"]');
    if (cBtn) cBtn.onclick = (ev) => { ev.stopPropagation(); copyText(tvScrip, tvScrip); };
  } else {
    moveDeckPop(x, y);
  }
}
function centerDeckPop() {
  const vw = pWin.innerWidth || window.innerWidth, vh = pWin.innerHeight || window.innerHeight;
  const pw = pop.offsetWidth || Math.min(562, vw - 18), ph = pop.offsetHeight || 420;
  pop.style.left = Math.max(9, Math.round((vw - pw) / 2)) + "px";
  pop.style.top = Math.max(10, Math.round((vh - ph) / 2)) + "px";
}
function moveDeckPop(x, y) {
  if (pop.classList.contains("pinned")) return;
  const pt = toP(x, y), vw = pWin.innerWidth || window.innerWidth, vh = pWin.innerHeight || window.innerHeight;
  const pw = pop.offsetWidth || 562, ph = pop.offsetHeight || 400;
  let l = pt.x + 16; if (l + pw > vw - 10) l = Math.max(10, pt.x - pw - 16);
  let t = pt.y - ph * 0.42; if (t + ph > vh - 10) t = vh - ph - 10; if (t < 10) t = 10;
  pop.style.left = l + "px"; pop.style.top = t + "px";
}
function bindHover(selector) {
  let lastTouchTs = 0;
  let lastTapSym = "";
  let lastTapTs = 0;
  const isTouchDevice = () => (Date.now() - lastTouchTs) < 800;
  document.addEventListener("mousedown", (e) => {
    if (ctx.style.display === "block" && !ctx.contains(e.target)) ctx.style.display = "none";
    if (pop.classList.contains("pinned") && !pop.contains(e.target)) {
      const hit = e.target && e.target.closest ? e.target.closest(selector) : null;
      if (!hit) hideOverlays();
    }
  });
  document.querySelectorAll(selector).forEach(el => {
    const sym = el.getAttribute("data-sym") || (el.closest("[data-sym]") ? el.closest("[data-sym]").getAttribute("data-sym") : "");
    if (!sym) return;
    // Desktop mouse hover
    el.addEventListener("mouseenter", e => {
      if (isTouchDevice() || ctx.style.display === "block" || pop.classList.contains("pinned")) return;
      showDeckPop(META[sym], CHARTS[sym], e.clientX, e.clientY, false);
    });
    el.addEventListener("mousemove", e => {
      if (!isTouchDevice() && pop.style.display === "block" && !pop.classList.contains("pinned")) moveDeckPop(e.clientX, e.clientY);
    });
    el.addEventListener("mouseleave", () => {
      if (!pop.classList.contains("pinned")) pop.style.display = "none";
    });
    // Single-click blocked from opening Workbench / TradingView; double-click opens Workbench!
    el.addEventListener("click", e => {
      if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      e.stopPropagation();
    });
    el.addEventListener("dblclick", e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      e.stopPropagation();
      openInWorkbench(sym);
    });
    el.querySelectorAll("a").forEach(a => {
      a.addEventListener("click", e => {
        if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        e.stopPropagation();
      });
      a.addEventListener("dblclick", e => {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        e.stopPropagation();
        openInWorkbench(sym);
      });
    });
    // Desktop right-click context menu
    el.addEventListener("contextmenu", e => {
      e.preventDefault();
      e.stopPropagation();
      showCtxMenu(META[sym], e.clientX, e.clientY);
    });
    // Mobile / Tablet touch support: tap = preview chart (with Workbench/TV/Copy buttons), double-tap = Workbench, long-press = menu
    let tx = 0, ty = 0, moved = false, longFired = false, lpTimer = null;
    el.addEventListener("touchstart", e => {
      lastTouchTs = Date.now();
      const t0 = e.touches && e.touches[0];
      if (!t0) return;
      tx = t0.clientX; ty = t0.clientY; moved = false; longFired = false;
      clearTimeout(lpTimer);
      lpTimer = setTimeout(() => {
        if (!moved) {
          longFired = true;
          showCtxMenu(META[sym], tx, ty);
        }
      }, 550);
    }, { passive: true });
    el.addEventListener("touchmove", e => {
      const t0 = e.touches && e.touches[0];
      if (!t0) return;
      if (Math.abs(t0.clientX - tx) > 10 || Math.abs(t0.clientY - ty) > 10) {
        moved = true;
        clearTimeout(lpTimer);
      }
    }, { passive: true });
    el.addEventListener("touchcancel", () => { clearTimeout(lpTimer); }, { passive: true });
    el.addEventListener("touchend", e => {
      clearTimeout(lpTimer);
      lastTouchTs = Date.now();
      if (moved || longFired) return;
      e.preventDefault();
      const now = Date.now();
      if (lastTapSym === sym && (now - lastTapTs) < 380) {
        lastTapSym = ""; lastTapTs = 0;
        openInWorkbench(sym);
        return;
      }
      lastTapSym = sym; lastTapTs = now;
      showDeckPop(META[sym], CHARTS[sym], tx, ty, true);
    });
  });
}
"""


def _build_charts_and_meta(df: pd.DataFrame, candle_map: Dict[str, pd.DataFrame], df_bench: Optional[pd.DataFrame], cfg: Dict[str, Any]):
    b_ts = _ts_to_epoch_ns(df_bench["timestamp"]) if (df_bench is not None and not df_bench.empty) else None
    b_cl = df_bench["close"].to_numpy(dtype=float) if (df_bench is not None and not df_bench.empty) else None
    charts, meta = {}, {}
    for r in df.to_dict("records"):
        sym = str(r["Symbol"])
        pct = float(r.get("% CHG", 0) or 0)
        fv = lambda x: f"{float(x):,.2f}" if (x is not None and pd.notna(x)) else "—"
        tv_scrip = str(r.get("Tradingview Scrip", f"NSE:{sym},")).rstrip(",")
        tv_url = f"https://in.tradingview.com/chart/?symbol={tv_scrip}&interval={cfg['scan_tf']}"
        meta[sym] = {
            "sym": sym, "ltp": f"₹{float(r['LTP']):,.2f}", "pct": f"{pct:+.2f}%",
            "pcol": "#059669" if pct > 0 else ("#e11d48" if pct < 0 else "#64748b"),
            "tag": str(r.get("Tag", "—")), "score": int(r.get("Score", 0)),
            "trg": fv(r.get("Trigger")), "stp": fv(r.get("Stop")), "tgt": fv(r.get("Target")),
            "tv": tv_scrip, "tv_url": tv_url,
        }
        dc = candle_map.get(sym)
        if dc is not None and not dc.empty:
            pl = build_workbench_chart_data(
                dc, b_ts, b_cl, tf_label=cfg["scan_tf"],
                bb_len=cfg["bb_len"], bb_ma_type=cfg["bb_ma_type"],
                bb_outer_mult=cfg["bb_outer_mult"], bb_inner_mult=cfg["bb_inner_mult"],
                smi_fast=cfg.get("smi_fast", SMI_FAST), smi_smooth=cfg.get("smi_smooth", SMI_SMOOTH),
                max_bars=56,
            )
            if pl:
                charts[sym] = pl
    return charts, meta


@st.cache_data(show_spinner=False)
def _cached_cm_ohlc(path: str, mtime: float, bo_mode: str):
    return extract_cm_ohlc_from_bhavcopy(path, bo_mode=bo_mode)


@st.cache_data(show_spinner=False)
def _cached_fo_atm(path: str, mtime: float, _fo_df: pd.DataFrame, fo_len: int, exp_idx: int, bo_mode: str):
    return process_fo_bhavcopy(path, _fo_df, target_expiry_index=exp_idx, bo_mode=bo_mode)


def _get_shared_charts_and_meta(df: pd.DataFrame, candle_map: Dict[str, pd.DataFrame], df_bench: Optional[pd.DataFrame], cfg: Dict[str, Any], ver: int) -> Tuple[str, str]:
    """Compute & JSON-serialize hover charts + meta ONCE per data/parameter change (shared by ALL 4 tabs!)."""
    key = (
        ver, cfg["scan_tf"], cfg["bb_len"], cfg["bb_ma_type"],
        round(float(cfg["bb_outer_mult"]), 4), round(float(cfg["bb_inner_mult"]), 4),
        tuple(cfg.get("smi_fast", SMI_FAST)), tuple(cfg.get("smi_smooth", SMI_SMOOTH)),
        len(df),
    )
    if st.session_state.get("_shared_chart_key") == key and "_shared_chart_json" in st.session_state:
        return st.session_state["_shared_meta_json"], st.session_state["_shared_chart_json"]
    charts, meta = _build_charts_and_meta(df, candle_map, df_bench, cfg)
    m_js = json.dumps(meta, separators=(",", ":"))
    c_js = json.dumps(charts, separators=(",", ":"))
    st.session_state["_shared_chart_key"] = key
    st.session_state["_shared_meta_json"] = m_js
    st.session_state["_shared_chart_json"] = c_js
    return m_js, c_js


def _push_parent_chart_store(meta_json: str, charts_json: str) -> None:
    """Publish CHARTS & META once into window.parent memory so all 4 tab iframes stay tiny (~15 KB vs ~1.5 MB each!)."""
    components.html(
        f'<script>'
        f'const pw=(()=>{{try{{if(window.parent&&window.parent!==window&&window.parent.document)return window.parent;}}catch(e){{}}return window;}})();'
        f'pw.__bbmMeta={meta_json};pw.__bbmCharts={charts_json};'
        f'</script>',
        height=0,
    )


def _build_kanban_html(df: pd.DataFrame, cfg: Dict[str, Any]) -> Tuple[str, int]:
    """Full 4-Lane Action Kanban reading shared CHARTS & META from window.parent (instant!)."""
    lane_meta = [
        ("IGNITION", "🚀 Breakout / Ignition", "#059669"),
        ("MOMENTUM", "⚡ Active Momentum", "#0284c7"),
        ("COIL", "🌀 Inside-BB Coil", "#7c3aed"),
        ("EXTREME", "⚠️ Outer-BB Extreme", "#d97706"),
    ]
    max_cards = 0
    cols_html = []
    for lkey, ltitle, laccent in lane_meta:
        sub = df[df["Lane"] == lkey].sort_values("Score", ascending=False).head(18)
        max_cards = max(max_cards, len(sub))
        cards = []
        for r in sub.to_dict("records"):
            sym = str(r["Symbol"])
            tv = str(r.get("Tradingview Scrip", f"NSE:{sym},")).rstrip(",")
            tv_url = f"https://in.tradingview.com/chart/?symbol={tv}&interval={cfg['scan_tf']}"
            pct = float(r.get("% CHG", 0) or 0)
            pcol = "#059669" if pct > 0 else ("#e11d48" if pct < 0 else "#64748b")
            is_b = r["Bias"] == 1
            tbg = "#ecfdf5" if (lkey in ("IGNITION", "MOMENTUM") and is_b) else ("#fff1f2" if (lkey in ("IGNITION", "MOMENTUM") and not is_b) else ("#f5f3ff" if lkey == "COIL" else "#fffbeb"))
            ttx = "#047857" if (lkey in ("IGNITION", "MOMENTUM") and is_b) else ("#be123c" if (lkey in ("IGNITION", "MOMENTUM") and not is_b) else ("#6d28d9" if lkey == "COIL" else "#b45309"))
            lp = lambda txt, g, red: f'<span class="lp {"g" if g else ("r" if red else "")}">{txt}</span>'
            lamps = (
                lp("BBM", r["bbm_dir"] == 1, r["bbm_dir"] == -1)
                + lp("SM", bool(r["sm_bull"]), (not bool(r["sm_bull"])) and pd.notna(r.get("Meter")))
                + lp("SMI", bool(r["smi_dual_bull"]), bool(r["smi_dual_bear"]))
                + lp("CRS", bool(r["crs_bull"]), (not bool(r["crs_bull"])) and bool(r["has_crs"]))
            )
            rr_v = r.get("R:R Ratio")
            rr_s = f"R:R {float(rr_v):.1f}x" if (rr_v is not None and pd.notna(rr_v) and math.isfinite(float(rr_v))) else "R:R —"
            box_s = f"Box {r['Box Tight%']:.1f}%" if pd.notna(r.get("Box Tight%")) else f"BW {r.get('BB Width%','—')}%"
            z_s = f"{r['Z-Score']:+.2f}σ" if pd.notna(r.get("Z-Score")) else "—"
            cards.append(
                f'<a class="card" data-sym="{html_lib.escape(sym)}" href="{tv_url}" target="_blank" rel="noopener">'
                f'<div class="top"><span class="sym">{html_lib.escape(sym)}</span><span class="tag" style="background:{tbg};color:{ttx};">{html_lib.escape(str(r["Tag"]))}</span></div>'
                f'<div class="pr"><span>₹{float(r["LTP"]):,.2f}</span><span style="color:{pcol};font-weight:800;">{pct:+.2f}%</span></div>'
                f'{_mini_2bb_strip_svg(r, cfg["bb_outer_mult"], cfg["bb_inner_mult"], 250, 20)}'
                f'<div class="lamps">{lamps}<span class="lp a">RSI {r.get("RSI(21)","—")}</span></div>'
                f'<div class="mt"><span>{z_s} · {box_s}</span><span>{rr_s} · <b>{int(r["Score"])}</b></span></div>'
                f'</a>'
            )
        empty = '<div style="font-size:11.5px;color:#94a3b8;padding:12px 4px;text-align:center;">No symbols</div>' if not cards else "".join(cards)
        cols_html.append(
            f'<div class="lane"><div class="lh" style="border-top:3px solid {laccent};color:{laccent};">'
            f'<span>{ltitle}</span><span class="cnt">{len(sub)}</span></div>{empty}</div>'
        )
    height_px = max(320, 90 + max_cards * 136)
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;background:transparent;color:#0f172a;}}
.grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;align-items:start;padding:2px;}}
.lh{{display:flex;justify-content:space-between;align-items:center;padding:8px 11px;border-radius:10px;border:1px solid #e2e8f0;background:#fff;font-size:11px;font-weight:900;letter-spacing:.04em;text-transform:uppercase;margin-bottom:9px;box-shadow:0 1px 3px rgba(15,23,42,0.04);}}
.cnt{{padding:1px 7px;border-radius:999px;background:#f1f5f9;color:#334155;font-size:10.5px;}}
.card{{display:block;text-decoration:none;background:#fff;border:1px solid #e2e8f0;border-radius:11px;padding:10px 11px;margin-bottom:9px;box-shadow:0 2px 5px rgba(15,23,42,0.04);transition:border-color .12s,box-shadow .12s,transform .12s;cursor:pointer;}}
.card:hover{{border-color:#0284c7;box-shadow:0 6px 16px rgba(2,132,199,0.13);transform:translateY(-1px);}}
.top{{display:flex;justify-content:space-between;align-items:baseline;gap:6px;}}
.sym{{font-size:13.2px;font-weight:900;color:#0f172a;}}
.tag{{font-size:9.3px;font-weight:900;padding:1.5px 6px;border-radius:999px;white-space:nowrap;}}
.pr{{display:flex;justify-content:space-between;font-size:11.6px;color:#334155;font-weight:700;margin:3px 0 5px;font-variant-numeric:tabular-nums;}}
.lamps{{display:flex;gap:3.5px;margin-top:6px;flex-wrap:wrap;}}
.lp{{font-size:9.2px;font-weight:800;padding:1.5px 5px;border-radius:4px;border:1px solid #e2e8f0;background:#f8fafc;color:#94a3b8;}}
.lp.g{{background:#ecfdf5;border-color:#6ee7b7;color:#047857;}}
.lp.r{{background:#fff1f2;border-color:#fda4af;color:#be123c;}}
.lp.a{{background:#fffbeb;border-color:#fcd34d;color:#b45309;}}
.mt{{display:flex;justify-content:space-between;font-size:10px;color:#64748b;font-weight:700;margin-top:6px;font-variant-numeric:tabular-nums;}}
</style></head><body><div class="grid">{"".join(cols_html)}</div>
<script>
const SMI_MODE = {json.dumps(cfg.get('smi_mode', 'Fast (21,3,3)'))};
const SMI_FAST_LBL = {json.dumps(",".join(str(x) for x in cfg.get('smi_fast', SMI_FAST)))};
const SMI_SMOOTH_LBL = {json.dumps(",".join(str(x) for x in cfg.get('smi_smooth', SMI_SMOOTH)))};
const SHOW_STRUCT = {json.dumps(bool(cfg.get('show_struct_hover', True)))};
const SHOW_BB_FILL = {json.dumps(bool(cfg.get('show_bb_fill_hover', False)))};
{_HOVER_PORTAL_JS}
const META = pWin.__bbmMeta || {{}};
const CHARTS = pWin.__bbmCharts || {{}};
bindHover(".card");
</script></body></html>"""
    return doc, height_px


# =====================================================================
# AUTH & DATA LOAD HELPERS (Reusing broker_api.py & nse_data.py)
# =====================================================================
def _key_col(provider: str) -> str:
    return "upstox_key" if provider == "Upstox" else ("aliceblue_key" if provider == "AliceBlue" else "definedge_key")


def _get_auth():
    creds = load_api_creds()
    prov = st.session_state.get("api_provider") or creds.get("provider") or "Upstox"
    st.session_state["api_provider"] = prov
    tok = (
        (st.session_state.get("upstox_token") or creds.get("upstox_token", "")) if prov == "Upstox"
        else ((st.session_state.get("aliceblue_session") or creds.get("aliceblue_session", "")) if prov == "AliceBlue"
              else (st.session_state.get("definedge_session") or creds.get("definedge_session", "")))
    )
    ws = (st.session_state.get("definedge_ws_creds") or creds.get("definedge_ws_creds")) if prov == "Definedge" else None
    return prov, tok, ws, creds


def _handle_ab_oauth() -> None:
    ac = st.query_params.get("authCode") or st.query_params.get("auth_code") or st.query_params.get("code")
    if not ac:
        return
    ac = ac[0] if isinstance(ac, list) else ac
    creds = load_api_creds()
    uid = st.session_state.get("ab_user_id") or creds.get("ab_user_id", "")
    sec = st.session_state.get("ab_api_secret") or creds.get("ab_api_secret", "")
    if uid and sec:
        res, _ = login_aliceblue_get_session(uid, ac, sec)
        if res and res.get("user_session"):
            st.session_state["aliceblue_session"] = res["user_session"]
            creds.update({"provider": "AliceBlue", "aliceblue_session": res["user_session"], "ab_user_id": uid, "ab_api_secret": sec})
            save_api_creds(creds)
            try:
                st.query_params.clear()
            except Exception:
                pass


def _group_syms(sel: str, fo_df: pd.DataFrame) -> List[str]:
    if sel == "All F&O":
        if not fo_df.empty and "underlying_symbol" in fo_df.columns:
            return sorted(fo_df["underlying_symbol"].dropna().astype(str).str.upper().str.strip().unique().tolist())
        seen = []
        for l in STOCK_GROUPS.values():
            for s in l:
                if s not in seen:
                    seen.append(s)
        return seen
    return list(STOCK_GROUPS.get(sel, []))


def _load_bench(idx_df, scan_tf, bo_mode, prov, tok, refresh=False):
    ck = f"{prov}_{scan_tf}_{bo_mode}"
    if not refresh and st.session_state.get("_bk") == ck and st.session_state.get("_bdf") is not None:
        return st.session_state["_bdf"]
    bi = resolve_benchmark_instrument(idx_df)
    if not bi or not tok:
        return None
    bm = fetch_candles_batch([bi], tok, provider=prov, scan_tf=scan_tf, bo_mode=bo_mode, max_back_days=2)
    dfb = bm.get("NIFTY")
    if dfb is not None and not dfb.empty:
        st.session_state["_bk"], st.session_state["_bdf"] = ck, dfb
    return dfb


def _scan_symbols(insts, cfg, prov, tok, ws, cm_ohlc, df_bench, label="stocks", live=False) -> pd.DataFrame:
    if not insts:
        return pd.DataFrame()
    kc = _key_col(prov)
    ck, mk = f"_cm_{label}", f"_cmeta_{label}"
    sig = (prov, cfg["scan_tf"], cfg["bo_period"])
    cmap = st.session_state.get(ck, {})
    if st.session_state.get(mk) != sig:
        cmap = {}
    ltp_c = load_ltp_cache()
    if tok and (live or not cmap):
        if live:
            lm = fetch_ltp([i[kc] for i in insts if i.get(kc)], tok, provider=prov, ws_creds=ws)
            if lm:
                ltp_c.update(lm)
                save_ltp_cache(lm)
        missing = [i for i in insts if i["symbol"] not in cmap]
        if missing:
            with st.spinner(f"Loading {len(missing)} {label} candles..."):
                cmap.update(fetch_candles_batch(missing, tok, provider=prov, scan_tf=cfg["scan_tf"], bo_mode=cfg["bo_period"], max_back_days=3))
            st.session_state[f"_cm_ver_{label}"] = int(st.session_state.get(f"_cm_ver_{label}", 0)) + 1
        elif live:
            cmap = fetch_intraday_update_batch(insts, cmap, tok, provider=prov, scan_tf=cfg["scan_tf"])
            st.session_state[f"_cm_ver_{label}"] = int(st.session_state.get(f"_cm_ver_{label}", 0)) + 1
        st.session_state[ck], st.session_state[mk] = cmap, sig
    ver = int(st.session_state.get(f"_cm_ver_{label}", 0))
    scan_key = (
        label, ver, sig, tuple(i["symbol"] for i in insts),
        cfg["bb_len"], cfg["bb_ma_type"],
        round(float(cfg["bb_outer_mult"]), 4), round(float(cfg["bb_inner_mult"]), 4),
        cfg["bo_period"], round(float(cfg["bo_body"]), 4),
        round(float(cfg["rsi_lo"]), 2), round(float(cfg["rsi_hi"]), 2),
        round(float(cfg["sqz_thr"]), 2),
        tuple(cfg["smi_fast"]), tuple(cfg["smi_smooth"]),
    )
    if not live and st.session_state.get(f"_scan_key_{label}") == scan_key and f"_scan_df_{label}" in st.session_state:
        return st.session_state[f"_scan_df_{label}"]
    rows = []
    for inst in insts:
        sym = inst["symbol"]
        lp = ltp_c.get(inst.get(kc, ""))
        dc = cmap.get(sym)
        if dc is not None and not dc.empty:
            r = analyze_symbol_from_candles(
                sym, dc, df_bench=df_bench, scan_tf=cfg["scan_tf"],
                bb_len=cfg["bb_len"], bb_ma_type=cfg["bb_ma_type"],
                bb_outer_mult=cfg["bb_outer_mult"], bb_inner_mult=cfg["bb_inner_mult"],
                bo_period=cfg["bo_period"], bo_candle_size=cfg["bo_body"],
                rsi_sweet_low=cfg["rsi_lo"], rsi_sweet_high=cfg["rsi_hi"],
                sqz_pct_thr=cfg["sqz_thr"],
                smi_fast=cfg["smi_fast"], smi_smooth=cfg["smi_smooth"],
                live_ltp=lp,
            )
        else:
            o = cm_ohlc.get(sym, {})
            r = analyze_symbol_from_ohlc(sym, lp or o.get("last_price") or o.get("cur_close") or 0.0, o.get("prev_day_close"), o.get("bo_prev_h"), o.get("bo_prev_l"))
        if r.get("HasData"):
            r["Tradingview Scrip"] = f"NSE:{inst.get('nse_symbol', sym).replace(' ', '_')},"
            r["upstox_key"] = inst.get("upstox_key", "")
            r["definedge_key"] = inst.get("definedge_key", "")
            r["aliceblue_key"] = inst.get("aliceblue_key", "")
            rows.append(r)
    res_df = pd.DataFrame(rows) if rows else pd.DataFrame()
    st.session_state[f"_scan_key_{label}"] = scan_key
    st.session_state[f"_scan_df_{label}"] = res_df
    return res_df


def _scan_fo(df_fo, cfg, prov, tok, ws, df_bench, live=False) -> pd.DataFrame:
    if df_fo.empty:
        return pd.DataFrame()
    kc = _key_col(prov)
    sig = (prov, cfg["scan_tf"], cfg["bo_period"])
    cmap = st.session_state.get("_fo_cm", {})
    if st.session_state.get("_fo_meta") != sig:
        cmap = {}
    ltp_c = load_ltp_cache()
    insts = [{"symbol": str(r[kc]), "upstox_key": str(r.get("upstox_key", "")), "definedge_key": str(r.get("definedge_key", "")), "aliceblue_key": str(r.get("aliceblue_key", ""))} for r in df_fo.to_dict("records") if r.get(kc)]
    missing = [i for i in insts if i["symbol"] not in cmap]
    if tok and (live or missing):
        if live:
            lm = fetch_ltp([i["symbol"] for i in insts], tok, provider=prov, ws_creds=ws)
            if lm:
                ltp_c.update(lm)
                save_ltp_cache(lm)
        if missing:
            with st.spinner(f"Loading {len(missing)} option contracts..."):
                cmap.update(fetch_candles_batch(missing, tok, provider=prov, scan_tf=cfg["scan_tf"], bo_mode=cfg["bo_period"], max_back_days=2))
            st.session_state["_fo_ver"] = int(st.session_state.get("_fo_ver", 0)) + 1
        elif live:
            cmap = fetch_intraday_update_batch(insts, cmap, tok, provider=prov, scan_tf=cfg["scan_tf"])
            st.session_state["_fo_ver"] = int(st.session_state.get("_fo_ver", 0)) + 1
        st.session_state["_fo_cm"], st.session_state["_fo_meta"] = cmap, sig
    fo_ver = int(st.session_state.get("_fo_ver", 0))
    fo_key = (
        fo_ver, sig, tuple(i["symbol"] for i in insts),
        cfg["bb_len"], cfg["bb_ma_type"],
        round(float(cfg["bb_outer_mult"]), 4), round(float(cfg["bb_inner_mult"]), 4),
        cfg["bo_period"], round(float(cfg["bo_body"]), 4),
        round(float(cfg["rsi_lo"]), 2), round(float(cfg["rsi_hi"]), 2),
        round(float(cfg["sqz_thr"]), 2),
        tuple(cfg["smi_fast"]), tuple(cfg["smi_smooth"]),
    )
    if not live and st.session_state.get("_fo_scan_key") == fo_key and "_fo_scan_df" in st.session_state:
        return st.session_state["_fo_scan_df"]
    rows = []
    for r0 in df_fo.to_dict("records"):
        k = str(r0.get(kc, ""))
        dc = cmap.get(k)
        lp = ltp_c.get(k)
        if dc is not None and not dc.empty:
            r = analyze_symbol_from_candles(
                str(r0["Symbol"]), dc, df_bench=df_bench, scan_tf=cfg["scan_tf"],
                bb_len=cfg["bb_len"], bb_ma_type=cfg["bb_ma_type"],
                bb_outer_mult=cfg["bb_outer_mult"], bb_inner_mult=cfg["bb_inner_mult"],
                bo_period=cfg["bo_period"], bo_candle_size=cfg["bo_body"],
                rsi_sweet_low=cfg["rsi_lo"], rsi_sweet_high=cfg["rsi_hi"],
                sqz_pct_thr=cfg["sqz_thr"],
                smi_fast=cfg["smi_fast"], smi_smooth=cfg["smi_smooth"],
                live_ltp=lp,
            )
        else:
            r = analyze_symbol_from_ohlc(str(r0["Symbol"]), lp or r0.get("LastPrice") or r0.get("CurClose") or 0.0, r0.get("PrevDayClose"), r0.get("BO_PrevHigh"), r0.get("BO_PrevLow"))
        if r.get("HasData"):
            for col in ("OptionType", "StrikePrice", "ExpiryDate", "Lot Size", "Tradingview Scrip", "upstox_key", "definedge_key", "aliceblue_key"):
                if col in r0:
                    r[col] = r0[col]
            rows.append(r)
    res_df = pd.DataFrame(rows) if rows else pd.DataFrame()
    st.session_state["_fo_scan_key"] = fo_key
    st.session_state["_fo_scan_df"] = res_df
    return res_df


# =====================================================================
# LEFT SIDEBAR (Minimal Settings & Broker Auth — Collapsed by Default!)
# =====================================================================
def _render_sidebar(prov: str, tok: str, creds: Dict[str, Any]) -> Dict[str, Any]:
    with st.sidebar:
        st.markdown("### ⚡ MomentumDesk Settings & API")
        p_sel = st.selectbox("Broker", ["Upstox", "Definedge", "AliceBlue"], index=["Upstox", "Definedge", "AliceBlue"].index(prov), key="dk_prov")
        if p_sel != prov:
            st.session_state["api_provider"] = p_sel
            creds["provider"] = p_sel
            save_api_creds(creds)
            st.rerun()
        if p_sel == "Upstox":
            ut = st.text_input("Access Token", value=creds.get("upstox_token", ""), type="password", key="dk_upx")
            if st.button("Save Token", use_container_width=True):
                st.session_state["upstox_token"] = ut.strip()
                creds.update({"provider": "Upstox", "upstox_token": ut.strip()})
                save_api_creds(creds)
                st.rerun()
        elif p_sel == "Definedge":
            at = st.text_input("API Token", value=creds.get("definedge_api_token", ""), key="dk_dt")
            asec = st.text_input("API Secret", value=creds.get("definedge_api_secret", ""), type="password", key="dk_ds")
            if st.button("1. Send OTP", use_container_width=True):
                ot, msg = login_definedge_step1(at, asec)
                if ot:
                    st.session_state["dk_ot"] = ot
                    creds.update({"definedge_api_token": at, "definedge_api_secret": asec})
                    save_api_creds(creds)
                    st.success(msg)
                else:
                    st.error(msg)
            oi = st.text_input("OTP", key="dk_oi")
            if st.button("2. Verify OTP", use_container_width=True):
                res, msg = login_definedge_step2(at, asec, st.session_state.get("dk_ot", ""), oi)
                if res and res.get("api_session_key"):
                    st.session_state["definedge_session"] = res["api_session_key"]
                    st.session_state["definedge_ws_creds"] = res
                    creds.update({"provider": "Definedge", "definedge_session": res["api_session_key"], "definedge_ws_creds": res})
                    save_api_creds(creds)
                    st.rerun()
                else:
                    st.error(msg)
        else:
            uid = st.text_input("User ID", value=creds.get("ab_user_id", ""), key="dk_au")
            appc = st.text_input("App Code", value=creds.get("ab_app_code", ""), key="dk_aa")
            asec = st.text_input("API Secret", value=creds.get("ab_api_secret", ""), type="password", key="dk_as")
            if appc:
                st.link_button("AliceBlue Login", get_aliceblue_login_url(appc), use_container_width=True)
            ac = st.text_input("Auth Code", key="dk_ac")
            if st.button("Connect AliceBlue", use_container_width=True):
                res, msg = login_aliceblue_get_session(uid, ac, asec)
                if res and res.get("user_session"):
                    st.session_state["aliceblue_session"] = res["user_session"]
                    creds.update({"provider": "AliceBlue", "aliceblue_session": res["user_session"], "ab_user_id": uid, "ab_app_code": appc, "ab_api_secret": asec})
                    save_api_creds(creds)
                    st.rerun()
                else:
                    st.error(msg)

        st.caption(f"API Status: {'🟢 Connected' if tok else '⚪ Offline'}")
        st.markdown("---")
        st.markdown("#### 🗂️ Data Files")
        meta = load_meta()
        fo_ok = os.path.exists(FILES["FO_Bhavcopy"]) and os.path.getsize(FILES["FO_Bhavcopy"]) > 100
        cm_ok = os.path.exists(FILES["CM_Bhavcopy"]) and os.path.getsize(FILES["CM_Bhavcopy"]) > 100
        nse_ok = bool(meta.get("NSE_JSON"))
        _ok = '<span style="display:inline-flex;align-items:center;justify-content:center;width:15px;height:15px;border-radius:999px;background:#059669;color:#fff;font-size:10px;font-weight:900;margin-left:6px;">✓</span>'
        _wn = '<span style="color:#d97706;font-size:11px;margin-left:6px;">●</span>'
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;padding:3px 0;font-size:0.78rem;"><span>NSE.json</span><span><b>{html_lib.escape(str(meta.get("NSE_JSON", "Missing")))}</b>{_ok if nse_ok else _wn}</span></div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;padding:3px 0;font-size:0.78rem;"><span>FO Bhav</span><span><b>{html_lib.escape(str(meta.get("FO_Bhav", "Missing")))}</b>{_ok if fo_ok else _wn}</span></div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;padding:3px 0;margin-bottom:6px;font-size:0.78rem;"><span>CM Bhav</span><span><b>{html_lib.escape(str(meta.get("CM_Bhav", "Missing")))}</b>{_ok if cm_ok else _wn}</span></div>',
            unsafe_allow_html=True,
        )

        if st.button("🔄 Update NSE.json", use_container_width=True):
            with st.spinner("Downloading NSE.json..."):
                ok, msg = download_nse_json()
            if ok:
                st.success(msg)
            else:
                st.error(msg)

        def _autosave_upload(default_seg: str, label: str, wkey: str, skey: str) -> None:
            up = st.file_uploader(label, type=["csv", "zip"], accept_multiple_files=True, key=wkey)
            if not up:
                st.session_state.pop(skey, None)
                return
            files = up if isinstance(up, list) else [up]
            sig = tuple(getattr(f, "file_id", getattr(f, "name", "")) for f in files)
            if st.session_state.get(skey) == sig:
                return
            raw_bytes, disp = process_uploaded_files(up)
            if not raw_bytes:
                st.error("Could not parse valid CSV/ZIP data from the uploaded file.")
                return
            target_seg = default_seg
            try:
                import io as _io
                _peek = pd.read_csv(_io.BytesIO(raw_bytes), nrows=5)
                if "Sgmt" in _peek.columns:
                    sg_vals = _peek["Sgmt"].dropna().astype(str).str.upper().str.strip().unique().tolist()
                    if "FO" in sg_vals:
                        target_seg = "FO"
                    elif "CM" in sg_vals:
                        target_seg = "CM"
                elif "FinInstrmTp" in _peek.columns:
                    tp_vals = _peek["FinInstrmTp"].dropna().astype(str).str.upper().str.strip().unique().tolist()
                    if any(v in ("STF", "STO", "IDF", "IDO") for v in tp_vals):
                        target_seg = "FO"
                    elif "STK" in tp_vals:
                        target_seg = "CM"
            except Exception:
                pass
            os.makedirs("data", exist_ok=True)
            with open(FILES["FO_Bhavcopy"] if target_seg == "FO" else FILES["CM_Bhavcopy"], "wb") as f:
                f.write(raw_bytes)
            save_meta(f"{target_seg}_Bhav", disp or "Uploaded")
            st.session_state[skey] = sig
            st.toast(f"{target_seg} Bhavcopy saved ({disp or 'Uploaded'})", icon="✅")
            st.rerun()

        today_ist = get_ist_now().date()
        default_d = today_ist - timedelta(days=1)

        if st.checkbox("Options", value=False, key="dk_chk_fo"):
            c_d, c_b = st.columns([1.35, 1.0], vertical_alignment="center")
            fo_pick = c_d.date_input("F&O Date", value=default_d, max_value=today_ist, key="dk_fo_d", label_visibility="collapsed")
            if c_b.button("📥 Fetch", key="dk_fo_fetch", use_container_width=True):
                with st.spinner("Fetching F&O Bhavcopy..."):
                    _, raw_b, d_iso = fetch_single_nse_bhavcopy(fo_pick, segment="FO")
                if raw_b:
                    os.makedirs("data", exist_ok=True)
                    with open(FILES["FO_Bhavcopy"], "wb") as f:
                        f.write(raw_b)
                    save_meta("FO_Bhav", d_iso)
                    st.success(f"F&O saved: {d_iso}")
                    st.rerun()
                else:
                    st.error("No F&O Bhavcopy found for that date.")
            with st.expander("Fetch F&O Date Range", expanded=False):
                fo_rng = st.date_input("F&O Range", value=(today_ist - timedelta(days=7), default_d), max_value=today_ist, key="dk_fo_rng", label_visibility="collapsed")
                if st.button("📥 Fetch F&O Range", key="dk_fo_rng_btn", use_container_width=True):
                    if isinstance(fo_rng, (list, tuple)) and len(fo_rng) == 2:
                        with st.spinner("Fetching F&O range..."):
                            raw_b, disp, err = fetch_nse_bhavcopy_range(fo_rng[0], fo_rng[1], segment="FO")
                        if raw_b:
                            os.makedirs("data", exist_ok=True)
                            with open(FILES["FO_Bhavcopy"], "wb") as f:
                                f.write(raw_b)
                            save_meta("FO_Bhav", disp)
                            st.success(f"F&O saved: {disp}")
                            st.rerun()
                        else:
                            st.error(err or "No F&O files found.")
                    else:
                        st.warning("Pick both start and end dates.")
            _autosave_upload("FO", "Upload F&O CSV / ZIP", "dk_fo_up", "_dk_fo_up_sig")

        if st.checkbox("Spot", value=False, key="dk_chk_cm"):
            c_d, c_b = st.columns([1.35, 1.0], vertical_alignment="center")
            cm_pick = c_d.date_input("CM Date", value=default_d, max_value=today_ist, key="dk_cm_d", label_visibility="collapsed")
            if c_b.button("📥 Fetch", key="dk_cm_fetch", use_container_width=True):
                with st.spinner("Fetching CM Bhavcopy..."):
                    _, raw_b, d_iso = fetch_single_nse_bhavcopy(cm_pick, segment="CM")
                if raw_b:
                    os.makedirs("data", exist_ok=True)
                    with open(FILES["CM_Bhavcopy"], "wb") as f:
                        f.write(raw_b)
                    save_meta("CM_Bhav", d_iso)
                    st.success(f"CM saved: {d_iso}")
                    st.rerun()
                else:
                    st.error("No CM Bhavcopy found for that date.")
            with st.expander("Fetch CM Date Range", expanded=False):
                cm_rng = st.date_input("CM Range", value=(today_ist - timedelta(days=7), default_d), max_value=today_ist, key="dk_cm_rng", label_visibility="collapsed")
                if st.button("📥 Fetch CM Range", key="dk_cm_rng_btn", use_container_width=True):
                    if isinstance(cm_rng, (list, tuple)) and len(cm_rng) == 2:
                        with st.spinner("Fetching CM range..."):
                            raw_b, disp, err = fetch_nse_bhavcopy_range(cm_rng[0], cm_rng[1], segment="CM")
                        if raw_b:
                            os.makedirs("data", exist_ok=True)
                            with open(FILES["CM_Bhavcopy"], "wb") as f:
                                f.write(raw_b)
                            save_meta("CM_Bhav", disp)
                            st.success(f"CM saved: {disp}")
                            st.rerun()
                        else:
                            st.error(err or "No CM files found.")
                    else:
                        st.warning("Pick both start and end dates.")
            _autosave_upload("CM", "Upload CM CSV / ZIP", "dk_cm_up", "_dk_cm_up_sig")

        st.markdown("---")
        st.markdown("#### BBM & Engine Tuning")
        u_c1, u_c2 = st.columns([1.65, 1.0])
        scope_opts = ["All F&O"] + list(STOCK_GROUPS.keys())
        scope = u_c1.selectbox("Universe", scope_opts, index=0, key="dk_scope_sb")
        scan_tf = u_c2.selectbox("TF", SCAN_TF_OPTIONS, index=SCAN_TF_OPTIONS.index("15"), key="dk_tf_sb")
        _cf_k = int(st.session_state.get("dk_smif_k", SMI_FAST[0]))
        _cf_d = int(st.session_state.get("dk_smif_d", SMI_FAST[1]))
        _cf_e = int(st.session_state.get("dk_smif_e", SMI_FAST[2]))
        _cs_k = int(st.session_state.get("dk_smis_k", SMI_SMOOTH[0]))
        _cs_d = int(st.session_state.get("dk_smis_d", SMI_SMOOTH[1]))
        _cs_e = int(st.session_state.get("dk_smis_e", SMI_SMOOTH[2]))
        smi_mode = st.selectbox(
            "Stoch MI Profile",
            list(SMI_PROFILES.keys()),
            index=0,  # Default: Fast
            format_func=lambda k: (
                "Fast" if k == "Fast (21,3,3)"
                else ("Smooth" if k == "Smooth (55,21,21)" else "Dual (Both)")
            ),
            key="dk_smi_mode_sb",
        )
        sf_k, sf_d, sf_e = _cf_k, _cf_d, _cf_e
        if smi_mode != "Smooth (55,21,21)":
            st.caption("Fast Stoch MI (K · D · EMA)")
            fc1, fc2, fc3 = st.columns(3)
            sf_k = int(fc1.number_input("K", 1, 200, _cf_k, 1, key="dk_smif_k"))
            sf_d = int(fc2.number_input("D", 1, 200, _cf_d, 1, key="dk_smif_d"))
            sf_e = int(fc3.number_input("EMA", 1, 200, _cf_e, 1, key="dk_smif_e"))
        ss_k, ss_d, ss_e = _cs_k, _cs_d, _cs_e
        if smi_mode != "Fast (21,3,3)":
            st.caption("Smooth Stoch MI (K · D · EMA)")
            sc1, sc2, sc3 = st.columns(3)
            ss_k = int(sc1.number_input("K", 1, 200, _cs_k, 1, key="dk_smis_k"))
            ss_d = int(sc2.number_input("D", 1, 200, _cs_d, 1, key="dk_smis_d"))
            ss_e = int(sc3.number_input("EMA", 1, 200, _cs_e, 1, key="dk_smis_e"))
        show_struct_hover = st.checkbox(
            "Show MSH / MSL on Chart",
            value=True,
            key="dk_show_struct_hover",
        )
        show_bb_fill_hover = st.checkbox(
            "BB Filled Cloud on Chart",
            value=False,
            key="dk_bb_fill_hover",
        )
        bb_ma = st.selectbox("BB MA Type", MA_TYPES, index=MA_TYPES.index("SMMA (RMA)"), key="dk_ma")
        c1, c2 = st.columns(2)
        bb_len = c1.number_input("BB Len", 5, 100, BB_LEN, key="dk_bl")
        sqz_thr = c2.number_input("Sqz %ile", 5.0, 50.0, 20.0, 5.0, key="dk_sqz")
        c3, c4 = st.columns(2)
        bb_out = c3.number_input("Outer σ", 0.5, 5.0, BB_MULT_OUTER, 0.1, key="dk_out")
        bb_in = c4.number_input("Inner σ", 0.1, 3.0, BB_MULT_INNER, 0.1, key="dk_in")
        c5, c6 = st.columns(2)
        rsi_lo = c5.number_input("RSI Low", 30.0, 70.0, RSI21_SWEET_LOW, 1.0, key="dk_rlo")
        rsi_hi = c6.number_input("RSI High", 40.0, 85.0, RSI21_SWEET_HIGH, 1.0, key="dk_rhi")
        c7, c8 = st.columns(2)
        bo_p = c7.selectbox("BO Period", PERIOD_OPTIONS, index=0, key="dk_bop")
        bo_b = c8.number_input("Body %", 0.0, 5.0, 0.33, 0.05, key="dk_bob")
        c9, c10 = st.columns(2)
        min_ltp = c9.number_input("Min LTP ₹", 0.0, 50000.0, 1500.0, 100.0, format="%.0f", key="dk_ltp")
        min_strk = c10.number_input("Min Strike", 0.0, 50000.0, 1000.0, 100.0, format="%.0f", key="dk_strk")
        max_lot = st.number_input("Max Lot (0 = Off)", 0.0, 10000.0, 300.0, 25.0, key="dk_lot")

    return {
        "bb_ma_type": bb_ma, "bb_len": int(bb_len),
        "bb_outer_mult": float(bb_out), "bb_inner_mult": float(bb_in),
        "sqz_thr": float(sqz_thr), "rsi_lo": float(rsi_lo), "rsi_hi": float(rsi_hi),
        "bo_period": bo_p, "bo_body": float(bo_b),
        "min_ltp": float(min_ltp), "min_strike": float(min_strk), "max_lot": float(max_lot),
        "smi_mode": smi_mode,
        "smi_fast": (int(sf_k), int(sf_d), int(sf_e)),
        "smi_smooth": (int(ss_k), int(ss_d), int(ss_e)),
        "show_struct_hover": bool(show_struct_hover),
        "show_bb_fill_hover": bool(show_bb_fill_hover),
        "scope": scope, "scan_tf": scan_tf,
    }


# =====================================================================
# HTML MATRIX RENDERER (Dual-Band Spatial Table with 2-BB+MSH/MSL Track)
# =====================================================================
def _build_matrix_html(
    df: pd.DataFrame, outer_m: float, inner_m: float, smi_mode: str, scan_tf: str,
    cfg: Optional[Dict[str, Any]] = None,
) -> str:
    if df is None or df.empty:
        return '<div style="padding:26px;text-align:center;color:#64748b;font-family:sans-serif;">No instruments match the current filter.</div>'
    rows = []
    for r in df.to_dict("records"):
        sym = str(r["Symbol"])
        tv = str(r.get("Tradingview Scrip", f"NSE:{sym},")).rstrip(",")
        tv_url = f"https://in.tradingview.com/chart/?symbol={tv}&interval={scan_tf}"
        pct = float(r.get("% CHG", 0) or 0)
        pcol = "#059669" if pct > 0 else ("#e11d48" if pct < 0 else "#64748b")
        sc = int(r.get("Score", 0))
        scc = "#059669" if (sc >= 75 and r["Bias"] == 1) else ("#e11d48" if (sc >= 75 and r["Bias"] == -1) else ("#0284c7" if sc >= 60 else "#64748b"))
        lane = str(r.get("Lane", "COIL"))
        lc = {"IGNITION": ("#ecfdf5", "#047857"), "MOMENTUM": ("#eff6ff", "#0369a1"), "COIL": ("#f5f3ff", "#6d28d9"), "EXTREME": ("#fffbeb", "#b45309")}.get(lane, ("#f1f5f9", "#334155"))

        z = r.get("Z-Score")
        z_txt = f"{float(z):+.2f}σ" if pd.notna(z) else "—"
        msh_d = f"+{float(r['msh_dist']):.1f}%" if pd.notna(r.get("msh_dist")) else "—"
        msl_d = f"-{float(r['msl_dist']):.1f}%" if pd.notna(r.get("msl_dist")) else "—"
        bpct = f"{float(r['Box Tight%']):.2f}%" if pd.notna(r.get("Box Tight%")) else "—"

        sm_v = r.get("Meter")
        sm_td = f'<td class="n" style="color:{"#059669" if r.get("sm_bull") else "#e11d48"};font-weight:800;">{float(sm_v):.1f} {"▲" if r.get("sm_bull") else "▼"}</td>' if pd.notna(sm_v) else '<td class="n m">—</td>'
        rv = r.get("RSI(21)")
        rc = "#059669" if r.get("rsi_sweet_bull") else ("#e11d48" if r.get("rsi_sweet_bear") else "#334155")
        r_td = f'<td class="n" style="color:{rc};font-weight:800;">{float(rv):.1f}{"★" if r.get("rsi_sweet") else ""}</td>' if pd.notna(rv) else '<td class="n m">—</td>'

        sf_v, ss_v = r.get("SMI Fast"), r.get("SMI Smooth")
        sf_td = f'<td class="n" style="color:{"#0284c7" if r.get("smif_bull") else "#e11d48"};font-weight:800;">{float(sf_v):+.0f} {"▲" if r.get("smif_bull") else "▼"}</td>' if pd.notna(sf_v) else '<td class="n m">—</td>'
        ss_td = f'<td class="n" style="color:{"#7c3aed" if r.get("smis_bull") else "#e11d48"};font-weight:800;">{float(ss_v):+.0f} {"▲" if r.get("smis_bull") else "▼"}</td>' if pd.notna(ss_v) else '<td class="n m">—</td>'

        cv = r.get("CRS vs 50%")
        c_td = f'<td class="n" style="color:{"#059669" if r.get("crs_bull") else "#e11d48"};font-weight:800;">{float(cv):+.2f}% {"↑" if r.get("crs_rising") else "↓"}</td>' if pd.notna(cv) else '<td class="n m">—</td>'
        rr = r.get("R:R Ratio")
        rr_ok = rr is not None and pd.notna(rr) and math.isfinite(float(rr))
        rr_td = f'<td class="n" style="color:{"#059669" if (rr_ok and float(rr)>=1.5) else "#334155"};font-weight:800;">{f"{float(rr):.2f}x" if rr_ok else "—"}</td>'

        rows.append(
            f'<tr class="mrow" data-sym="{html_lib.escape(sym)}">'
            f'<td class="sym"><a href="{tv_url}" target="_blank" rel="noopener">{html_lib.escape(sym)}</a></td>'
            f'<td><span class="badge" style="background:{lc[0]};color:{lc[1]};">{html_lib.escape(str(r.get("Tag","—")))}</span></td>'
            f'<td class="n" style="font-weight:800;color:{scc};">{sc}</td>'
            f'<td class="n">{float(r["LTP"]):,.2f}</td>'
            f'<td class="n" style="color:{pcol};font-weight:800;">{pct:+.2f}%</td>'
            f'<td style="min-width:190px;">{_mini_2bb_strip_svg(r, outer_m, inner_m, 190, 20)}</td>'
            f'<td class="n">{z_txt}</td>'
            f'<td class="n m">{msh_d} / {msl_d}</td>'
            f'<td class="n">{bpct}</td>'
            f'{sm_td}{r_td}{sf_td}{ss_td}{c_td}{rr_td}'
            f'</tr>'
        )
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;background:transparent;color:#0f172a;}}
.wrap{{overflow-x:auto;border:1px solid #e2e8f0;border-radius:12px;background:#ffffff;box-shadow:0 1px 4px rgba(15,23,42,0.04);}}
table{{width:100%;border-collapse:collapse;font-size:11.6px;}}
th{{position:sticky;top:0;background:#f8fafc;color:#475569;padding:8px 8px;text-align:left;font-size:10px;text-transform:uppercase;letter-spacing:.05em;border-bottom:1px solid #e2e8f0;white-space:nowrap;}}
td{{padding:6px 8px;border-bottom:1px solid #f1f5f9;white-space:nowrap;font-variant-numeric:tabular-nums;}}
tr.mrow:hover td{{background:#f0f9ff;}}
td{{user-select:text;-webkit-user-select:text;}}
td.sym{{cursor:pointer;}}
.sym a{{color:#0f172a;text-decoration:none;font-weight:900;}}
.sym a:hover{{color:#0284c7;text-decoration:underline;}}
.n{{text-align:right;}} .m{{color:#64748b;}}
.badge{{display:inline-block;padding:2px 7px;border-radius:999px;font-size:9.8px;font-weight:900;letter-spacing:.02em;}}
</style></head><body><div class="wrap"><table><thead><tr>
<th>Symbol</th><th>Regime</th><th>Score</th><th>LTP</th><th>% CHG</th>
<th>BBM Track <span style="color:#059669;">(MSL)</span> · <span style="color:#e11d48;">(MSH)</span></th>
<th>Z-σ</th><th>To MSH / MSL</th><th>Box%</th>
<th>SM</th><th>RSI21</th><th>SMI-F({(cfg.get("smi_fast", SMI_FAST)[0] if cfg else SMI_FAST[0])})</th><th>SMI-S({(cfg.get("smi_smooth", SMI_SMOOTH)[0] if cfg else SMI_SMOOTH[0])})</th><th>CRS50%</th><th>R:R</th>
</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<script>
const SMI_MODE = {json.dumps(smi_mode)};
const SMI_FAST_LBL = {json.dumps(",".join(str(x) for x in (cfg.get('smi_fast', SMI_FAST) if cfg else SMI_FAST)))};
const SMI_SMOOTH_LBL = {json.dumps(",".join(str(x) for x in (cfg.get('smi_smooth', SMI_SMOOTH) if cfg else SMI_SMOOTH)))};
const SHOW_STRUCT = {json.dumps(bool(cfg.get('show_struct_hover', True)) if cfg else True)};
const SHOW_BB_FILL = {json.dumps(bool(cfg.get('show_bb_fill_hover', False)) if cfg else False)};
{_HOVER_PORTAL_JS}
const META = pWin.__bbmMeta || {{}};
const CHARTS = pWin.__bbmCharts || {{}};
bindHover("tr.mrow td.sym");
</script></body></html>"""


# =====================================================================
# MAIN COMMAND DECK
# =====================================================================
def main() -> None:
    _handle_ab_oauth()
    _inject_obsidian_css()
    ensure_fresh_nse_json()

    prov, tok, ws, creds = _get_auth()
    scfg = _render_sidebar(prov, tok, creds)
    eq_df, idx_df, fo_df = load_nse_instruments()
    smi_mode = scfg["smi_mode"]
    smi_fast = scfg["smi_fast"]
    smi_smooth = scfg["smi_smooth"]
    sf_lbl = f"{smi_fast[0]},{smi_fast[1]},{smi_fast[2]}"
    ss_lbl = f"{smi_smooth[0]},{smi_smooth[1]},{smi_smooth[2]}"
    smi_disp = (
        f"Fast ({sf_lbl})" if smi_mode == "Fast (21,3,3)"
        else (f"Smooth ({ss_lbl})" if smi_mode == "Smooth (55,21,21)" else f"Dual ({sf_lbl} & {ss_lbl})")
    )
    scope = scfg["scope"]
    scan_tf = scfg["scan_tf"]

    # --- ULTRA-CLEAN BRAND BAR (Universe, TF & Stoch MI moved to BBM & Engine Tuning; tiny refresh!) ---
    cb1, cb2 = st.columns([12.0, 0.7], vertical_alignment="center")
    cb1.markdown(
        '<div class="dk-brand">'
        '<div class="dk-logo"><svg width="22" height="22" viewBox="0 0 24 24">'
        '<rect x="2" y="5" width="20" height="14" rx="7" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.6"/>'
        '<rect x="6" y="8" width="12" height="8" rx="4" fill="#d1fae5" stroke="#059669" stroke-width="1.3"/>'
        '<circle cx="16.5" cy="12" r="2.6" fill="#0284c7"/></svg></div>'
        '<div><div class="dk-title">MOMENTUM <span>DESK</span></div>'
        '<div class="dk-sub">BB Momentum · MSH/MSL · SM · Stoch MI · CRS</div></div></div>',
        unsafe_allow_html=True,
    )
    with cb2:
        refresh = st.button("↻", key="dk_refresh_btn", help="Refresh live scan")

    cfg = dict(scfg)

    # Live data load (cached Bhavcopy parsing + cached indicator scan!)
    _cm_mtime = os.path.getmtime(FILES["CM_Bhavcopy"]) if os.path.exists(FILES["CM_Bhavcopy"]) else 0.0
    cm_ohlc = _cached_cm_ohlc(FILES["CM_Bhavcopy"], _cm_mtime, cfg["bo_period"])
    df_bench = _load_bench(idx_df, scan_tf, cfg["bo_period"], prov, tok, refresh=refresh) if tok else None
    syms = _group_syms(scope, fo_df)
    insts = resolve_stock_instruments(syms, eq_df, idx_df)
    if cfg["min_ltp"] > 0 and cm_ohlc:
        # Pre-filter using CM Bhavcopy close (with 15% intraday buffer) to avoid fetching ~120+ sub-threshold stocks
        _thr = float(cfg["min_ltp"]) * 0.85
        insts = [
            i for i in insts
            if (cm_ohlc.get(i["symbol"], {}).get("last_price") or cm_ohlc.get(i["symbol"], {}).get("cur_close") or _thr) >= _thr
        ]
    df_raw = _scan_symbols(insts, cfg, prov, tok, ws, cm_ohlc, df_bench, "stocks", live=refresh)
    candle_map = st.session_state.get("_cm_stocks", {})
    _cm_ver = int(st.session_state.get("_cm_ver_stocks", 0))

    if not df_raw.empty and cfg["min_ltp"] > 0:
        df_raw = df_raw[df_raw["LTP"] >= cfg["min_ltp"]].reset_index(drop=True)

    # Build & publish shared hover charts + meta ONCE into window.parent (tiny ~15 KB tab iframes!)
    if not df_raw.empty:
        _m_js, _c_js = _get_shared_charts_and_meta(df_raw, candle_map, df_bench, cfg, _cm_ver)
        _push_parent_chart_store(_m_js, _c_js)

    # Regime status strip
    if not df_raw.empty:
        n_tot = max(1, len(df_raw))
        n_ext_u = int((df_raw["Z-Score"].fillna(0) > cfg["bb_outer_mult"]).sum())
        n_up = int(((df_raw["Z-Score"].fillna(0) > cfg["bb_inner_mult"]) & (df_raw["Z-Score"].fillna(0) <= cfg["bb_outer_mult"])).sum())
        n_coil = int((df_raw["bbm_dir"] == 0).sum())
        n_dn = int(((df_raw["Z-Score"].fillna(0) < -cfg["bb_inner_mult"]) & (df_raw["Z-Score"].fillna(0) >= -cfg["bb_outer_mult"])).sum())
        n_ext_d = int((df_raw["Z-Score"].fillna(0) < -cfg["bb_outer_mult"]).sum())
        pill_html = (
            f'<span class="dk-pill {"dk-pill-live" if tok else ""}">'
            f'<span class="dk-dot" style="background:{"#10b981" if tok else "#64748b"};"></span>'
            f'{f"{prov.upper()} LIVE" if tok else "OFFLINE EOD"}</span>'
        )
        st.markdown(
            f"""
            <div class="dk-funnel-wrap">
                <div class="dk-funnel-hdr">
                    <span>BB MOMENTUM REGIME · {scope} · {cfg['bb_ma_type']}({cfg['bb_len']}) ±{cfg['bb_outer_mult']}/{cfg['bb_inner_mult']}σ · {scan_tf}{'m' if scan_tf.isdigit() else ''} · {smi_disp}</span>
                    {pill_html}
                </div>
                <div class="dk-funnel-bar">
                    <div style="width:{n_ext_u/n_tot*100:.1f}%;background:#fbbf24;"></div>
                    <div style="width:{n_up/n_tot*100:.1f}%;background:#10b981;"></div>
                    <div style="width:{n_coil/n_tot*100:.1f}%;background:#8b5cf6;"></div>
                    <div style="width:{n_dn/n_tot*100:.1f}%;background:#f43f5e;"></div>
                    <div style="width:{n_ext_d/n_tot*100:.1f}%;background:#f97316;"></div>
                </div>
                <div class="dk-funnel-legend">
                    <span><i class="dk-fdot" style="background:#fbbf24;"></i>EXT ▲ {n_ext_u}</span>
                    <span><i class="dk-fdot" style="background:#10b981;"></i>UP MOMO {n_up}</span>
                    <span><i class="dk-fdot" style="background:#8b5cf6;"></i>INSIDE COIL {n_coil}</span>
                    <span><i class="dk-fdot" style="background:#f43f5e;"></i>DN MOMO {n_dn}</span>
                    <span><i class="dk-fdot" style="background:#f97316;"></i>EXT ▼ {n_ext_d}</span>
                    <span style="margin-left:auto;color:#0284c7;">{len(df_raw)} scanned</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    t_desk, t_mat, t_coil, t_wb, t_opt, t_guide = st.tabs([
        "🧭 Signal Desk",
        "⚡ Dual-Band Matrix",
        "🎯 Coil & Structure Lab",
        "🔬 Chart Workbench",
        "📊 Options Deck",
        "📘 Guide",
    ])

    # ==================== TAB 1: 4-LANE SIGNAL DESK (KANBAN) ====================
    with t_desk:
        if df_raw.empty:
            st.markdown('<div class="dk-empty"><h3>No live symbols loaded</h3><p>Open the left sidebar (<b>»</b>) to connect Upstox / Definedge / AliceBlue and verify <b>Data Files</b> (<code>NSE.json</code>, <b>Options</b>, <b>Spot</b>).</p></div>', unsafe_allow_html=True)
        else:
            q_desk = st.text_input("Filter cards", placeholder="Search symbol e.g. ACUTAAS, TCS, HAL... (hover ANY card for live 4-pane chart!)", label_visibility="collapsed", key="dk_q")
            df_d = df_raw[df_raw["Symbol"].str.upper().str.contains(q_desk.strip().upper(), na=False)] if q_desk.strip() else df_raw
            if df_d.empty:
                st.info("No symbols match your search.")
            else:
                k_html, k_h = _build_kanban_html(df_d, cfg)
                components.html(k_html, height=k_h, scrolling=True)

    # ==================== TAB 2: DUAL-BAND MATRIX ====================
    with t_mat:
        if df_raw.empty:
            st.markdown('<div class="dk-empty"><h3>No data yet</h3><p>Connect a broker in the left sidebar (<b>»</b>).</p></div>', unsafe_allow_html=True)
        else:
            m_flt = st.pills(
                "Regime Filter",
                ["All", "Up Momo", "Dn Momo", "Coil", "BOS ▲", "BOS ▼", "SMI+ ▲", "SMI+ ▼", "CRS>50"],
                default="All", key="dk_mflt_p",
            ) or "All"
            mc2, mc3 = st.columns([1.4, 0.7], vertical_alignment="bottom")
            m_sort = mc2.selectbox("Sort", SORT_OPTIONS, index=0, key="dk_msort")
            df_m = df_raw.copy()
            if m_flt == "Up Momo":
                df_m = df_m[df_m["bbm_dir"] == 1]
            elif m_flt == "Dn Momo":
                df_m = df_m[df_m["bbm_dir"] == -1]
            elif m_flt == "Coil":
                df_m = df_m[df_m["Lane"] == "COIL"]
            elif m_flt == "BOS ▲":
                df_m = df_m[df_m["bos_dir"] == 1]
            elif m_flt == "BOS ▼":
                df_m = df_m[df_m["bos_dir"] == -1]
            elif m_flt == "SMI+ ▲":
                df_m = df_m[df_m["smi_dual_bull"] == True]  # noqa: E712
            elif m_flt == "SMI+ ▼":
                df_m = df_m[df_m["smi_dual_bear"] == True]  # noqa: E712
            elif m_flt == "CRS>50":
                df_m = df_m[df_m["crs_bull"] == True]  # noqa: E712
            df_m = sort_scanner_df(df_m, m_sort)
            mc3.download_button("CSV", data=df_m.drop(columns=["Hits"], errors="ignore").to_csv(index=False).encode("utf-8"), file_name=f"bbm_matrix_{get_ist_now().strftime('%Y%m%d_%H%M')}.csv", mime="text/csv", use_container_width=True)
            components.html(
                _build_matrix_html(df_m, cfg["bb_outer_mult"], cfg["bb_inner_mult"], smi_mode, scan_tf, cfg=cfg),
                height=min(620, max(190, 62 + len(df_m) * 34)), scrolling=True,
            )

    # ==================== TAB 3: COIL & STRUCTURE LAB ====================
    with t_coil:
        if df_raw.empty:
            st.markdown('<div class="dk-empty"><h3>Structure Lab needs candle data</h3><p>Connect a broker in the left sidebar (<b>»</b>).</p></div>', unsafe_allow_html=True)
        else:
            _coil_svg = _build_coil_scatter_svg(df_raw)
            _coil_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;background:transparent;color:#0f172a;}}
.cnode{{cursor:pointer;outline:none;}}
.cnode:hover circle{{stroke:#0f172a;stroke-width:2.3;fill-opacity:1;}}
.cnode:hover text{{fill:#0284c7;font-size:9.5px;}}
svg{{user-select:none;-webkit-user-select:none;touch-action:manipulation;}}
</style></head><body>{_coil_svg}
<script>
const SMI_MODE = {json.dumps(smi_mode)};
const SMI_FAST_LBL = {json.dumps(sf_lbl)};
const SMI_SMOOTH_LBL = {json.dumps(ss_lbl)};
const SHOW_STRUCT = {json.dumps(bool(cfg.get('show_struct_hover', True)) if cfg else True)};
const SHOW_BB_FILL = {json.dumps(bool(cfg.get('show_bb_fill_hover', False)) if cfg else False)};
{_HOVER_PORTAL_JS}
const META = pWin.__bbmMeta || {{}};
const CHARTS = pWin.__bbmCharts || {{}};
bindHover(".cnode");
</script></body></html>"""
            components.html(_coil_html, height=405, scrolling=False)
            st.markdown("#### 🎯 Trigger Watchlist — Tightest `MSH ↔ MSL` Boxes & Coils")
            wl = df_raw.sort_values(["Box Tight%", "bw_rank"], ascending=[True, True], na_position="last")
            fv = lambda x: f"{float(x):,.2f}" if (x is not None and pd.notna(x)) else "—"
            w_rows = []
            for r in wl.to_dict("records"):
                sym = str(r["Symbol"])
                tv = str(r.get("Tradingview Scrip", f"NSE:{sym},")).rstrip(",")
                tv_url = f"https://in.tradingview.com/chart/?symbol={tv}&interval={scan_tf}"
                rr = r.get("R:R Ratio")
                rr_ok = rr is not None and pd.notna(rr) and math.isfinite(float(rr))
                bp = f"{float(r['Box Tight%']):.2f}%" if pd.notna(r.get("Box Tight%")) else "—"
                w_rows.append(
                    f'<tr class="mrow" data-sym="{html_lib.escape(sym)}">'
                    f'<td class="sym"><a href="{tv_url}" target="_blank" rel="noopener">{html_lib.escape(sym)}</a></td>'
                    f'<td>{html_lib.escape(str(r.get("Tag","—")))}</td>'
                    f'<td class="n">{fv(r.get("LTP"))}</td>'
                    f'<td class="n" style="color:#7c3aed;font-weight:800;">{bp}</td>'
                    f'<td class="n">{float(r.get("bw_rank",50)):.0f}%</td>'
                    f'<td class="n" style="color:#059669;">{fv(r.get("MSL"))}</td>'
                    f'<td class="n" style="color:#0284c7;font-weight:800;">{fv(r.get("Trigger"))}</td>'
                    f'<td class="n" style="color:#e11d48;">{fv(r.get("MSH"))}</td>'
                    f'<td class="n">{fv(r.get("Stop"))}</td>'
                    f'<td class="n">{fv(r.get("Target"))}</td>'
                    f'<td class="n" style="font-weight:800;">{f"{float(rr):.2f}x" if rr_ok else "—"}</td>'
                    f'<td class="n">{r.get("SMI Fast","—")}</td>'
                    f'<td class="n">{r.get("SMI Smooth","—")}</td>'
                    f'<td class="n">{r.get("RSI(21)","—")}</td>'
                    f'</tr>'
                )
            wl_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;background:transparent;color:#0f172a;}}
.wrap{{overflow-x:auto;border:1px solid #e2e8f0;border-radius:12px;background:#fff;box-shadow:0 1px 4px rgba(15,23,42,0.04);}}
table{{width:100%;border-collapse:collapse;font-size:11.5px;}}
th{{position:sticky;top:0;background:#f8fafc;color:#475569;padding:8px;text-align:left;font-size:10px;text-transform:uppercase;letter-spacing:.05em;border-bottom:1px solid #e2e8f0;white-space:nowrap;}}
td{{padding:6px 8px;border-bottom:1px solid #f1f5f9;white-space:nowrap;font-variant-numeric:tabular-nums;}}
tr.mrow:hover td{{background:#f0f9ff;}}
td{{user-select:text;-webkit-user-select:text;}}
td.sym{{cursor:pointer;}}
.sym a{{color:#0f172a;text-decoration:none;font-weight:900;}}
.sym a:hover{{color:#0284c7;text-decoration:underline;}}
.n{{text-align:right;}}
</style></head><body><div class="wrap"><table><thead><tr>
<th>Symbol</th><th>Regime</th><th>LTP</th><th>Box%</th><th>BB%ile</th>
<th>MSL</th><th>Trigger</th><th>MSH</th><th>Stop</th><th>Target</th><th>R:R</th>
<th>SMI-F</th><th>SMI-S</th><th>RSI21</th>
</tr></thead><tbody>{"".join(w_rows)}</tbody></table></div>
<script>
const SMI_MODE = {json.dumps(smi_mode)};
const SMI_FAST_LBL = {json.dumps(sf_lbl)};
const SMI_SMOOTH_LBL = {json.dumps(ss_lbl)};
const SHOW_STRUCT = {json.dumps(bool(cfg.get('show_struct_hover', True)) if cfg else True)};
const SHOW_BB_FILL = {json.dumps(bool(cfg.get('show_bb_fill_hover', False)) if cfg else False)};
{_HOVER_PORTAL_JS}
const META = pWin.__bbmMeta || {{}};
const CHARTS = pWin.__bbmCharts || {{}};
bindHover("tr.mrow td.sym");
</script></body></html>"""
            components.html(wl_html, height=min(480, max(180, 62 + len(wl) * 32)), scrolling=True)

    # ==================== TAB 4: CHART WORKBENCH ====================
    with t_wb:
        if df_raw.empty:
            st.markdown('<div class="dk-empty"><h3>Chart Workbench</h3><p>Connect a broker in the left sidebar (<b>»</b>) to inspect any symbol.</p></div>', unsafe_allow_html=True)
        else:
            syms = sorted(df_raw["Symbol"].unique().tolist())
            default_i = syms.index("ACUTAAS") if "ACUTAAS" in syms else 0
            wp1, wp2 = st.columns([1.4, 3.6], vertical_alignment="center")
            pick = wp1.selectbox("Select Instrument", syms, index=default_i, key="dk_wb_sym")
            row = df_raw[df_raw["Symbol"] == pick].iloc[0].to_dict()
            wb_tv_scrip = str(row.get("Tradingview Scrip", f"NSE:{pick},")).rstrip(",")
            wb_tv_url = f"https://in.tradingview.com/chart/?symbol={wb_tv_scrip}&interval={scan_tf}"
            with wp2:
                _wb_hdr_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;padding:18px 2px 0;background:transparent;font-size:13.4px;color:#475569;user-select:none;}}
.sym{{color:#0f172a;text-decoration:none;font-weight:900;border-bottom:1.5px dashed #94a3b8;cursor:pointer;}}
.sym:hover{{color:#0284c7;border-bottom-color:#0284c7;}}
</style></head><body><div>
<a id="wb-sym" class="sym" href="{wb_tv_url}" title="Double-click to open {html_lib.escape(pick)} in TradingView">{html_lib.escape(pick)}</a> ·
<span style="color:#0284c7;font-weight:800;">{html_lib.escape(str(row["Tag"]))}</span> ·
BB Momentum: <b style="color:#0f172a;">{html_lib.escape(str(row["BBM"]))}</b> ·
Confluence: <b style="color:#0f172a;">{html_lib.escape(str(row["Confluence"]))}</b> ·
Stoch MI: <b style="color:#0f172a;">{html_lib.escape(str(smi_disp))}</b>
</div><script>
const URL_TV = {json.dumps(wb_tv_url)};
const el = document.getElementById("wb-sym");
const openTV = () => {{ const w = (() => {{ try {{ return window.parent || window; }} catch (e) {{ return window; }} }})(); w.open(URL_TV, "_blank", "noopener"); }};
el.addEventListener("click", e => {{ e.preventDefault(); }});
el.addEventListener("dblclick", e => {{ e.preventDefault(); openTV(); }});
let lt = 0;
el.addEventListener("touchend", e => {{ const n = Date.now(); if (n - lt < 380) {{ e.preventDefault(); openTV(); lt = 0; }} else {{ lt = n; }} }});
</script></body></html>"""
                components.html(_wb_hdr_html, height=44, scrolling=False)

            wc, wbp = st.columns([2.95, 1.05], gap="medium")
            with wc:
                _wb_key = (
                    pick, _cm_ver, scan_tf, cfg["bb_len"], cfg["bb_ma_type"],
                    round(float(cfg["bb_outer_mult"]), 4), round(float(cfg["bb_inner_mult"]), 4),
                    tuple(smi_fast), tuple(smi_smooth),
                )
                _wb_cache = st.session_state.setdefault("_wb_cache", {})
                if _wb_key in _wb_cache:
                    payload = _wb_cache[_wb_key]
                else:
                    b_ts = _ts_to_epoch_ns(df_bench["timestamp"]) if (df_bench is not None and not df_bench.empty) else None
                    b_cl = df_bench["close"].to_numpy(dtype=float) if (df_bench is not None and not df_bench.empty) else None
                    payload = build_workbench_chart_data(
                        candle_map.get(pick), b_ts, b_cl, tf_label=scan_tf,
                        bb_len=cfg["bb_len"], bb_ma_type=cfg["bb_ma_type"],
                        bb_outer_mult=cfg["bb_outer_mult"], bb_inner_mult=cfg["bb_inner_mult"],
                        smi_fast=smi_fast, smi_smooth=smi_smooth, max_bars=90,
                    )
                    if len(_wb_cache) > 80:
                        _wb_cache.clear()
                    _wb_cache[_wb_key] = payload
                _wb_svg = _build_4pane_svg(payload, smi_mode=smi_mode, width=920, height=580, show_struct=cfg["show_struct_hover"], show_bb_fill=cfg["show_bb_fill_hover"], smi_fast=smi_fast, smi_smooth=smi_smooth)
                _wb_chart_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;padding:0 0 4px;background:transparent;}}
.wb-wrap{{cursor:pointer;user-select:none;-webkit-user-select:none;}}
.note{{text-align:right;font-size:12px;color:#475569;margin-top:7px;padding-right:4px;cursor:pointer;user-select:none;}}
.note b{{color:#0284c7;}}
</style></head><body>
<div id="wb-chart" class="wb-wrap" title="Double-click to open {html_lib.escape(pick)} in TradingView">{_wb_svg}</div>
<div id="wb-note" class="note" title="Double-click to open {html_lib.escape(pick)} in TradingView">Double-click chart or name to open <b>{html_lib.escape(pick)}</b> in TradingView ↗</div>
<script>
const URL_TV = {json.dumps(wb_tv_url)};
const openTV = () => {{ const w = (() => {{ try {{ return window.parent || window; }} catch (e) {{ return window; }} }})(); w.open(URL_TV, "_blank", "noopener"); }};
["wb-chart", "wb-note"].forEach(id => {{
  const el = document.getElementById(id);
  if (!el) return;
  el.addEventListener("dblclick", e => {{ e.preventDefault(); openTV(); }});
  let lt = 0;
  el.addEventListener("touchend", e => {{ const n = Date.now(); if (n - lt < 380) {{ e.preventDefault(); openTV(); lt = 0; }} else {{ lt = n; }} }});
}});
const fitFrame = () => {{
  try {{
    const fe = window.frameElement;
    if (!fe) return;
    const h = Math.ceil(document.body.getBoundingClientRect().height) + 6;
    if (h > 100) fe.style.height = h + "px";
  }} catch (e) {{}}
}};
window.addEventListener("load", fitFrame);
window.addEventListener("resize", fitFrame);
if (typeof ResizeObserver !== "undefined") {{
  new ResizeObserver(fitFrame).observe(document.body);
}}
setTimeout(fitFrame, 60);
setTimeout(fitFrame, 250);
</script></body></html>"""
                components.html(_wb_chart_html, height=700, scrolling=False)

            with wbp:
                _f = lambda x: f"{float(x):,.2f}" if (x is not None and pd.notna(x)) else "—"
                bias_lbl = "LONG ▲" if row["Bias"] == 1 else "SHORT ▼"
                bcol = "#059669" if row["Bias"] == 1 else "#e11d48"
                st.markdown(
                    f"""
                    <div class="dk-bp">
                        <div class="dk-bp-title">Trade Blueprint · <span style="color:{bcol};">{bias_lbl}</span></div>
                        <div class="dk-bp-grid">
                            <div class="dk-bp-cell"><div class="dk-bp-k">LTP</div><div class="dk-bp-v">{_f(row.get('LTP'))}</div></div>
                            <div class="dk-bp-cell"><div class="dk-bp-k">Score</div><div class="dk-bp-v" style="color:{bcol};">{int(row.get('Score',0))}/100</div></div>
                            <div class="dk-bp-cell"><div class="dk-bp-k">Trigger</div><div class="dk-bp-v" style="color:#0284c7;">{_f(row.get('Trigger'))}</div></div>
                            <div class="dk-bp-cell"><div class="dk-bp-k">Basis Stop</div><div class="dk-bp-v" style="color:#e11d48;">{_f(row.get('Stop'))}</div></div>
                            <div class="dk-bp-cell"><div class="dk-bp-k">Outer Target</div><div class="dk-bp-v" style="color:#059669;">{_f(row.get('Target'))}</div></div>
                            <div class="dk-bp-cell"><div class="dk-bp-k">Est. R:R</div><div class="dk-bp-v">{f"{row['R:R Ratio']:.2f}x" if (row.get('R:R Ratio') and pd.notna(row.get('R:R Ratio'))) else '—'}</div></div>
                        </div>
                    </div>
                    <div class="dk-bp">
                        <div class="dk-bp-title">Indicator Stack</div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">BBM Z-Score</span><span class="dk-chk-val" style="color:{bcol};">{row.get('Z-Score','—')}σ</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">BB Width / %ile</span><span class="dk-chk-val">{_f(row.get('BB Width%'))}% ({row.get('bw_rank','—')}%)</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">MSH / MSL</span><span class="dk-chk-val">{_f(row.get('MSH'))} / {_f(row.get('MSL'))}</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">Strength Meter</span><span class="dk-chk-val" style="color:{'#059669' if row.get('sm_bull') else '#e11d48'};">{row.get('SM Str','—')} / {row.get('Meter','—')}</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">RSI (21)</span><span class="dk-chk-val" style="color:{'#059669' if row.get('rsi_sweet_bull') else ('#e11d48' if row.get('rsi_sweet_bear') else '#0f172a')};">{row.get('RSI(21)','—')}</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">SMI Fast ({sf_lbl})</span><span class="dk-chk-val" style="color:{'#0284c7' if row.get('smif_bull') else '#e11d48'};">{row.get('SMI Fast','—')} / {row.get('SMI Fast Sig','—')}</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">SMI Smooth ({ss_lbl})</span><span class="dk-chk-val" style="color:{'#7c3aed' if row.get('smis_bull') else '#e11d48'};">{row.get('SMI Smooth','—')} / {row.get('SMI Smooth Sig','—')}</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">CRS (NIFTY,50)</span><span class="dk-chk-val" style="color:{'#059669' if row.get('crs_bull') else '#e11d48'};">{f"{row['CRS vs 50%']:+.2f}%" if pd.notna(row.get('CRS vs 50%')) else '—'}</span></div>
                        <div class="dk-chk-row"><span class="dk-chk-lbl">Prev PH / PL</span><span class="dk-chk-val">{_f(row.get('PH'))} / {_f(row.get('PL'))}</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # ==================== TAB 5: OPTIONS DECK ====================
    with t_opt:
        has_fo = os.path.exists(FILES["FO_Bhavcopy"]) and os.path.getsize(FILES["FO_Bhavcopy"]) > 100 and not fo_df.empty
        if not has_fo:
            st.markdown(
                '<div class="dk-empty"><h3>📊 Options Deck Ready for F&amp;O Bhavcopy</h3>'
                '<p>Open the left sidebar (<b>»</b>) → <b>Data Files</b> → check <b>Options</b> to fetch or upload an F&amp;O Bhavcopy. '
                'This view automatically pairs each F&amp;O Spot regime with its ATM CE &amp; PE BB Momentum (BBM) state and flags <b>DOUBLE CONFIRMED</b> trades.</p></div>',
                unsafe_allow_html=True,
            )
        else:
            oc1, oc2, oc3, oc4 = st.columns([1.2, 1.2, 1.2, 1.4], vertical_alignment="bottom")
            exp_i = 0 if oc1.selectbox("Expiry", ["Near Month", "Next Month"], key="dk_exp") == "Near Month" else 1
            dbl_only = oc2.checkbox("Double Confirmed Only", value=False, key="dk_dbl")
            load_opt_btn = oc3.button("⚡ Load Options", key="dk_load_opt_btn", use_container_width=True)
            if load_opt_btn:
                st.session_state["_fo_loaded"] = True
            _fo_mtime = os.path.getmtime(FILES["FO_Bhavcopy"]) if os.path.exists(FILES["FO_Bhavcopy"]) else 0.0
            df_fo_atm, t_exp, _ = _cached_fo_atm(FILES["FO_Bhavcopy"], _fo_mtime, fo_df, len(fo_df), exp_i, cfg["bo_period"])
            if df_fo_atm is not None and not df_fo_atm.empty:
                sc_fo = df_fo_atm.copy()
                if scope != "All F&O":
                    sc_fo = sc_fo[sc_fo["Symbol"].isin(set(_group_syms(scope, fo_df)))]
                if cfg["min_strike"] > 0:
                    sc_fo = sc_fo[pd.to_numeric(sc_fo["StrikePrice"], errors="coerce").fillna(0) >= cfg["min_strike"]]
                if cfg["max_lot"] > 0:
                    sc_fo = sc_fo[pd.to_numeric(sc_fo["Lot Size"], errors="coerce").fillna(0) <= cfg["max_lot"]]
                if not st.session_state.get("_fo_loaded", False):
                    oc4.caption(f"Expiry: **{t_exp.strftime('%d-%b-%Y') if t_exp else '—'}** · Ready: **{len(sc_fo)}**")
                    st.markdown(
                        f'<div class="dk-empty"><h3>📊 Options Deck Ready ({len(sc_fo)} ATM contracts)</h3>'
                        f'<p>Skipped during initial startup so <b>Momentum Desk</b> loads instantly! '
                        f'Click <b>⚡ Load Options</b> above whenever you want to scan live CE/PE BB Momentum.</p></div>',
                        unsafe_allow_html=True,
                    )
                    df_opt = pd.DataFrame()
                else:
                    df_opt = _scan_fo(sc_fo, cfg, prov, tok, ws, df_bench, live=(refresh or load_opt_btn))
                    oc4.caption(f"Expiry: **{t_exp.strftime('%d-%b-%Y') if t_exp else '—'}** · Contracts: **{len(df_opt)}**")
                if not df_opt.empty and not df_raw.empty:
                    sp_m = {r["Symbol"]: r for r in df_raw.to_dict("records")}
                    ce_m = {r["Symbol"]: r for r in df_opt.to_dict("records") if r.get("OptionType") == "CE"}
                    pe_m = {r["Symbol"]: r for r in df_opt.to_dict("records") if r.get("OptionType") == "PE"}
                    pairs = []
                    for sym in sorted(set(ce_m) | set(pe_m)):
                        sp = sp_m.get(sym, {})
                        ce, pe = ce_m.get(sym, {}), pe_m.get(sym, {})
                        sb = sp.get("Bias", 0)
                        rec_opt = ce if sb == 1 else (pe if sb == -1 else {})
                        rec_side = "CE" if sb == 1 else ("PE" if sb == -1 else "—")
                        dbl = bool(rec_opt and rec_opt.get("bbm_dir") == 1 and sp.get("bbm_dir") == sb)
                        if dbl_only and not dbl:
                            continue
                        pairs.append({
                            "Symbol": sym,
                            "Spot Regime": sp.get("Tag", "—"),
                            "Spot Score": sp.get("Score", 0),
                            "Play": ("✅ " if dbl else "") + (f"BUY {rec_side}" if rec_side != "—" else "WAIT"),
                            "Strike": rec_opt.get("StrikePrice", ce.get("StrikePrice", "—")),
                            "Lot": rec_opt.get("Lot Size", ce.get("Lot Size", "—")),
                            "Opt LTP": rec_opt.get("LTP", "—"),
                            "Opt BBM": rec_opt.get("BBM", "—"),
                            "Opt Z-σ": rec_opt.get("Z-Score", "—"),
                            "Opt SM": rec_opt.get("Meter", "—"),
                            "Opt SMI-F": rec_opt.get("SMI Fast", "—"),
                            "Opt Score": rec_opt.get("Score", 0),
                            "Confirmed": "DOUBLE" if dbl else "Single",
                        })
                    o_rows = []
                    for p in pairs:
                        sym = str(p["Symbol"])
                        dbl = p["Confirmed"] == "DOUBLE"
                        play_bg = "#ecfdf5" if (dbl and "CE" in p["Play"]) else ("#fff1f2" if (dbl and "PE" in p["Play"]) else "#f8fafc")
                        play_tx = "#047857" if (dbl and "CE" in p["Play"]) else ("#be123c" if (dbl and "PE" in p["Play"]) else "#475569")
                        tv_url = f"https://in.tradingview.com/chart/?symbol=NSE:{sym}&interval={scan_tf}"
                        o_rows.append(
                            f'<tr class="mrow" data-sym="{html_lib.escape(sym)}">'
                            f'<td class="sym"><a href="{tv_url}" target="_blank" rel="noopener">{html_lib.escape(sym)}</a></td>'
                            f'<td>{html_lib.escape(str(p["Spot Regime"]))}</td>'
                            f'<td class="n">{p["Spot Score"]}</td>'
                            f'<td><span style="background:{play_bg};color:{play_tx};padding:2px 7px;border-radius:999px;font-weight:800;font-size:10px;">{html_lib.escape(str(p["Play"]))}</span></td>'
                            f'<td class="n">{p["Strike"]}</td>'
                            f'<td class="n">{p["Lot"]}</td>'
                            f'<td class="n">{p["Opt LTP"]}</td>'
                            f'<td>{html_lib.escape(str(p["Opt BBM"]))}</td>'
                            f'<td class="n">{p["Opt Z-σ"]}</td>'
                            f'<td class="n">{p["Opt SM"]}</td>'
                            f'<td class="n">{p["Opt SMI-F"]}</td>'
                            f'<td class="n" style="font-weight:800;">{p["Opt Score"]}</td>'
                            f'<td style="font-weight:800;color:{"#059669" if dbl else "#64748b"};">{p["Confirmed"]}</td>'
                            f'</tr>'
                        )
                    opt_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;font-family:ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;}}
body{{margin:0;background:transparent;color:#0f172a;}}
.wrap{{overflow-x:auto;border:1px solid #e2e8f0;border-radius:12px;background:#fff;box-shadow:0 1px 4px rgba(15,23,42,0.04);}}
table{{width:100%;border-collapse:collapse;font-size:11.5px;}}
th{{position:sticky;top:0;background:#f8fafc;color:#475569;padding:8px;text-align:left;font-size:10px;text-transform:uppercase;letter-spacing:.05em;border-bottom:1px solid #e2e8f0;white-space:nowrap;}}
td{{padding:6px 8px;border-bottom:1px solid #f1f5f9;white-space:nowrap;font-variant-numeric:tabular-nums;}}
tr.mrow:hover td{{background:#f0f9ff;}}
td{{user-select:text;-webkit-user-select:text;}}
td.sym{{cursor:pointer;}}
.sym a{{color:#0f172a;text-decoration:none;font-weight:900;}}
.sym a:hover{{color:#0284c7;text-decoration:underline;}}
.n{{text-align:right;}}
</style></head><body><div class="wrap"><table><thead><tr>
<th>Symbol</th><th>Spot Regime</th><th>Spot Score</th><th>Play</th><th>Strike</th><th>Lot</th>
<th>Opt LTP</th><th>BB Momentum</th><th>Opt Z-σ</th><th>Opt SM</th><th>Opt SMI-F</th><th>Opt Score</th><th>Confirmed</th>
</tr></thead><tbody>{"".join(o_rows)}</tbody></table></div>
<script>
const SMI_MODE = {json.dumps(smi_mode)};
const SMI_FAST_LBL = {json.dumps(sf_lbl)};
const SMI_SMOOTH_LBL = {json.dumps(ss_lbl)};
const SHOW_STRUCT = {json.dumps(bool(cfg.get('show_struct_hover', True)) if cfg else True)};
const SHOW_BB_FILL = {json.dumps(bool(cfg.get('show_bb_fill_hover', False)) if cfg else False)};
{_HOVER_PORTAL_JS}
const META = pWin.__bbmMeta || {{}};
const CHARTS = pWin.__bbmCharts || {{}};
bindHover("tr.mrow td.sym");
</script></body></html>"""
                    components.html(opt_html, height=min(620, max(180, 62 + len(pairs) * 32)), scrolling=True)

    # ==================== TAB 6: GUIDE ====================
    with t_guide:
        render_user_manual()


if __name__ == "__main__":
    main()
