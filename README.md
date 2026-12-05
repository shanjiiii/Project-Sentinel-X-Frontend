# Project Sentinel X Frontend

**Tagline:** *Intelligent Infrastructure. Autonomous Resilience.*  
**Edition:** TRIVORA 2026 Hackathon — Cyberpunk Enterprise Operations UI

## Project Overview

**Project Sentinel X Frontend** is an enterprise-grade, cyberpunk-themed Autonomous Operations command-center interface built with **Streamlit**, **Plotly**, **Pandas**, and **NumPy**. Designed to connect seamlessly to a FastAPI + WebSocket backend while providing a transparent, clearly labelled mock-data fallback when offline, it delivers real-time infrastructure monitoring, AI incident correlation, risk-scored autonomous recovery workflows, isolated chaos simulations, statistical failure forecasting, and automated post-incident reporting.

---

## Features

1. **NEXUS Cyberpunk Command Center (`pages/command_center.py`)**
   - Live Auto-Stream (`@st.fragment(run_every=5)`) mode, real local host hardware strip (`psutil` when backend is live), executive KPI grids, compute/latency/throughput Plotly charts, interactive service topology, live incident injection, and AI operational insights.
2. **Infrastructure Monitor (`pages/infrastructure.py`)**
   - Multi-tier service fleet explorer, per-service historical telemetry drilldown, and read-only local host hardware/process monitoring.
3. **Signature Feature 01 — AI Incident Correlation (`pages/incident_correlation.py`)**
   - Collapses simultaneous alerts into unified parent incidents with an interactive blast-radius dependency graph, 4-factor correlation radar chart, ranked root-cause probabilities, supporting evidence, and explicit non-causation epistemic guardrails.
4. **Signature Feature 02 — Autonomous Recovery (`pages/autonomous_recovery.py`)**
   - Risk-scored remediation (`0–100`) with a 5-factor risk breakdown chart, mandatory human confirmation modal before execution, **Approve and Execute**, **Reject**, **Preview Rollback**, 6-stage pipeline timeline, and a persistent governance audit ledger.
5. **Signature Feature 03 — What-If Failure Simulator (`pages/simulator.py`)**
   - Isolated resilience sandbox supporting `CPU Overload`, `Memory Exhaustion`, `Database Unavailable`, and `API Latency Spike` with 8-stage walkthroughs and before/during/after comparisons.
6. **Signature Feature 04 — Automated Post-Incident Reports (`pages/reports.py`)**
   - Searchable, filterable 10-section enterprise PIR viewer with one-click **PDF** and **CSV** exports.
7. **Signature Feature 05 — Predictive Failure Radar (`pages/predictive_radar.py`)**
   - Separates measured historical telemetry from statistical trend forecasts and 95% confidence bands across CPU, Memory, Disk, and API Latency.
8. **Incident Intelligence (`pages/incident_intelligence.py`) & System Configuration (`pages/settings.py`)**
   - Alert noise reduction analytics, MTTR trends, FastAPI/WebSocket URL configuration, live health probe, and mock-fallback controls.

---

## Technology Stack

- **Language:** Python 3.11+
- **Frontend Framework:** Streamlit (`>=1.50.0`)
- **Visualizations:** Plotly (`>=5.22.0`)
- **Data Processing:** Pandas (`>=2.2.0`), NumPy (`>=1.26.0`)
- **API & Streaming:** Requests (`>=2.32.0`), `websocket-client` (`>=1.8.0`)
- **PDF Export:** `fpdf2` (`>=2.7.9`) with pure-Python PDF 1.4 fallback
- **Styling:** Custom Cyberpunk Enterprise Neon CSS (`assets/styles.css` & `.streamlit/config.toml`)

---

## Installation Instructions

### Windows PowerShell
```powershell
git clone https://github.com/shanjiiii/Project-Sentinel-X-Frontend.git
cd Project-Sentinel-X-Frontend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux
```bash
git clone https://github.com/shanjiiii/Project-Sentinel-X-Frontend.git
cd Project-Sentinel-X-Frontend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## How to Run Locally

```powershell
streamlit run app.py
```

Open **http://localhost:8501** in your browser.  
If your FastAPI backend is running at `http://127.0.0.1:8000`, SENTINEL X connects automatically (`LIVE FASTAPI TELEMETRY`); otherwise it runs seamlessly in clearly labelled `SIMULATED / MOCK TELEMETRY` mode.

---

## Project Structure

```text
sentinel-x/
├── .streamlit/
│   └── config.toml                 # Dark cyberpunk Streamlit theme & proxy settings
├── .gitignore                      # Excludes venv, caches, secrets, DBs, binaries
├── app.py                          # Main Streamlit entrypoint & 9-page router
├── config.py                       # App config, risk tiers & FastAPI endpoint map
├── requirements.txt                # Frontend Python dependencies
├── README.md                       # Project documentation
├── assets/
│   └── styles.css                  # Cyberpunk Enterprise Neon CSS system
├── components/
│   ├── __init__.py
│   ├── charts.py                   # Plotly dark telemetry, radar, gauge & forecast charts
│   ├── header.py                   # Persistent top status & notification bar
│   ├── incident_timeline.py        # Correlated alert timeline & 6-stage recovery stepper
│   ├── metric_cards.py             # Responsive auto-fit KPI grids & banners
│   ├── service_graph.py            # Interactive blast-radius dependency graph
│   └── sidebar.py                  # Branded navigation & backend status indicator
├── pages/
│   ├── __init__.py
│   ├── autonomous_recovery.py      # Signature Feature 02
│   ├── command_center.py           # Main NEXUS dashboard
│   ├── incident_correlation.py     # Signature Feature 01
│   ├── incident_intelligence.py    # Alert consolidation & MTTR analytics
│   ├── infrastructure.py           # Service inventory & host telemetry
│   ├── predictive_radar.py         # Signature Feature 05
│   ├── reports.py                  # Signature Feature 04 (PDF/CSV export)
│   ├── settings.py                 # Backend URL, timeout & safety config
│   └── simulator.py                # Signature Feature 03
└── services/
    ├── __init__.py
    ├── api_client.py               # FastAPI HTTP + WebSocket client with fallback
    ├── formatting.py               # Badges, safe HTML & PDF/CSV export helpers
    ├── mock_data.py                # Offline fallback telemetry datasets
    └── simulation_engine.py        # Client-side fallback failure simulator
```
