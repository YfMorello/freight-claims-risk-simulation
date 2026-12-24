from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

CORRIDORS = [
    "DK-DE-Rhein",
    "SE-DK-Oresund",
    "NO-DK-Jutland",
    "DE-NL-Benelux",
]

CARGO_CONFIG = {
    "general": {
        "lambda_normal": 0.04,
        "gamma_shape": 1.8,
        "gamma_scale": 2200.0,
        "rev_range": (900.0, 2600.0),
        "val_mult_range": (12.0, 28.0),
    },
    "fragile": {
        "lambda_normal": 0.07,
        "gamma_shape": 2.1,
        "gamma_scale": 3400.0,
        "rev_range": (1400.0, 3800.0),
        "val_mult_range": (18.0, 40.0),
    },
    "temperature_controlled": {
        "lambda_normal": 0.055,
        "gamma_shape": 2.4,
        "gamma_scale": 4600.0,
        "rev_range": (1800.0, 4800.0),
        "val_mult_range": (20.0, 45.0),
    },
}


def simulate_claims(
    n_shipments: int = 2000,
    seed: int = 42,
    freq_stress_mult: float = 1.45,
    sev_stress_mult: float = 1.35,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows: list[pd.DataFrame] = []

    base_corridors = rng.choice(CORRIDORS, size=n_shipments, p=[0.35, 0.25, 0.20, 0.20])
    cargo_types = list(CARGO_CONFIG.keys())
    base_cargo = rng.choice(cargo_types, size=n_shipments, p=[0.50, 0.25, 0.25])

    base_revenue = np.empty(n_shipments, dtype=float)
    base_declared_value = np.empty(n_shipments, dtype=float)

    for cargo, cfg in CARGO_CONFIG.items():
        mask = base_cargo == cargo
        count = int(mask.sum())
        if count == 0:
            continue
        rev = rng.uniform(cfg["rev_range"][0], cfg["rev_range"][1], size=count)
        mult = rng.uniform(cfg["val_mult_range"][0], cfg["val_mult_range"][1], size=count)
        base_revenue[mask] = np.round(rev, 2)
        base_declared_value[mask] = np.round(rev * mult, 2)

    for scenario, f_mult, s_mult in [
        ("normal", 1.0, 1.0),
        ("stressed", freq_stress_mult, sev_stress_mult),
    ]:
        claim_counts = np.zeros(n_shipments, dtype=int)
        claim_amounts = np.zeros(n_shipments, dtype=float)

        for cargo, cfg in CARGO_CONFIG.items():
            mask = base_cargo == cargo
            idx = np.flatnonzero(mask)
            if idx.size == 0:
                continue

            lam = cfg["lambda_normal"] * f_mult
            counts = rng.poisson(lam=lam, size=idx.size)
            claim_counts[idx] = counts

            has_claim = counts > 0
            if np.any(has_claim):
                active_idx = idx[has_claim]
                active_counts = counts[has_claim]
                raw_loss = rng.gamma(
                    shape=cfg["gamma_shape"],
                    scale=cfg["gamma_scale"] * s_mult,
                    size=active_idx.size,
                ) * np.sqrt(active_counts)
                capped_loss = np.minimum(raw_loss, base_declared_value[active_idx])
                claim_amounts[active_idx] = np.round(capped_loss, 2)

        df = pd.DataFrame(
            {
                "shipment_id": [f"SHP-{i + 1:06d}" for i in range(n_shipments)],
                "corridor": base_corridors,
                "cargo_type": base_cargo,
                "revenue_eur": base_revenue,
                "declared_value_eur": base_declared_value,
                "claim_count": claim_counts,
                "claim_amount": claim_amounts,
                "stress_scenario": scenario,
            }
        )
        rows.append(df)

    return pd.concat(rows, ignore_index=True)


def main() -> None:
    out_path = Path("data/sample/claims_simulation.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = simulate_claims(n_shipments=2000, seed=42)
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")


if __name__ == "__main__":
    main()
