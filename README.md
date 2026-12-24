# Freight Claims Risk Simulation

Synthetic freight-claims simulation, deterministic human-in-the-loop triage, contract testing, and baseline forecasting designed to prototype risk boundaries and claims-analytics decision support.

## Scope & Disclaimer
- Data is synthetically generated (`data/sample/claims_simulation.csv`); P&I-inspired flags (`contract_compliant`, `deck_carriage_approved`, `declaration_matched`) are conceptual guardrails, **not** official underwriting, legal coverage, or actuarial reserving advice.
- Built to mirror Claims Analytics Data Scientist concerns: data contracts, queue/drift visibility, interpretable baselines, and trade-offs between automation and manual review.

## Architecture
- `src/simulate_claims.py`: Generates deterministic claim records with corridor, incident type, liability caps, and guardrail flags.
- `src/triage_rules.py`: Routes records to human review with explicit reason codes and exports `outputs/triage_summary.json`.
- `src/forecast_claims.py`: Planned time-split baseline forecasting for payout intensity and human-review queue volume.
- `tests/test_contracts.py`: Schema, non-negativity, liability-cap, subrogation consistency, and reproducibility checks.

## Contract Constraints & Triage Invariants
Enforced in `tests/test_contracts.py` so CI fails on ledger or routing regressions rather than only happy-path outputs:
- **Subrogation bound**: `subrogation_recovery_eur <= estimated_payout_eur` (plus non-negativity across monetary fields).
- **Zero-claim invariant**: When `has_claim == False`, both `claimed_amount_eur` and `estimated_payout_eur` must equal `0`.
- **Mandatory human routing**: Missing supporting docs (`docs_complete == False`), non-compliant contracts or unapproved deck carriage (`contract_compliant == False` or `deck_carriage_approved == False`), declaration mismatches (`declaration_matched == False`), high-value claims (`claimed_amount_eur >= 10000`), and complex incident types (`temp_excursion`, `disputed_liability`) must route to human review.
- **Determinism**: Fixed `seed=42` reproduction checks to keep schema and guardrail behavior repeatable across runs.

## Baseline Forecasting Layer (Planned / Next Step)
Designed around three minimal Claims Analytics metrics aligned with time-ordered evaluation:
- **Targets & split**: Time-based split (e.g., first 70% of months for training, latest 30% for evaluation) forecasting payout intensity (`estimated_payout_eur` / `claimed_amount_eur`) and `route_to_human` queue volume.
- **Baselines & artifacts**: Compare simple baselines (mean, moving average, or linear/Ridge regression) and export `MAE`, `RMSE`, and per-`incident_type` error breakdowns to `outputs/forecast_metrics.json`.
- **Decision loop**: Compare forecast error and manual-review queue load before and after threshold tuning or documentation/declaration fixes.

## Quick Run
```bash
PYTHONPATH=. python3 -m src.simulate_claims
PYTHONPATH=. python3 -m src.triage_rules
PYTHONPATH=. pytest -q
```
