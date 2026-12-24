from __future__ import annotations

from dataclasses import dataclass
import math
import pandas as pd


@dataclass(frozen=True)
class ContractConfig:
    high_value_threshold_eur: float = 10_000.0
    complex_incidents: tuple[str, ...] = ("temp_excursion", "disputed_liability")


def validate_ledger_contracts(df: pd.DataFrame, tol: float = 1e-6) -> None:
    """Enforce ledger invariants and raise ValueError on violations."""
    required = {
        "has_claim",
        "claimed_amount_eur",
        "estimated_payout_eur",
        "subrogation_recovery_eur",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required ledger columns: {sorted(missing)}")

    monetary_cols = [
        "claimed_amount_eur",
        "estimated_payout_eur",
        "subrogation_recovery_eur",
    ]
    for col in monetary_cols:
        series = df[col]
        if series.isna().any() or not series.map(lambda v: math.isfinite(float(v))).all():
            raise ValueError(f"Non-finite or null values found in {col}")
        if (series < -tol).any():
            raise ValueError(f"Negative values found in {col}")

    # Subrogation cannot exceed estimated payout
    exceeds = df["subrogation_recovery_eur"] > df["estimated_payout_eur"] + tol
    if exceeds.any():
        bad_idx = df.index[exceeds].tolist()[:5]
        raise ValueError(
            f"subrogation_recovery_eur exceeds estimated_payout_eur at rows {bad_idx}"
        )

    # Zero-claim invariant
    no_claim = ~df["has_claim"].astype(bool)
    zero_violation = no_claim & (
        (df["claimed_amount_eur"].abs() > tol)
        | (df["estimated_payout_eur"].abs() > tol)
    )
    if zero_violation.any():
        bad_idx = df.index[zero_violation].tolist()[:5]
        raise ValueError(f"Non-zero claim/payout when has_claim is False at rows {bad_idx}")


def assert_no_future_leakage(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    time_col: str = "claim_month",
) -> None:
    """Ensure strictly chronological train/validation split without overlap."""
    if train_df.empty or val_df.empty:
        raise ValueError("Train and validation splits must both be non-empty")
    max_train = train_df[time_col].max()
    min_val = val_df[time_col].min()
    if not (max_train < min_val):
        raise ValueError(
            f"Temporal leakage detected: max(train.{time_col})={max_train} >= min(val.{time_col})={min_val}"
        )


def guard_predictions_non_negative(preds: pd.Series | list[float], name: str = "prediction") -> list[float]:
    """Reject NaN/inf/negative forecasts so downstream queues never receive invalid volumes."""
    guarded: list[float] = []
    for raw in preds:
        val = float(raw)
        if not math.isfinite(val):
            raise ValueError(f"Non-finite {name} encountered: {raw}")
        if val < 0.0:
            raise ValueError(f"Negative {name} rejected: {val}")
        guarded.append(val)
    return guarded
