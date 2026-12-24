# Freight Claims Risk Simulation

Synthetic freight-claims simulation, deterministic human-in-the-loop triage, contract testing, and baseline forecasting designed to prototype risk boundaries and claims-analytics decision support.

## Scope & Disclaimer
- Data is synthetically generated (`data/sample/claims_simulation.csv`); P&I-inspired flags (`contract_compliant`, `deck_carriage_approved`, `declaration_matched`) are conceptual guardrails, **not** official underwriting, legal coverage, or actuarial reserving advice.
- Built to mirror Claims Analytics Data Scientist concerns: data contracts, queue/drift visibility, interpretable baselines, and trade-offs between automation and manual review.

## Architecture
- `src/simulate_claims.py`: Generates deterministic claim records with corridor, incident type, liability caps, and guardrail flags.
- `src/triage_rules.py`: Routes records to human review with explicit reason codes and exports `outputs/triage_summary.json`.
- `src/forecast_claims.py`: *(Next step)* Time-split baseline forecasting for payout intensity and human-review queue volume.
- `tests/test_contracts.py`: Schema, non-negativity, liability-cap, subrogation consistency, and reproducibility checks.

## Quick Run
```bash
PYTHONPATH=. python3 -m src.simulate_claims
PYTHONPATH=. python3 -m src.triage_rules
PYTHONPATH=. pytest -q
