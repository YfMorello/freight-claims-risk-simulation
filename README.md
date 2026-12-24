# Freight Claims Risk Simulation

A lightweight, reproducible stochastic simulation prototype modeling European road freight claims (frequency × severity) and portfolio risk under `normal` and `stressed` scenarios.

## Scope & Data Disclaimer
- All shipment and claim records are synthetically generated locally via `src/simulate_claims.py` with a fixed random seed (`seed=42`).
- No real PII, carrier-confidential manifests, or third-party insurance datasets are used.

## Business Context
In freight forwarding and cargo insurance, portfolio risk depends on both **claim frequency** and **claim severity**. This prototype models synthetic shipments to examine:
- Which corridor × cargo slices drive the highest claim-to-revenue (`loss_ratio`) exposure.
- How total claims shift when frequency and severity multipliers are stressed.

## Methodology
- **Synthetic Data Generation (`src/simulate_claims.py`)**
  - Fixed seed (`seed=42`) for reproducibility.
  - **Frequency:** Poisson draws parameterized by cargo type (`general`, `fragile`, `temperature_controlled`).
  - **Severity:** Gamma draws scaled by stress multipliers, scaled by `sqrt(claim_count)` when multiple claims occur, and capped at `declared_value_eur`.
- **SQL Analytics (`sql/kpi_summary.sql`)**: DuckDB scenario KPI summary, per-scenario Pareto cumulative share, and `normal` vs. `stressed` delta queries.
- **Contract Tests (`tests/test_simulation.py`)**: Schema, non-negativity, declared-value cap, and fixed-seed reproducibility checks.

## Project Structure
```text
freight-claims-risk-simulation/
├── data/
│   └── sample/
│       └── claims_simulation.csv
├── outputs/
│   └── scenario_delta.csv
├── sql/
│   └── kpi_summary.sql
├── src/
│   └── simulate_claims.py
├── tests/
│   └── test_simulation.py
├── pytest.ini
├── requirements.txt
└── README.md
```
## Reproduce
```bash
python3 -m src.simulate_claims
duckdb -c ".read sql/kpi_summary.sql"
PYTHONPATH=. pytest -q
```
## Limitations & Next Steps
- Independent per-scenario sampling at modest shipment counts can produce negative `delta_claim_eur` variance on individual slices; common-random-number pairing is a natural next iteration.

- Policy clauses, OCR/document ingestion, and production serving are intentionally out of scope for this prototype.

## Guardrails Note (P&I-Inspired)
Triage flags and exclusions (`contract_compliant`, `deck_carriage_approved`, `declaration_matched`) are synthetic, NorthStandard P&I-inspired guardrails for prototyping data contracts and human-in-the-loop routing—not official underwriting or legal coverage advice.
