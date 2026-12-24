from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

COMPLEX_INCIDENTS = {"temp_excursion", "disputed_liability"}
HIGH_VALUE_THRESHOLD_EUR = 10000.0


def should_route_to_human(row: dict) -> tuple[bool, str]:
    if not bool(row.get("has_claim", True)):
        return False, "no_claim_event"
    if not bool(row.get("contract_compliant", True)) or not bool(
        row.get("deck_carriage_approved", True)
    ):
        return True, "coverage_exclusion_review"
    if not bool(row.get("docs_complete", False)):
        return True, "missing_supporting_docs"
    if not bool(row.get("declaration_matched", True)):
        return True, "declaration_mismatch"
    if float(row.get("claimed_amount_eur", 0.0)) >= HIGH_VALUE_THRESHOLD_EUR:
        return True, "high_value_claim"
    if str(row.get("incident_type", "")) in COMPLEX_INCIDENTS:
        return True, "complex_incident_type"
    return False, "auto_eligible"


def run_triage(input_csv: Path = Path("data/sample/claims_simulation.csv")) -> dict:
    df = pd.read_csv(input_csv)
    decisions = [should_route_to_human(rec) for rec in df.to_dict(orient="records")]
    df["route_to_human"] = [d[0] for d in decisions]
    df["triage_reason"] = [d[1] for d in decisions]

    summary = {
        "total_rows": int(len(df)),
        "claim_rows": int(df["has_claim"].sum()),
        "human_review_rows": int(df["route_to_human"].sum()),
        "auto_eligible_rows": int((~df["route_to_human"]).sum()),
        "reason_counts": df["triage_reason"].value_counts().to_dict(),
    }

    out_path = Path("outputs/triage_summary.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    summary = run_triage()
    print(
        f"Routed {summary['human_review_rows']}/{summary['total_rows']} rows to human review."
    )


if __name__ == "__main__":
    main()
