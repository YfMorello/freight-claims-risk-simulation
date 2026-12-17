# freight-claims-risk-simulation
# Freight Claims & Portfolio Risk Simulation

A lightweight, reproducible stochastic simulation project modeling European road freight claims (frequency × severity) and portfolio profitability under normal and stressed scenarios.

## Business Context

In freight forwarding and cargo insurance, portfolio profitability is sensitive to both **how often claims happen** (frequency) and **how large each claim is** (severity). This project simulates a synthetic shipment and claims dataset to answer practical questions such as:
- Which corridors and cargo types drive the highest claim-to-revenue ratio?
- How does total claim cost shift if claim frequency or average severity rises unexpectedly?

## Methodology

- **Synthetic Data Generation (`src/simulate_claims.py`)**
  - Fixed random seed (`seed=42`) for full reproducibility.
  - **Claim Frequency:** Modeled with a **Poisson distribution**, varied by cargo type (`general`, `fragile`, `temperature_controlled`).
  - **Claim Severity:** Modeled with a right-skewed **Gamma distribution**, capped at each shipment's `declared_value_eur`.
- **Reproducible Sample Data:** Generated sample CSVs are stored in `data/sample/` so the analysis can be inspected and run without external databases.

## Project Structure

```text
freight-claims-risk-simulation/
├── data/
│   ├── raw/                  # Local generated files (ignored by Git)
│   └── sample/               # Fixed-seed reproducible sample CSVs
├── sql/                      # SQL cleaning and KPI aggregation queries
├── src/
│   └── simulate_claims.py    # Baseline stochastic simulation script
├── tests/                    # Data validation and unit tests
├── outputs/
│   └── figures/              # Saved charts and scenario comparisons
├── requirements.txt
└── README.md
