# ⚡ Green Hydrogen Techno-Economic Model

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)

**Techno-economic comparison of green hydrogen production costs between Saudi Arabia and the United States, featuring Monte Carlo uncertainty analysis and an interactive Streamlit dashboard.**

This model calculates the **Levelized Cost of Hydrogen (LCOH)** for electrolytic green hydrogen production in both countries, incorporating the US Inflation Reduction Act (IRA) Section 45V production tax credits. It determines whether US subsidies can close the natural cost advantage Saudi Arabia holds through cheaper solar energy and lower capital costs.

---

## 📊 Key Findings

| Metric | Saudi Arabia | United States | US (with IRA 45V) |
|--------|-------------|---------------|-------------------|
| **LCOH ($/kg)** | ~$3.20 | ~$5.80 | ~$2.80 |
| **Solar LCOE ($/kWh)** | $0.0104 | $0.0310 | $0.0310 |
| **Electrolyzer CAPEX ($/kW)** | $800 | $1,200 | $1,200 |
| **IRA 45V Credit** | — | — | $3.00/kg |

> The IRA's $3.00/kg production tax credit makes US green hydrogen **cost-competitive** with Saudi Arabia's unsubsidized production.

## ✨ Key Features

- **Modular LCOH Engine** — Clean, dataclass-driven architecture for transparent economic modeling
- **Monte Carlo Simulation** — Vectorized uncertainty analysis with 10,000+ iterations to quantify parameter sensitivity
- **Interactive Dashboard** — Streamlit app for real-time parameter adjustment and scenario exploration
- **Multi-Scenario Analysis** — Compares baseline, optimistic, and pessimistic scenarios across both countries
- **Publication-Ready Plots** — Automated generation of journal-quality visualizations with Matplotlib

## 🔬 Methodology

### LCOH Calculation

The Levelized Cost of Hydrogen is computed as:

```
LCOH = (Annualized CAPEX + Annual OPEX + Annual Electricity Cost) / Annual H₂ Production

Where:
  Annualized CAPEX = Total CAPEX × CRF(WACC, lifetime)
  CRF = WACC × (1+WACC)^n / [(1+WACC)^n - 1]
  Annual H₂ Production = Electrolyzer Capacity × Capacity Factor × Efficiency × 8,760 hrs
```

### Monte Carlo Analysis

Parameter uncertainty is modeled using triangular distributions for:
- Solar LCOE
- Electrolyzer CAPEX
- Capacity factor
- Conversion efficiency
- WACC / discount rate

10,000 samples are generated using vectorized NumPy operations, producing probability distributions for LCOH in each scenario.

## 📁 Project Structure

```
green-hydrogen-techno-economic-model/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── assumptions.py        # Dataclass-based model parameters
│   ├── economics.py          # LCOH calculation engine
│   ├── monte_carlo.py        # Vectorized Monte Carlo simulation
│   └── plotting.py           # Publication-quality visualization
├── hydrogen_model.py         # Main analysis script (batch execution)
├── dashboard.py              # Streamlit interactive dashboard
├── validate_baseline.py      # Model validation & sanity checks
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## 🛠️ Technologies

- **Python 3.10+** — Core language
- **Streamlit** — Interactive web dashboard
- **NumPy** — Vectorized Monte Carlo simulation
- **Pandas** — Data structuring and scenario comparison
- **Matplotlib / Seaborn** — Publication-quality visualizations
- **Dataclasses** — Clean, type-safe parameter management

## 🚀 Getting Started

### Prerequisites

- Python ≥ 3.10

### Installation

```bash
pip install -r requirements.txt
```

### Running the Analysis

**Batch mode** — Generate all plots and results:

```bash
python hydrogen_model.py
```

**Interactive dashboard** — Explore scenarios in the browser:

```bash
streamlit run dashboard.py
```

### Validating the Model

```bash
python validate_baseline.py
```

This script runs sanity checks on baseline assumptions and compares outputs against published LCOH benchmarks.

## 🏗️ Architecture

### Module Responsibilities

| Module | Purpose |
|--------|---------|
| `assumptions.py` | Defines `SharedAssumptions`, `SaudiAssumptions`, `USAssumptions` dataclasses with all economic parameters |
| `economics.py` | Core LCOH calculation: `run_case()` computes full project economics including CAPEX, OPEX, and revenue streams |
| `monte_carlo.py` | `run_monte_carlo()` performs vectorized sampling across parameter distributions |
| `plotting.py` | Generates waterfall charts, tornado diagrams, probability distributions, and comparison plots |
| `hydrogen_model.py` | Orchestrates the full analysis pipeline: baseline → scenarios → Monte Carlo → export |
| `dashboard.py` | Streamlit app with sliders for real-time parameter exploration |

## 📥 Data Sources

| Parameter | Source |
|-----------|--------|
| Solar LCOE (Saudi) | ACWA Power, IRENA Renewable Power Generation Costs |
| Solar LCOE (US) | EIA, Lazard LCOE Analysis |
| Electrolyzer CAPEX | IRENA Green Hydrogen Cost Reduction (2020) |
| IRA Section 45V | US Internal Revenue Code §45V |
| Water costs | Regional utility data |
| WACC assumptions | IEA World Energy Investment |

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Abdullah Alghamdi** — [@aalgha7](https://github.com/aalgha7)
