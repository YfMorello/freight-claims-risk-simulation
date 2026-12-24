from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = [
    "corridor",
    "cargo_type",
    "loss_ratio_normal",
    "loss_ratio_stressed",
    "delta_loss_ratio",
    "delta_claim_eur",
]


def run_triage(
    input_csv: Path = Path("outputs/scenario_delta.csv"),
    output_json: Path = Path("outputs/triage_summary.json"),
    delta_claim_threshold: float = 100_000.0,
    stressed_lr_threshold: float = 0.40,
) -> dict:
    df = pd.read_csv(input_csv)
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]

    records = []
    for idx, row in df.iterrows():
        missing_fields = list(missing_cols)
        for col in REQUIRED_COLUMNS:
            if col in df.columns and pd.isna(row[col]):
                missing_fields.append(col)

        reasons: list[str] = []
        if missing_fields:
            reasons.append("missing_fields")
        if not missing_fields:
            if float(row["delta_claim_eur"]) >= delta_claim_threshold:
                reasons.append("high_stress_delta_eur")
            if float(row["loss_ratio_stressed"]) >= stressed_lr_threshold:
                reasons.append("elevated_stressed_loss_ratio")
            if float(row["delta_claim_eur"]) < 0:
                reasons.append("negative_delta_sampling_variance_check")

        records.append(
            {
                "row_index": idx,
                "corridor": None if pd.isna(row.get("corridor")) else str(row["corridor"]),
                "cargo_type": None if pd.isna(row.get("cargo_type")) else str(row["cargo_type"]),
                "missing_fields": missing_fields,
                "route_to_human": bool(reasons),
                "reasons": reasons,
            }
        )

    summary = {
        "source_file": str(input_csv),
        "is_synthetic_prototype": True,
        "thresholds": {
            "delta_claim_threshold_eur": delta_claim_threshold,
            "stressed_lr_threshold": stressed_lr_threshold,
        },
        "total_slices": len(records),
        "routed_to_human": sum(1 for r in records if r["route_to_human"]),
        "records": records,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary

def should_route_to_human(row: dict) -> tuple[bool, str]:
    if not row["docs_complete"]:
        return True, "missing_supporting_docs"
    if row["claimed_amount_eur"] >= 10000:
        return True, "high_value_claim"
    if row["incident_type"] in {"temp_excursion", "disputed_liability"}:
        return True, "complex_incident_type"
    return False, "auto_eligible"


if __name__ == "__main__":
    result = run_triage()
    print(f"Routed {result['routed_to_human']}/{result['total_slices']} slices to human review.")
