"""MomentumDesk — Dual-BB + MSH/MSL Structure + Strength Meter + Dual Stoch MI + CRS Engine.

Exact Python/NumPy port of the user's core Pine Script indicators:
  1. 2× Bollinger Bands (BB Momentum v5):
       Basis MA (21, SMA/EMA/RMA/WMA/VWMA), Outer ±2.5σ, Inner ±0.7σ (population ddof=0)
  2. Strength Meter (SM) & RSI(21):
       SM = RSI(EMA(c,14),14) vs EMA(SM,21), RSI(21) sweet-spot (55–65 bull / 35–45 bear)
  3. MSH / MSL Structure:
       Strict (2,2) & relaxed (1,1) pivots, break confirmation, live negation (BOS ▲/▼),
       plus Coil Box Tightness %, Price Position inside [MSL..MSH], and R:R Blueprint
  4. Previous Levels (PD/PW/PM):
       PH / PL / P50 / PO / PC + body-filtered Breakout timestamps
  5. Dual Stoch MI:
       - Fast Profile  (21, 3, 3)   — entry timing
       - Smooth Profile (55, 21, 21) — regime / swing wave
       - Dual-Aligned flag when BOTH Fast & Smooth agree!
  6. CRS (NIFTY, 50):
       Close / NIFTY vs SMA(50) + spread % & rising/falling slope

4-Lane Terminal Classification:
  - IGNITION : Fresh BOS ▲/▼ breaking MSH/MSL or BB squeeze release exiting ±0.7σ
  - MOMENTUM : Clean Up/Down Momentum inside ±0.7σ..±2.5σ sweet spot
  - COIL     : No Momentum trapped inside ±0.7σ (tight MSH↔MSL box / BB compression)
  - EXTREME  : |Z-Score| > 2.5σ outside Outer BB (mean-reversion / exhaustion watch)
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

IST = timezone(timedelta(hours=5, minutes=30))

# =====================================================================
# CONSTANTS & PROFILES
# =====================================================================
BB_LEN = 21
BB_MULT_OUTER = 2.5
BB_MULT_INNER = 0.7

SM_RSI_LEN = 14
SM_MA_TYPE = "EMA"
SM_METER_LEN = 21
SM_METER_TYPE = "EMA"
RSI21_LEN = 21
RSI21_SWEET_LOW = 55.0
RSI21_SWEET_HIGH = 65.0

# Both Stoch MI profiles observed in user's two uploaded TradingView charts
SMI_PROFILES: Dict[str, Tuple[int, int, int]] = {
    "Fast (21,3,3)": (21, 3, 3),
    "Smooth (55,21,21)": (55, 21, 21),
    "Dual (Both)": (21, 3, 3),
}
SMI_FAST = (21, 3, 3)
SMI_SMOOTH = (55, 21, 21)

CRS_SMA_LEN = 50
ATR_LEN = 14

MA_TYPES: List[str] = ["SMA", "EMA", "SMMA (RMA)", "WMA", "VWMA"]
SCAN_TF_OPTIONS: List[str] = ["1", "3", "5", "10", "15", "30", "60", "D"]
PERIOD_OPTIONS: List[str] = ["PD", "PW", "PM"]

SORT_OPTIONS: List[str] = [
    "Conviction",
    "Box Tight%",
    "Z-Score",
    "BB Width%",
    "R:R Ratio",
    "SMI Fast",
    "SMI Smooth",
    "RSI(21)",
    "CRS vs 50%",
    "% CHG",
    "Price",
    "Alphabetical",
]

LANE_ORDER: List[str] = ["IGNITION", "MOMENTUM", "COIL", "EXTREME"]

# Exact 15 F&O Stock Groups
STOCK_GROUPS: Dict[str, List[str]] = {
    "High Alpha 1": [
        "ABB", "ADANIENT", "ADANIPORTS", "ALKEM", "ANGELONE", "AUROPHARMA",
        "BAJAJFINSV", "BHARTIARTL", "BOSCHLTD", "BSE", "CAMS", "COFORGE",
        "DMART", "HAL", "HDFCAMC", "INDIGO", "M&M", "MANKIND", "MPHASIS", "NAUKRI",
    ],
    "High Alpha 2": [
        "OFSS", "PAYTM", "POLICYBZR", "POLYCAB", "SIEMENS", "TATAELXSI",
        "TIINDIA", "TRENT", "ASTRAL", "BAJAJ-AUTO", "BDL", "DIXON",
        "EICHERMOT", "HEROMOTOCO", "KEI", "MAZDOCK", "MCX", "MUTHOOTFIN",
        "SUNPHARMA", "TVSMOTOR",
    ],
    "Banks": [
        "ICICIBANK", "AXISBANK", "SBIN", "HDFCBANK", "AUBANK", "INDUSINDBK",
        "INDIANB", "KOTAKBANK", "RBLBANK", "FEDERALBNK", "BANKBARODA",
        "UNIONBANK", "CANBK", "PNB", "IDFCFIRSTB", "BANKINDIA", "BANDHANBNK",
    ],
    "IT": [
        "COFORGE", "TECHM", "HCLTECH", "INFY", "WIPRO", "OFSS", "PERSISTENT",
        "LTM", "MPHASIS", "TCS", "POLICYBZR", "CAMS", "KPITTECH",
    ],
    "Auto": [
        "BOSCHLTD", "MARUTI", "BAJAJ-AUTO", "EICHERMOT", "HEROMOTOCO",
        "TVSMOTOR", "TIINDIA", "M&M", "BHARATFORG", "UNOMINDA", "SONACOMS",
        "EXIDEIND", "TMPV", "ASHOKLEY", "MOTHERSON", "FORCEMOT", "HYUNDAI",
    ],
    "Healthcare": [
        "APOLLOHOSP", "DIVISLAB", "ALKEM", "MANKIND", "LUPIN", "GLENMARK",
        "SUNPHARMA", "AUROPHARMA", "LAURUSLABS", "CIPLA", "DRREDDY",
        "ZYDUSLIFE", "TORNTPHARM", "MAXHEALTH", "FORTIS", "BIOCON",
    ],
    "Finance": [
        "CHOLAFIN", "BAJAJFINSV", "BAJFINANCE", "SBILIFE", "HDFCLIFE",
        "LICHSGFIN", "PFC", "SHRIRAMFIN", "BSE", "MUTHOOTFIN", "ICICIGI",
        "MFSL", "SBICARD", "RECLTD", "MCX", "NUVAMA", "CDSL", "LTF",
        "JIOFIN", "ABCAPITAL", "MANAPPURAM", "360ONE",
    ],
    "Realty": [
        "PHOENIXLTD", "GODREJPROP", "OBEROIRLTY", "LODHA", "PRESTIGE", "DLF",
    ],
    "Metal": [
        "APLAPOLLO", "JSWSTEEL", "JINDALSTEL", "HINDALCO", "VEDL",
        "ADANIENT", "HINDZINC", "NATIONALUM", "TATASTEEL", "SAIL",
    ],
    "Energy": [
        "POWERINDIA", "ABB", "GVT&D", "SIEMENS", "ADANIENSOL", "RELIANCE",
        "CGPOWER", "JSWENERGY", "COALINDIA", "BHEL", "ADANIGREEN", "OIL",
        "HINDPETRO", "TATAPOWER", "NTPC", "BPCL", "PETRONET", "ONGC",
        "ADANIPOWER", "GAIL", "SOLARINDS", "WAAREEENER",
    ],
    "PSE": [
        "BEL", "COALINDIA", "COCHINSHIP", "NBCC", "NHPC", "NTPC", "OIL",
        "ONGC", "POWERGRID", "HAL", "CONCOR", "BHEL", "IRFC", "RVNL",
        "IOC", "BDL", "IREDA",
    ],
    "FMCG": [
        "BRITANNIA", "COLPAL", "DABUR", "GODREJCP", "HINDUNILVR", "ITC",
        "MARICO", "NESTLEIND", "TATACONSUM", "UNITDSPR", "VBL", "RADICO",
        "PATANJALI",
    ],
    "Service": [
        "DMART", "BHARTIARTL", "ADANIPORTS", "NAUKRI", "INDIGO", "INDHOTEL",
        "ETERNAL", "SWIGGY",
    ],
    "Infra": [
        "GRASIM", "MAZDOCK", "DALBHARAT", "UPL", "ULTRACEMCO", "SHREECEM",
        "PIIND", "AMBUJACEM", "LT", "CUMMINSIND", "ADANIPORTS", "INDUSTOWER",
        "POLYCAB",
    ],
    "Consumer Durables": [
        "DIXON", "AMBER", "TITAN", "HAVELLS", "VOLTAS", "BLUESTARCO",
        "PGEL", "KALYANKJIL", "CROMPTON", "PAGEIND", "KEI", "KAYNES",
        "SUPREMEIND", "TRENT", "ASIANPAINT", "ASTRAL", "PIDILITIND", "SRF",
    ],
}

# Required by nse_data.py
SECTOR_INDICES: List[Dict[str, Any]] = [
    {"display": "BANKNIFTY", "aliases": ["BANKNIFTY", "NIFTY BANK"]},
    {"display": "CNXIT", "aliases": ["NIFTY IT", "CNXIT"]},
    {"display": "CNXAUTO", "aliases": ["NIFTY AUTO", "CNXAUTO"]},
    {"display": "NIFTY_HEALTHCARE", "aliases": ["NIFTY HEALTHCARE", "NIFTY HEALTHCARE INDEX"]},
    {"display": "CNXFINANCE", "aliases": ["FINNIFTY", "NIFTY FIN SERVICE", "CNXFINANCE"]},
    {"display": "CNXREALTY", "aliases": ["NIFTY REALTY", "CNXREALTY"]},
    {"display": "CNXMETAL", "aliases": ["NIFTY METAL", "CNXMETAL"]},
    {"display": "CNXENERGY", "aliases": ["NIFTY ENERGY", "CNXENERGY"]},
    {"display": "CNXINFRA", "aliases": ["NIFTY INFRA", "CNXINFRA"]},
    {"display": "CNXSERVICE", "aliases": ["NIFTY SERV SECTOR", "CNXSERVICE"]},
    {"display": "NIFTY_CONSR_DURBL", "aliases": ["NIFTY CONSR DURBL", "NIFTY CONSR DURABLES"]},
    {"display": "CNXFMCG", "aliases": ["NIFTY FMCG", "CNXFMCG"]},
    {"display": "CNXPSE", "aliases": ["NIFTY PSE", "CNXPSE"]},
]
BENCHMARK_ALIASES: List[str] = ["NIFTY", "NIFTY 50", "NIFTY50"]
SYMBOL_ALIASES: Dict[str, List[str]] = {
    "BAJAJ-AUTO": ["BAJAJ-AUTO", "BAJAJ_AUTO"],
    "BAJAJ_AUTO": ["BAJAJ-AUTO", "BAJAJ_AUTO"],
    "LTM": ["LTM", "LTIM"],
    "TMPV": ["TMPV", "TATAMOTORS"],
    "ETERNAL": ["ETERNAL", "ZOMATO"],
    "GVT&D": ["GVT&D", "GET&D"],
    "M&M": ["M&M"],
}


# =====================================================================
# MATH PRIMITIVES (Exact TradingView Pine v5/v6 parity)
# =====================================================================
def compute_sma(values: np.ndarray, length: int) -> np.ndarray:
    if len(values) < length or length <= 0:
        return np.full(len(values), np.nan, dtype=float)
    return pd.Series(values, dtype=float).rolling(length, min_periods=length).mean().to_numpy(dtype=float)


def compute_ema(values: np.ndarray, length: int) -> np.ndarray:
    n = len(values)
    out = np.full(n, np.nan, dtype=float)
    if n < length or length <= 0:
        return out
    vals = values.tolist()
    isnan = math.isnan
    run = 0
    seed = -1
    for i in range(n):
        if not isnan(vals[i]):
            run += 1
            if run == length:
                seed = i
                break
        else:
            run = 0
    if seed == -1:
        return out
    alpha = 2.0 / (float(length) + 1.0)
    one_m = 1.0 - alpha
    res = [math.nan] * n
    prev = sum(vals[seed - length + 1 : seed + 1]) / float(length)
    res[seed] = prev
    for i in range(seed + 1, n):
        v = vals[i]
        if not isnan(v):
            prev = alpha * v + one_m * prev
        res[i] = prev
    return np.asarray(res, dtype=float)


def compute_rma(values: np.ndarray, length: int) -> np.ndarray:
    n = len(values)
    out = np.full(n, np.nan, dtype=float)
    if n < length or length <= 0:
        return out
    vals = values.tolist()
    isnan = math.isnan
    run = 0
    seed = -1
    for i in range(n):
        if not isnan(vals[i]):
            run += 1
            if run == length:
                seed = i
                break
        else:
            run = 0
    if seed == -1:
        return out
    alpha = 1.0 / float(length)
    one_m = 1.0 - alpha
    res = [math.nan] * n
    prev = sum(vals[seed - length + 1 : seed + 1]) / float(length)
    res[seed] = prev
    for i in range(seed + 1, n):
        v = vals[i]
        if not isnan(v):
            prev = alpha * v + one_m * prev
        res[i] = prev
    return np.asarray(res, dtype=float)


def compute_wma(values: np.ndarray, length: int) -> np.ndarray:
    if len(values) < length or length <= 0:
        return np.full(len(values), np.nan, dtype=float)
    w = np.arange(1, length + 1, dtype=float)
    ws = w.sum()
    return (
        pd.Series(values, dtype=float)
        .rolling(length, min_periods=length)
        .apply(lambda x: float(np.dot(x, w) / ws), raw=True)
        .to_numpy(dtype=float)
    )


def compute_vwma(values: np.ndarray, volume: np.ndarray, length: int) -> np.ndarray:
    if volume is None or len(volume) != len(values) or np.nansum(volume) <= 0:
        return compute_sma(values, length)
    pv = pd.Series(values * volume, dtype=float).rolling(length, min_periods=length).sum()
    vs = pd.Series(volume, dtype=float).rolling(length, min_periods=length).sum()
    return np.where(vs.to_numpy() > 0, (pv / vs).to_numpy(), np.nan).astype(float)


def compute_ma(values: np.ndarray, length: int, ma_type: str, volume: Optional[np.ndarray] = None) -> np.ndarray:
    mt = str(ma_type).upper().strip()
    if mt == "EMA":
        return compute_ema(values, length)
    if mt in ("SMMA (RMA)", "RMA", "SMMA"):
        return compute_rma(values, length)
    if mt == "WMA":
        return compute_wma(values, length)
    if mt == "VWMA":
        return compute_vwma(values, volume if volume is not None else np.zeros_like(values), length)
    return compute_sma(values, length)


def compute_stdev_pop(values: np.ndarray, length: int) -> np.ndarray:
    """TradingView ta.stdev (population ddof=0)."""
    return pd.Series(values, dtype=float).rolling(length, min_periods=length).std(ddof=0).to_numpy(dtype=float)


def compute_rsi(values: np.ndarray, length: int) -> np.ndarray:
    n = len(values)
    out = np.full(n, np.nan, dtype=float)
    if n < length + 1 or length <= 0:
        return out
    diff = np.full(n, np.nan, dtype=float)
    diff[1:] = np.diff(values)
    up = np.where(np.isnan(diff), np.nan, np.maximum(diff, 0.0))
    dn = np.where(np.isnan(diff), np.nan, np.maximum(-diff, 0.0))
    ru, rd = compute_rma(up, length), compute_rma(dn, length)
    for i in range(n):
        u, d = ru[i], rd[i]
        if math.isnan(u) or math.isnan(d):
            continue
        out[i] = 100.0 if d == 0.0 else (0.0 if u == 0.0 else 100.0 - 100.0 / (1.0 + u / d))
    return out


def compute_stoch_mi(
    high: np.ndarray, low: np.ndarray, close: np.ndarray,
    length_k: int = 21, length_d: int = 3, length_ema: int = 3,
) -> Tuple[np.ndarray, np.ndarray]:
    n = len(close)
    if n < length_k + length_d:
        return np.full(n, np.nan), np.full(n, np.nan)
    hh = pd.Series(high, dtype=float).rolling(length_k, min_periods=length_k).max().to_numpy(dtype=float)
    ll = pd.Series(low, dtype=float).rolling(length_k, min_periods=length_k).min().to_numpy(dtype=float)
    hl_r = hh - ll
    rel_r = close - (hh + ll) * 0.5
    num = compute_ema(compute_ema(rel_r, length_d), length_d)
    den = compute_ema(compute_ema(hl_r, length_d), length_d)
    smi = np.full(n, np.nan, dtype=float)
    for i in range(n):
        if math.isnan(num[i]) or math.isnan(den[i]):
            continue
        smi[i] = 0.0 if den[i] == 0.0 else 200.0 * (num[i] / den[i])
    return smi, compute_ema(smi, length_ema)


def compute_msh_msl(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> Dict[str, Any]:
    """Exact Pine MSH/MSL pivot & negation tracking + active Coil Box boundaries."""
    n = len(close)
    active: List[Dict[str, Any]] = []
    bos_events: List[Dict[str, Any]] = []

    def _ph(i: int, lr: int) -> bool:
        if i - lr < 0 or i + lr >= n:
            return False
        v = high[i]
        return all(high[j] < v for j in range(i - lr, i + lr + 1) if j != i)

    def _pl(i: int, lr: int) -> bool:
        if i - lr < 0 or i + lr >= n:
            return False
        v = low[i]
        return all(low[j] > v for j in range(i - lr, i + lr + 1) if j != i)

    seen = set()
    for i in range(1, n):
        allow_h = low[i] < low[i - 1]
        allow_l = high[i] > high[i - 1]
        for lr in (1, 2):
            idx = i - lr
            if idx >= lr:
                if allow_h and _ph(idx, lr) and (idx, 1) not in seen:
                    seen.add((idx, 1))
                    active.append({"bar": idx, "level": float(high[idx]), "typ": 1})
                if allow_l and _pl(idx, lr) and (idx, -1) not in seen:
                    seen.add((idx, -1))
                    active.append({"bar": idx, "level": float(low[idx]), "typ": -1})
        ci = close[i]
        keep = []
        for s in active:
            if s["typ"] == 1 and ci > s["level"]:
                bos_events.append({"bar": i, "typ": 1, "level": s["level"]})
            elif s["typ"] == -1 and ci < s["level"]:
                bos_events.append({"bar": i, "typ": -1, "level": s["level"]})
            else:
                keep.append(s)
        active = keep

    last_c = float(close[-1]) if n > 0 else 0.0
    msh_above = sorted([s["level"] for s in active if s["typ"] == 1 and s["level"] >= last_c * 0.999])
    msl_below = sorted([s["level"] for s in active if s["typ"] == -1 and s["level"] <= last_c * 1.001], reverse=True)
    return {
        "active": active,
        "nearest_msh": msh_above[0] if msh_above else None,
        "nearest_msl": msl_below[0] if msl_below else None,
        "last_bos": bos_events[-1] if bos_events else None,
        "bos_events": bos_events[-12:],
        "msh_count": len(msh_above),
        "msl_count": len(msl_below),
    }


def _ts_to_epoch_ns(series: pd.Series) -> np.ndarray:
    return pd.to_datetime(series, utc=True, errors="coerce").astype("int64").to_numpy()


def _fmt_t(ts: Optional[pd.Timestamp], scan_tf: str) -> str:
    if ts is None or pd.isna(ts):
        return ""
    t = ts.tz_convert(IST) if ts.tzinfo else ts.tz_localize(IST)
    return t.strftime("%d/%m") if str(scan_tf).upper() == "D" else t.strftime("%d/%m %H:%M")


def _align_bench(stock_ts: pd.Series, b_ns: Optional[np.ndarray], b_cl: Optional[np.ndarray]) -> Optional[np.ndarray]:
    if b_ns is None or b_cl is None or len(b_ns) == 0:
        return None
    s_ns = _ts_to_epoch_ns(stock_ts)
    idx = np.searchsorted(b_ns, s_ns, side="right") - 1
    out = np.full(len(s_ns), np.nan, dtype=float)
    ok = idx >= 0
    out[ok] = b_cl[idx[ok]]
    return out


def _period_key(ts_series: pd.Series, bo_mode: str = "PD") -> np.ndarray:
    s = pd.to_datetime(ts_series, errors="coerce")
    s = s.dt.tz_convert(IST) if s.dt.tz is not None else s.dt.tz_localize(IST)
    m = str(bo_mode).upper()
    if m == "PW":
        iso = s.dt.isocalendar()
        return (iso["year"].astype(str) + "-W" + iso["week"].astype(str)).to_numpy()
    if m == "PM":
        return s.dt.strftime("%Y-%m").to_numpy()
    return s.dt.strftime("%Y-%m-%d").to_numpy()


def _prev_levels(df: pd.DataFrame, bo_mode: str = "PD", min_body_pct: float = 0.33) -> Dict[str, Any]:
    pkeys = _period_key(df["timestamp"], bo_mode)
    up = pd.unique(pkeys)
    if len(up) < 2:
        return {"ph": None, "pl": None, "p50": None, "po": None, "pc": None, "bo_dir": 0, "bo_time": ""}
    pm = pkeys == up[-2]
    cm = pkeys == up[-1]
    ph = float(df["high"].to_numpy()[pm].max())
    pl = float(df["low"].to_numpy()[pm].min())
    po = float(df["open"].to_numpy()[pm][0])
    pc = float(df["close"].to_numpy()[pm][-1])
    op, cl = df["open"].to_numpy(dtype=float), df["close"].to_numpy(dtype=float)
    ts_l = pd.to_datetime(df["timestamp"]).tolist()
    bo_dir, bo_t = 0, ""
    for i in np.where(cm)[0]:
        bp = abs(cl[i] - op[i]) / op[i] if op[i] > 0 else 0.0
        if cl[i] > ph and (i == 0 or cl[i - 1] <= ph) and bp >= min_body_pct / 100.0:
            bo_dir, bo_t = 1, _fmt_t(ts_l[i], "5")
        elif cl[i] < pl and (i == 0 or cl[i - 1] >= pl) and bp >= min_body_pct / 100.0:
            bo_dir, bo_t = -1, _fmt_t(ts_l[i], "5")
    return {"ph": ph, "pl": pl, "p50": (ph + pl) * 0.5, "po": po, "pc": pc, "bo_dir": bo_dir, "bo_time": bo_t}


def _sf(v: Any, d: int = 2) -> Optional[float]:
    try:
        fv = float(v)
        return None if (math.isnan(fv) or math.isinf(fv)) else round(fv, d)
    except Exception:
        return None


def _last_cross(a: np.ndarray, b: np.ndarray) -> Tuple[int, int]:
    for i in range(len(a) - 1, 0, -1):
        if any(math.isnan(x) for x in (a[i], a[i - 1], b[i], b[i - 1])):
            continue
        if a[i] > b[i] and a[i - 1] <= b[i - 1]:
            return i, 1
        if a[i] < b[i] and a[i - 1] >= b[i - 1]:
            return i, -1
    return -1, 0


# =====================================================================
# MAIN ANALYZER (Single Symbol -> Complete BBM State + Trade Blueprint)
# =====================================================================
def analyze_symbol_from_candles(
    symbol: str,
    df_candles: pd.DataFrame,
    df_bench: Optional[pd.DataFrame] = None,
    scan_tf: str = "15",
    bb_len: int = BB_LEN,
    bb_ma_type: str = "SMA",
    bb_outer_mult: float = BB_MULT_OUTER,
    bb_inner_mult: float = BB_MULT_INNER,
    bo_period: str = "PD",
    bo_candle_size: float = 0.33,
    rsi_sweet_low: float = RSI21_SWEET_LOW,
    rsi_sweet_high: float = RSI21_SWEET_HIGH,
    sqz_pct_thr: float = 25.0,
    smi_fast: Tuple[int, int, int] = SMI_FAST,
    smi_smooth: Tuple[int, int, int] = SMI_SMOOTH,
    live_ltp: Optional[float] = None,
) -> Dict[str, Any]:
    if df_candles is None or df_candles.empty or len(df_candles) < max(bb_len + 5, 30):
        return {"Symbol": symbol, "HasData": False}

    df = df_candles.copy().sort_values("timestamp").reset_index(drop=True)
    if live_ltp is not None and live_ltp > 0:
        df.loc[df.index[-1], "close"] = float(live_ltp)
        df.loc[df.index[-1], "high"] = max(float(df.loc[df.index[-1], "high"]), float(live_ltp))
        df.loc[df.index[-1], "low"] = min(float(df.loc[df.index[-1], "low"]), float(live_ltp))

    o = df["open"].to_numpy(dtype=float)
    h = df["high"].to_numpy(dtype=float)
    l = df["low"].to_numpy(dtype=float)
    c = df["close"].to_numpy(dtype=float)
    v = df["volume"].to_numpy(dtype=float) if "volume" in df.columns else np.zeros(len(df), dtype=float)
    ts_l = pd.to_datetime(df["timestamp"]).tolist()
    n = len(c)
    ltp = float(c[-1])

    pkeys_d = _period_key(df["timestamp"], "PD")
    ud = pd.unique(pkeys_d)
    pdc = float(c[pkeys_d == ud[-2]][-1]) if len(ud) >= 2 else float(o[0])
    pct_chg = ((ltp - pdc) / pdc * 100.0) if pdc > 0 else 0.0

    # 1. 2× Bollinger Bands
    basis = compute_ma(c, int(bb_len), bb_ma_type, v)
    sd = compute_stdev_pop(c, int(bb_len))
    up_out = basis + bb_outer_mult * sd
    lo_out = basis - bb_outer_mult * sd
    up_in = basis + bb_inner_mult * sd
    lo_in = basis - bb_inner_mult * sd

    mom_arr = np.zeros(n, dtype=int)
    for i in range(n):
        if math.isnan(up_in[i]) or math.isnan(lo_in[i]):
            continue
        mom_arr[i] = 1 if c[i] > up_in[i] else (-1 if c[i] < lo_in[i] else 0)
    mom = int(mom_arr[-1])
    bbm_lbl = "Up Momentum" if mom == 1 else ("Down Momentum" if mom == -1 else "No Momentum")

    flip_i, flip_dir = -1, 0
    for i in range(n - 1, 0, -1):
        if mom_arr[i] != 0 and mom_arr[i] != mom_arr[i - 1]:
            flip_i, flip_dir = i, int(mom_arr[i])
            break
    bbm_bars_ago = (n - 1 - flip_i) if flip_i >= 0 else 999
    bbm_time = _fmt_t(ts_l[flip_i], scan_tf) if flip_i >= 0 else ""

    last_b = float(basis[-1]) if not math.isnan(basis[-1]) else ltp
    last_sd = float(sd[-1]) if not math.isnan(sd[-1]) else 0.0
    z = ((ltp - last_b) / last_sd) if last_sd > 1e-12 else 0.0
    is_ext_b = z > bb_outer_mult
    is_ext_s = z < -bb_outer_mult
    is_ext = is_ext_b or is_ext_s

    bw_arr = np.where(basis > 0, (up_out - lo_out) / basis * 100.0, np.nan)
    bw_last = float(bw_arr[-1]) if not math.isnan(bw_arr[-1]) else np.nan
    bw_win = bw_arr[max(0, n - 60):]
    bw_ok = bw_win[~np.isnan(bw_win)]
    bw_rank = float(np.sum(bw_ok <= bw_last) / len(bw_ok) * 100.0) if (len(bw_ok) >= 10 and not math.isnan(bw_last)) else 50.0
    is_sqz = bw_rank <= float(sqz_pct_thr)
    prev_ok = bw_arr[max(0, n - 4) : n - 1]
    prev_ok = prev_ok[~np.isnan(prev_ok)]
    was_sqz = (len(prev_ok) > 0 and len(bw_ok) >= 10 and (np.sum(bw_ok <= float(prev_ok.min())) / len(bw_ok) * 100.0) <= float(sqz_pct_thr))
    is_sqz_rel = bool(was_sqz and not math.isnan(bw_last) and mom != 0 and bw_last > float(prev_ok.min()) * 1.03)

    # 2. Strength Meter (SM) & RSI(21)
    sm_str = compute_rsi(compute_ma(c, SM_RSI_LEN, SM_MA_TYPE, v), SM_RSI_LEN)
    sm_mtr = compute_ma(sm_str, SM_METER_LEN, SM_METER_TYPE, v)
    lstr, lmtr = sm_str[-1], sm_mtr[-1]
    sm_bull = (not math.isnan(lstr) and not math.isnan(lmtr) and lstr > lmtr)
    sm_ci, sm_cd = _last_cross(sm_str, sm_mtr)
    sm_bars_ago = (n - 1 - sm_ci) if sm_ci >= 0 else 999
    sm_time = _fmt_t(ts_l[sm_ci], scan_tf) if sm_ci >= 0 else ""

    rsi21 = compute_rsi(c, RSI21_LEN)
    lrsi = rsi21[-1]
    rsi_sb = (not math.isnan(lrsi) and rsi_sweet_low < lrsi <= rsi_sweet_high)
    rsi_ss = (not math.isnan(lrsi) and (100.0 - rsi_sweet_high) <= lrsi < (100.0 - rsi_sweet_low))

    # 3. MSH / MSL Structure + Coil Box Metrics
    st_info = compute_msh_msl(h, l, c)
    n_msh = st_info["nearest_msh"]
    n_msl = st_info["nearest_msl"]
    last_bos = st_info["last_bos"]
    bos_bars_ago = (n - 1 - int(last_bos["bar"])) if last_bos else 999
    bos_dir = int(last_bos["typ"]) if (last_bos and bos_bars_ago <= 5) else 0
    bos_time = _fmt_t(ts_l[last_bos["bar"]], scan_tf) if last_bos else ""

    msh_dist = ((n_msh - ltp) / ltp * 100.0) if (n_msh and ltp > 0) else None
    msl_dist = ((ltp - n_msl) / ltp * 100.0) if (n_msl and ltp > 0) else None
    if n_msh and n_msl and n_msh > n_msl and ltp > 0:
        box_pct = (n_msh - n_msl) / ltp * 100.0
        box_pos = max(0.0, min(100.0, (ltp - n_msl) / (n_msh - n_msl) * 100.0))
    else:
        box_pct = None
        box_pos = None

    # 4. Previous Levels
    plvl = _prev_levels(df, bo_period, bo_candle_size)

    # 5. Dual Stoch MI (editable Fast & Smooth profiles)
    sf_p = tuple(max(1, int(x)) for x in (smi_fast or SMI_FAST)[:3])
    ss_p = tuple(max(1, int(x)) for x in (smi_smooth or SMI_SMOOTH)[:3])
    if len(sf_p) != 3:
        sf_p = SMI_FAST
    if len(ss_p) != 3:
        ss_p = SMI_SMOOTH
    smi_f, smi_fs = compute_stoch_mi(h, l, c, *sf_p)
    smi_s, smi_ss = compute_stoch_mi(h, l, c, *ss_p)
    lsmi_f, lsmi_fs = smi_f[-1], smi_fs[-1]
    lsmi_s, lsmi_ss = smi_s[-1], smi_ss[-1]
    smif_bull = (not math.isnan(lsmi_f) and not math.isnan(lsmi_fs) and lsmi_f > lsmi_fs)
    smis_bull = (not math.isnan(lsmi_s) and not math.isnan(lsmi_ss) and lsmi_s > lsmi_ss)
    has_smis = not math.isnan(lsmi_s)
    smi_dual_bull = smif_bull and (smis_bull if has_smis else True)
    smi_dual_bear = (not smif_bull) and ((not smis_bull) if has_smis else True)

    # 6. CRS (NIFTY, 50)
    b_ns = _ts_to_epoch_ns(df_bench["timestamp"]) if (df_bench is not None and not df_bench.empty) else None
    b_cl = df_bench["close"].to_numpy(dtype=float) if (df_bench is not None and not df_bench.empty) else None
    ab = _align_bench(df["timestamp"], b_ns, b_cl)
    crs_pct, crs_val, crs_ma_v, crs_bull, crs_rising, has_crs = np.nan, np.nan, np.nan, False, False, False
    if ab is not None:
        vb = (~np.isnan(ab)) & (ab > 0)
        ca = np.full(n, np.nan)
        ca[vb] = c[vb] / ab[vb]
        cm = compute_sma(ca, CRS_SMA_LEN)
        if not math.isnan(ca[-1]) and not math.isnan(cm[-1]) and cm[-1] > 0:
            has_crs = True
            crs_val, crs_ma_v = float(ca[-1]), float(cm[-1])
            crs_pct = (crs_val / crs_ma_v - 1.0) * 100.0
            crs_bull = crs_val > crs_ma_v
            crs_rising = n >= 4 and not math.isnan(ca[-4]) and crs_val > float(ca[-4])

    # Conviction Score (0–100) for Bull & Bear (pure 2-BB + SM + RSI + Dual SMI + CRS + MSH/MSL)
    def _calc(side: int) -> Tuple[int, List[str]]:
        ib = side == 1
        pts = 0
        hits: List[str] = []
        # 2-BB (30)
        if mom == side:
            pts += 22 if ((ib and not is_ext_b) or (not ib and not is_ext_s)) else 11
            hits.append("BBM")
        if (ib and ltp > last_b) or (not ib and ltp < last_b):
            pts += 8
        # Strength Meter (17)
        if (ib and sm_bull) or (not ib and not sm_bull and not math.isnan(lstr)):
            pts += 17
            hits.append("SM")
        # Dual Stoch MI (23)
        if (ib and smif_bull) or (not ib and not smif_bull and not math.isnan(lsmi_f)):
            pts += 11
            hits.append("SMI-F")
        if has_smis and ((ib and smis_bull) or (not ib and not smis_bull)):
            pts += 8
            hits.append("SMI-S")
        if not math.isnan(lsmi_f) and ((ib and lsmi_f > 0) or (not ib and lsmi_f < 0)):
            pts += 4
        # RSI(21) (8)
        if (ib and rsi_sb) or (not ib and rsi_ss):
            pts += 8
            hits.append("RSI★")
        elif not math.isnan(lrsi) and ((ib and lrsi > 50) or (not ib and lrsi < 50)):
            pts += 4
        # CRS (12)
        if has_crs:
            if (ib and crs_bull) or (not ib and not crs_bull):
                pts += 9
                hits.append("CRS")
            if (ib and crs_rising) or (not ib and not crs_rising):
                pts += 3
        else:
            pts += 6
        # Structure BOS / BO (+10)
        if bos_dir == side:
            pts += 10
            hits.append("BOS")
        elif plvl.get("bo_dir") == side:
            pts += 6
            hits.append(bo_period)
        # Outer-BB Exhaustion Guard (-12)
        if (ib and is_ext_b) or (not ib and is_ext_s):
            pts -= 12
            hits.append("EXT!")
        return max(0, min(100, pts)), hits

    bull_sc, bull_h = _calc(1)
    bear_sc, bear_h = _calc(-1)
    if bull_sc >= bear_sc:
        bias, score, hits = 1, bull_sc, bull_h
    else:
        bias, score, hits = -1, bear_sc, bear_h

    # 4-Lane Classification (the new core idea!)
    if is_ext:
        lane = "EXTREME"
        tag = "CLIMAX ▲" if is_ext_b else "CLIMAX ▼"
    elif (is_sqz_rel or (bos_dir == bias and bos_bars_ago <= 4 and bbm_bars_ago <= 8)) and mom == bias:
        lane = "IGNITION"
        tag = ("SQZ-IGN ▲" if bias == 1 else "SQZ-IGN ▼") if is_sqz_rel else ("BOS-IGN ▲" if bias == 1 else "BOS-IGN ▼")
    elif mom == 0:
        lane = "COIL"
        tag = "SQUEEZE COIL" if (is_sqz or (box_pct is not None and box_pct < 2.2)) else "RANGE COIL"
    else:
        lane = "MOMENTUM"
        tag = "UP WAVE ▲" if mom == 1 else "DN WAVE ▼"

    # Trade Blueprint (Exact Entry / Stop / Outer-BB Target / R:R)
    ib = bias == 1
    trigger = n_msh if (ib and n_msh) else (n_msl if (not ib and n_msl) else (float(up_in[-1]) if ib else float(lo_in[-1])))
    stop = float(last_b) if mom == bias else (n_msl if (ib and n_msl) else (n_msh if (not ib and n_msh) else float(last_b)))
    target = float(up_out[-1]) if ib else float(lo_out[-1])
    risk = abs(ltp - stop)
    reward = abs(target - ltp)
    rr_ratio = round(reward / risk, 2) if risk > ltp * 0.0005 else None

    return {
        "Symbol": symbol,
        "HasData": True,
        "LTP": round(ltp, 2),
        "% CHG": round(pct_chg, 2),
        "Score": score,
        "Bull Score": bull_sc,
        "Bear Score": bear_sc,
        "Bias": bias,
        "Lane": lane,
        "Tag": tag,
        "Hits": hits,
        "Confluence": f"{len([h for h in hits if h != 'EXT!'])}/6",
        # 2-BB
        "BBM": bbm_lbl,
        "bbm_dir": mom,
        "BBM Time": bbm_time,
        "Z-Score": round(z, 2),
        "BB Width%": _sf(bw_last, 2),
        "bw_rank": round(bw_rank, 1),
        "is_sqz": bool(is_sqz),
        "is_sqz_rel": bool(is_sqz_rel),
        "is_ext": bool(is_ext),
        "BB Upper": _sf(up_out[-1]),
        "BB InnerU": _sf(up_in[-1]),
        "BB Basis": _sf(last_b),
        "BB InnerL": _sf(lo_in[-1]),
        "BB Lower": _sf(lo_out[-1]),
        # Strength Meter (SM) + RSI(21)
        "SM Str": _sf(lstr, 1),
        "Meter": _sf(lmtr, 1),
        "sm_bull": bool(sm_bull),
        "SM Time": sm_time,
        "sm_bars_ago": sm_bars_ago,
        "RSI(21)": _sf(lrsi, 1),
        "rsi_sweet": bool(rsi_sb or rsi_ss),
        "rsi_sweet_bull": bool(rsi_sb),
        "rsi_sweet_bear": bool(rsi_ss),
        # Dual Stoch MI
        "SMI Fast": _sf(lsmi_f, 1),
        "SMI Fast Sig": _sf(lsmi_fs, 1),
        "smif_bull": bool(smif_bull),
        "SMI Smooth": _sf(lsmi_s, 1),
        "SMI Smooth Sig": _sf(lsmi_ss, 1),
        "smis_bull": bool(smis_bull),
        "has_smis": bool(has_smis),
        "smi_dual_bull": bool(smi_dual_bull),
        "smi_dual_bear": bool(smi_dual_bear),
        # Structure & Coil Box
        "MSH": _sf(n_msh),
        "MSL": _sf(n_msl),
        "msh_dist": _sf(msh_dist, 2),
        "msl_dist": _sf(msl_dist, 2),
        "Box Tight%": _sf(box_pct, 2),
        "box_pos": _sf(box_pos, 1),
        "bos_dir": bos_dir,
        "bos_time": bos_time,
        # Prev Levels
        "PH": _sf(plvl.get("ph")),
        "PL": _sf(plvl.get("pl")),
        "P50": _sf(plvl.get("p50")),
        "PO": _sf(plvl.get("po")),
        "PC": _sf(plvl.get("pc")),
        "BO Time": plvl.get("bo_time", ""),
        "bo_dir": int(plvl.get("bo_dir", 0)),
        # CRS
        "CRS": _sf(crs_val, 4),
        "CRS SMA50": _sf(crs_ma_v, 4),
        "CRS vs 50%": _sf(crs_pct, 2) if has_crs else None,
        "crs_bull": bool(crs_bull),
        "crs_rising": bool(crs_rising),
        "has_crs": bool(has_crs),
        # Blueprint
        "Trigger": _sf(trigger),
        "Stop": _sf(stop),
        "Target": _sf(target),
        "R:R Ratio": rr_ratio,
    }


def analyze_symbol_from_ohlc(
    symbol: str, last_price: float, prev_day_close: Optional[float] = None,
    bo_prev_h: Optional[float] = None, bo_prev_l: Optional[float] = None,
) -> Dict[str, Any]:
    lp = float(last_price or 0.0)
    if lp <= 0:
        return {"Symbol": symbol, "HasData": False}
    pdc = float(prev_day_close or lp)
    pct = ((lp - pdc) / pdc * 100.0) if pdc > 0 else 0.0
    return {
        "Symbol": symbol, "HasData": True, "LTP": round(lp, 2), "% CHG": round(pct, 2),
        "Score": 0, "Bull Score": 0, "Bear Score": 0, "Bias": 1 if pct >= 0 else -1,
        "Lane": "COIL", "Tag": "EOD ONLY", "Hits": [], "Confluence": "0/6",
        "BBM": "No Momentum", "bbm_dir": 0, "BBM Time": "", "Z-Score": None,
        "BB Width%": None, "bw_rank": 50.0, "is_sqz": False, "is_sqz_rel": False, "is_ext": False,
        "SM Str": None, "Meter": None, "sm_bull": False, "SM Time": "", "sm_bars_ago": 999,
        "RSI(21)": None, "rsi_sweet": False, "rsi_sweet_bull": False, "rsi_sweet_bear": False,
        "SMI Fast": None, "SMI Fast Sig": None, "smif_bull": False,
        "SMI Smooth": None, "SMI Smooth Sig": None, "smis_bull": False, "has_smis": False,
        "smi_dual_bull": False, "smi_dual_bear": False,
        "MSH": None, "MSL": None, "msh_dist": None, "msl_dist": None, "Box Tight%": None, "box_pos": None,
        "bos_dir": 0, "bos_time": "", "PH": _sf(bo_prev_h), "PL": _sf(bo_prev_l),
        "BO Time": "", "bo_dir": 0, "CRS": None, "CRS SMA50": None, "CRS vs 50%": None,
        "crs_bull": False, "crs_rising": False, "has_crs": False,
        "Trigger": None, "Stop": None, "Target": None, "R:R Ratio": None,
    }


def build_workbench_chart_data(
    df_candles: Optional[pd.DataFrame],
    bench_ts_ns: Optional[np.ndarray] = None,
    bench_close: Optional[np.ndarray] = None,
    tf_label: str = "15",
    bb_len: int = BB_LEN,
    bb_ma_type: str = "SMA",
    bb_outer_mult: float = BB_MULT_OUTER,
    bb_inner_mult: float = BB_MULT_INNER,
    smi_fast: Tuple[int, int, int] = SMI_FAST,
    smi_smooth: Tuple[int, int, int] = SMI_SMOOTH,
    max_bars: int = 84,
    live_ltp: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    if df_candles is None or df_candles.empty or len(df_candles) < 12:
        return None
    df = df_candles.copy().sort_values("timestamp").reset_index(drop=True)
    if live_ltp is not None and live_ltp > 0:
        df.loc[df.index[-1], "close"] = float(live_ltp)
        df.loc[df.index[-1], "high"] = max(float(df.loc[df.index[-1], "high"]), float(live_ltp))
        df.loc[df.index[-1], "low"] = min(float(df.loc[df.index[-1], "low"]), float(live_ltp))

    o = df["open"].to_numpy(dtype=float)
    h = df["high"].to_numpy(dtype=float)
    l = df["low"].to_numpy(dtype=float)
    c = df["close"].to_numpy(dtype=float)
    v = df["volume"].to_numpy(dtype=float) if "volume" in df.columns else np.zeros(len(df), dtype=float)
    ts_l = pd.to_datetime(df["timestamp"]).tolist()
    n = len(c)

    basis = compute_ma(c, int(bb_len), bb_ma_type, v)
    sd = compute_stdev_pop(c, int(bb_len))
    up_out, lo_out = basis + bb_outer_mult * sd, basis - bb_outer_mult * sd
    up_in, lo_in = basis + bb_inner_mult * sd, basis - bb_inner_mult * sd

    sm_str = compute_rsi(compute_ma(c, SM_RSI_LEN, SM_MA_TYPE, v), SM_RSI_LEN)
    sm_mtr = compute_ma(sm_str, SM_METER_LEN, SM_METER_TYPE, v)
    rsi21 = compute_rsi(c, RSI21_LEN)
    sf_p = tuple(max(1, int(x)) for x in (smi_fast or SMI_FAST)[:3])
    ss_p = tuple(max(1, int(x)) for x in (smi_smooth or SMI_SMOOTH)[:3])
    if len(sf_p) != 3:
        sf_p = SMI_FAST
    if len(ss_p) != 3:
        ss_p = SMI_SMOOTH
    smi_f, smi_fs = compute_stoch_mi(h, l, c, *sf_p)
    smi_s, smi_ss = compute_stoch_mi(h, l, c, *ss_p)

    ab = _align_bench(df["timestamp"], bench_ts_ns, bench_close)
    crs, crs_ma = np.full(n, np.nan), np.full(n, np.nan)
    if ab is not None:
        vb = (~np.isnan(ab)) & (ab > 0)
        crs[vb] = c[vb] / ab[vb]
        crs_ma = compute_sma(crs, CRS_SMA_LEN)

    st_info = compute_msh_msl(h, l, c)
    plvl = _prev_levels(df, "PD")
    start = max(0, n - int(max_bars))

    # SM trend shading
    tr, tr_arr = 0, [0] * n
    for i in range(1, n):
        if not any(math.isnan(x) for x in (sm_str[i], sm_str[i - 1], sm_mtr[i], sm_mtr[i - 1])):
            if sm_str[i] > sm_mtr[i] and sm_str[i - 1] <= sm_mtr[i - 1]:
                tr = 1
            elif sm_str[i] < sm_mtr[i] and sm_str[i - 1] >= sm_mtr[i - 1]:
                tr = -1
        tr_arr[i] = tr

    bars = []
    times = []
    prev_ep = -1
    for i in range(start, n):
        t = ts_l[i]
        ti = t.tz_convert(IST) if t.tzinfo else t.tz_localize(IST)
        # Shift UTC epoch by +5:30 (+19800s) so TradingView lightweight-charts displays exact IST hours
        ep = int(ti.timestamp()) + 19800
        if ep <= prev_ep:
            ep = prev_ep + 1
        prev_ep = ep
        times.append(ep)
        lbl = ti.strftime("%d/%m") if str(tf_label).upper() == "D" else ti.strftime("%H:%M")
        bars.append([
            lbl, _sf(o[i]), _sf(h[i]), _sf(l[i]), _sf(c[i]),          # 0..4
            _sf(up_out[i]), _sf(up_in[i]), _sf(basis[i]),             # 5..7
            _sf(lo_in[i]), _sf(lo_out[i]),                            # 8..9
            _sf(sm_str[i], 1), _sf(sm_mtr[i], 1), tr_arr[i],          # 10..12
            _sf(smi_f[i], 1), _sf(smi_fs[i], 1),                      # 13..14 (Fast)
            _sf(smi_s[i], 1), _sf(smi_ss[i], 1),                      # 15..16 (Smooth)
            _sf(crs[i], 4), _sf(crs_ma[i], 4),                        # 17..18
        ])

    pins = [[s["bar"] - start, _sf(s["level"]), int(s["typ"])] for s in st_info["active"] if s["bar"] >= start]
    lc = float(c[-1])
    mom = "Up Momentum" if (not math.isnan(up_in[-1]) and lc > up_in[-1]) else ("Down Momentum" if (not math.isnan(lo_in[-1]) and lc < lo_in[-1]) else "No Momentum")
    return {
        "tf": str(tf_label), "mom": mom,
        "rsi21": _sf(rsi21[-1], 2),
        "sm_str": _sf(sm_str[-1], 2), "sm_mtr": _sf(sm_mtr[-1], 2),
        "smi_f": _sf(smi_f[-1], 1), "smi_fs": _sf(smi_fs[-1], 1),
        "smi_s": _sf(smi_s[-1], 1), "smi_ss": _sf(smi_ss[-1], 1),
        "crs": _sf(crs[-1], 4), "crs_ma": _sf(crs_ma[-1], 4),
        "msh_line": _sf(st_info["nearest_msh"]),
        "msl_line": _sf(st_info["nearest_msl"]),
        "ph": _sf(plvl.get("ph")), "pl": _sf(plvl.get("pl")),
        "bars": bars, "times": times, "pins": pins,
    }


def sort_scanner_df(df: pd.DataFrame, sort_by: str) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    if sort_by == "Alphabetical":
        return df.sort_values("Symbol", ascending=True, kind="mergesort").reset_index(drop=True)
    if sort_by == "Price":
        return df.sort_values("LTP", ascending=False, kind="mergesort").reset_index(drop=True)
    if sort_by == "% CHG":
        return df.sort_values("% CHG", ascending=False, key=lambda s: s.abs(), kind="mergesort").reset_index(drop=True)
    if sort_by == "Z-Score":
        return df.sort_values("Z-Score", ascending=False, key=lambda s: s.fillna(0).abs(), kind="mergesort").reset_index(drop=True)
    if sort_by == "BB Width%":
        return df.sort_values("BB Width%", ascending=True, na_position="last", kind="mergesort").reset_index(drop=True)
    if sort_by == "Box Tight%":
        return df.sort_values("Box Tight%", ascending=True, na_position="last", kind="mergesort").reset_index(drop=True)
    if sort_by == "R:R Ratio":
        return df.sort_values("R:R Ratio", ascending=False, na_position="last", kind="mergesort").reset_index(drop=True)
    if sort_by == "SMI Fast":
        return df.sort_values("SMI Fast", ascending=False, na_position="last", kind="mergesort").reset_index(drop=True)
    if sort_by == "SMI Smooth":
        return df.sort_values("SMI Smooth", ascending=False, na_position="last", kind="mergesort").reset_index(drop=True)
    if sort_by == "RSI(21)":
        return df.sort_values("RSI(21)", ascending=False, na_position="last", kind="mergesort").reset_index(drop=True)
    if sort_by == "CRS vs 50%":
        return df.sort_values("CRS vs 50%", ascending=False, na_position="last", kind="mergesort").reset_index(drop=True)
    return df.sort_values(["Score", "BB Width%"], ascending=[False, True], na_position="last", kind="mergesort").reset_index(drop=True)
