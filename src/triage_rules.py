from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

from src.contracts import ContractConfig, validate_ledger_contracts


def apply_triage_rules(
    df: pd.DataFrame,
    config: ContractConfig | None = None,
) -> pd.DataFrame:
    """Validate ledger contracts first, then assign deterministic human-review routing."""
    validate_ledger_contracts(df)

    cfg = config or ContractConfig()
    out = df.copy()

    required_flag_cols = [
        "docs_complete",
        "contract_compliant",
        "deck_carriage_approved",
        "declaration_matched",
        "incident_type",
    ]
    missing = [col for col in required_flag_cols if col not in out.columns]
    if missing:
        raise ValueError(f"Missing required triage columns: {sorted(missing)}")

    reason_lists: list[list[str]] = []
    for row in out.itertuples(index=False):
        reasons: list[str] = []

        if not bool(row.docs_complete):
            reasons.append("MISSING_DOCS")
        if not bool(row.contract_compliant):
            reasons.append("CONTRACT_NON_COMPLIANT")
        if not bool(row.deck_carriage_approved):
            reasons.append("DECK_CARRIAGE_UNAPPROVED")
        if not bool(row.declaration_matched):
            reasons.append("DECLARATION_MISMATCH")
        if float(row.claimed_amount_eur) >= cfg.high_value_threshold_eur:
            reasons.append("HIGH_VALUE_CLAIM")
        if str(row.incident_type) in cfg.complex_incidents:
            reasons.append("COMPLEX_INCIDENT_TYPE")

        reason_lists.append(reasons)

    out["triage_reasons"] = reason_lists
    out["triage_reasons_str"] = [";".join(r) if r else "AUTO_CLEAR" for r in reason_lists]
    out["route_to_human"] = [len(r) > 0 for r in reason_lists]
    return out


def summarize_triage(triaged_df: pd.DataFrame) -> dict[str, object]:
    """Build a compact JSON-serializable summary for queue and guardrail monitoring."""
    total_rows = int(len(triaged_df))
    human_rows = int(triaged_df["route_to_human"].sum()) if total_rows else 0

    reason_counts: dict[str, int] = {}
    for reasons in triaged_df["triage_reasons"]:
        for code in reasons:
            reason_counts[code] = reason_counts.get(code, 0) + 1

    return {
        "total_claims": total_rows,
        "human_review_count": human_rows,
        "auto_cleared_count": total_rows - human_rows,
        "human_review_rate": round(human_rows / total_rows, 4) if total_rows else 0.0,
        "reason_counts": dict(sorted(reason_counts.items())),
    }


def main() -> None:
    sample_path = Path("data/sample/claims_simulation.csv")
    if not sample_path.exists():
        raise FileNotFoundError(f"Sample dataset not found: {sample_path}")

    df = pd.read_csv(sample_path)
    triaged = apply_triage_rules(df)
    summary = summarize_triage(triaged)

    output_path = Path("outputs/triage_summary.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
