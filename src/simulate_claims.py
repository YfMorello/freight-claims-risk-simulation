from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

CORRIDORS = ["DK-SE", "DE-NL", "NO-DK"]
INCIDENT_TYPES = ["damage", "shortage", "temp_excursion", "delay", "disputed_liability"]
LIABILITY_CAPS = {
    "damage": 12000.0,
    "shortage": 8000.0,
    "temp_excursion": 15000.0,
    "delay": 4000.0,
    "disputed_liability": 15000.0,
}


def simulate_claims(n_rows: int = 240, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    corridors = rng.choice(CORRIDORS, size=n_rows)
    incident_types = rng.choice(INCIDENT_TYPES, size=n_rows, p=[0.30, 0.20, 0.18, 0.17, 0.15])
    has_claim = rng.random(n_rows) < 0.75
    docs_complete = rng.random(n_rows) < 0.70

    # NorthStandard P&I-inspired guardrail flags (synthetic simulation, not underwriting)
    contract_compliant = rng.random(n_rows) < 0.88
    deck_carriage_approved = rng.random(n_rows) < 0.90
    declaration_matched = rng.random(n_rows) < 0.85

    claimed_amount = np.zeros(n_rows, dtype=float)
    liability_cap = np.array([LIABILITY_CAPS[t] for t in incident_types], dtype=float)
    estimated_payout = np.zeros(n_rows, dtype=float)
    subrogation_recovery = np.zeros(n_rows, dtype=float)

    claim_idx = np.where(has_claim)[0]
    if len(claim_idx) > 0:
        raw_claims = rng.lognormal(mean=8.2, sigma=0.95, size=len(claim_idx))
        claimed_amount[claim_idx] = np.round(np.clip(raw_claims, 250.0, 45000.0), 2)

        payout_factor = rng.uniform(0.35, 0.95, size=len(claim_idx))
        capped_base = np.minimum(claimed_amount[claim_idx], liability_cap[claim_idx])
        estimated_payout[claim_idx] = np.round(capped_base * payout_factor, 2)

        recovery_factor = rng.uniform(0.0, 0.60, size=len(claim_idx))
        subrogation_recovery[claim_idx] = np.round(
            estimated_payout[claim_idx] * recovery_factor, 2
        )

    return pd.DataFrame(
        {
            "claim_id": [f"CLM-{i+1:04d}" for i in range(n_rows)],
            "corridor": corridors,
            "incident_type": incident_types,
            "has_claim": has_claim,
            "docs_complete": docs_complete,
            "contract_compliant": contract_compliant,
            "deck_carriage_approved": deck_carriage_approved,
            "declaration_matched": declaration_matched,
            "claimed_amount_eur": claimed_amount,
            "liability_cap_eur": liability_cap,
            "estimated_payout_eur": estimated_payout,
            "subrogation_recovery_eur": subrogation_recovery,
        }
    )


def main() -> None:
    out_path = Path("data/sample/claims_simulation.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = simulate_claims()
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")


if __name__ == "__main__":
    main()
