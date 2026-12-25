# 🏭 Combined Cycle & CHP Exergy + Financial Auditor

A First- and Second-Law (Exergy) thermodynamic modeling tool and B2B financial evaluator for **Industrial Combined Heat and Power (CHP) / Combined Cycle** plants (**Gas Turbine + HRSG + Extraction Steam Turbine**).

## 🎯 Engineering Problem & Value Proposition
Traditional energy audits rely solely on **First-Law thermal efficiency**, which treats heat and work as equal and hides where real thermodynamic potential is lost. For heavy industry, agro-industry (sugar mills, food processing, pulp & paper), and distributed generation projects, coupling a **Second-Law Exergy Balance** directly with **OPEX/CAPEX financial modeling** pinpoints exact equipment irreversibilities and translates thermodynamic optimization into bottom-line fuel savings.

---

## ⚙️ Modeling Methodology

* **Gas Turbine Topping Cycle (`src/brayton.py`):**
  * Models an open Brayton cycle using `CoolProp` (`PropsSI`), evaluating compressor pressure ratio, turbine inlet temperature (TIT), component isentropic efficiencies, and combustor pressure drop.
  * Computes physical flow exergy (ex = (h - h₀) - T₀(s - s₀)), fuel chemical exergy, and component-level exergy destruction (\(\dot{E}_D\)).
* **HRSG & Extraction Steam Bottoming Cycle (`src/rankine.py`):**
  * Recovers gas turbine exhaust heat down to a 130 °C stack limit to generate superheated steam.
  * Models a condensing-extraction steam turbine supplying both net shaft power and industrial process steam at configurable extraction pressures and mass fractions.
* **B2B Financial & Carbon Evaluator (`src/finance.py`):**
  * Benchmarks the CHP plant against a conventional baseline (purchasing grid electricity + firing natural gas in standalone 85%-efficient boilers).
  * Calculates annual OPEX savings, installed CAPEX, Simple Payback, and Scope 1/2 CO₂ reductions.
* **Interactive Executive Dashboard (`app.py`):** Built with Streamlit and Plotly featuring a live **Plant Exergy Flow Sankey Diagram** and component irreversibility breakdown.

---

## 📁 Project Structure

```text
chp-exergy-optimizer/
├── src/
│   ├── brayton.py       # Gas turbine First & Second Law thermodynamic model
│   ├── rankine.py       # HRSG & extraction steam turbine model
│   └── finance.py       # B2B OPEX savings, CAPEX payback & GHG calculations
├── app.py               # Interactive Streamlit & Plotly Sankey dashboard
├── requirements.txt
└── README.md
```

---

## 🚀 Quickstart

1. **Clone the repository & install dependencies:**
   ```bash
   git clone https://github.com
   cd chp-exergy-optimizer
   pip install -r requirements.txt
   ```

2. **Launch the interactive dashboard:**
   ```bash
   streamlit run app.py
   ```
