# MomentumDesk

A fast, light-mode multi-asset **BB Momentum (BBM) + MSH/MSL Structure + Strength Meter (SM) + Dual Stoch MI + CRS (NIFTY, 50)** scanner and trading terminal for **all NSE F&O derivative stocks (Spot & ATM Options)** and **NSE CM**.

## Indicators (Exact Pine Script Port)
1. **BB Momentum (BBM)**: `SMMA (RMA)` default (selectable `SMA`/`EMA`/`SMMA (RMA)`/`WMA`/`VWMA`), Outer `±2.5σ`, Inner `±0.7σ` (population `ddof=0`), `Up Momentum` / `No Momentum` / `Down Momentum`, Z-Score, and BB Width percentile squeeze detector.
2. **Strength Meter (SM) & RSI(21)**: `SM = RSI(EMA(Close, 14), 14)` vs `EMA(SM, 21)`, plus `RSI(21)` sweet-spot (`55–65` bull / `35–45` bear).
3. **MSH / MSL Market Structure**: Strict `(2,2)` & relaxed `(1,1)` pivots with break confirmation, live negation (**BOS ▲/▼**), **Coil Box Tightness %**, and exact **Trigger / Basis Stop / Outer-BB Target / R:R** blueprint.
4. **Editable Dual Stoch MI**:
   - **Fast** (default `21, 3, 3`) — intraday entry timing
   - **Smooth** (default `55, 21, 21`) — swing wave & regime filter
   - Switch between **Fast**, **Smooth**, or **Dual (Both)** and edit `(K, D, EMA)` live in **BBM & Engine Tuning**.
5. **CRS `(NIFTY, 50)`**: `Close / NIFTY` vs `SMA(50)` with spread fill and rising/falling slope.
6. **Previous Levels (`PD`/`PW`/`PM`)**: `PH` / `PL` / `P50` / `PO` / `PC` + body-filtered `BO` breakouts.

## Scoring (0–100)
- **BB Momentum (BBM)** `30` + **Strength Meter** `17` + **Dual Stoch MI** `23` + **RSI(21)** `8` + **CRS(50)** `12` + **MSH/MSL BOS or BO** `+10` (Outer-BB `|Z| > 2.5σ` exhaustion guard `−12`)

## Views & Interactions
- **🧭 Signal Desk**: BB Momentum Regime Funnel bar + 4-Lane Kanban Board (`Ignition`, `Active Momentum`, `Inside-BB Coil`, `Outer-BB Extreme`) with high-contrast 3-zone BB tracks and instant **4-pane hover charts**.
- **⚡ Dual-Band Matrix**: Full-universe spatial track mapping live LTP, `MSL` floor, and `MSH` ceiling inside `[-2.5σ .. +2.5σ]`, dual Stoch MI columns, filter pills, CSV export, and **4-pane hover charts**.
- **🎯 Coil & Structure Lab**: Quadrant scatter map (`% Position in [MSL..MSH]` vs `BB Width %ile`) + hoverable Trigger Watchlist.
- **🔬 Chart Workbench**: Full-width Light 4-pane SVG chart (unified live Price Line + pill, toggleable `MSH`/`MSL` pivot badges & optional 3-zone BB cloud fill) alongside the **Trade Blueprint** and **Indicator Stack**.
- **📊 Options Deck**: On-demand Spot-to-Option conviction matrix pairing F&O underlyings with Near/Next month ATM `CE` & `PE` contracts (`DOUBLE CONFIRMED` filter) and hover charts.
- **📘 Guide**: 13-section illustrated visual manual with searchable A–Z glossary and navigation toolbar.
- **Click & Touch Workflow**: **Double-click** (or double-tap) any card on **Signal Desk**, any **Symbol** cell on the table tabs, or any scatter dot in **Coil & Structure Lab** to open it inside **Chart Workbench**. Inside **Chart Workbench**, **double-click** (or double-tap) the scrip name or chart to open it in **TradingView**. **Hover** (desktop) or **single-tap** (mobile/tablet) opens a responsive 4-pane preview chart with **Workbench**, **TradingView**, and **Copy** actions. **Right-click** (or long-press) opens the context menu (**Open in Chart Workbench**, **Open in TradingView**, **Copy `NSE:SYMBOL`**). All other table columns remain natively selectable.

## Run Locally
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Notes
- Reuses `broker_api.py` (Upstox, Definedge 2-step OTP + WS LTP, AliceBlue OAuth) and `nse_data.py` (`NSE.json` auto-updater + CM/F&O UDiFF Bhavcopy fetcher/uploader with automatic `FO`/`CM` detection).
- `data/` (tokens, Bhavcopies, candle cache) and `NSE.json` are excluded via `.gitignore`.
