from __future__ import annotations

import pandas as pd
import pytest

from src.contracts import (
    ContractConfig,
    assert_no_future_leakage,
    guard_predictions_non_negative,
    validate_ledger_contracts,
)
from src.simulate_claims import simulate_claims
from src.triage_rules import apply_triage_rules


def test_simulation_reproducibility_seed_42() -> None:
    df_a = simulate_claims(n_rows=200, seed=42)
    df_b = simulate_claims(n_rows=200, seed=42)
    pd.testing.assert_frame_equal(df_a, df_b)


def test_ledger_contracts_and_liability_caps() -> None:
    df = simulate_claims(n_rows=500, seed=42)
    validate_ledger_contracts(df)

    if "liability_cap_eur" in df.columns:
        assert (df["estimated_payout_eur"] <= df["liability_cap_eur"] + 1e-6).all()


def test_mandatory_human_routing_invariants() -> None:
    cfg = ContractConfig()
    df = simulate_claims(n_rows=500, seed=42)
    triaged = apply_triage_rules(df)

    must_route = (
        ~triaged["docs_complete"].astype(bool)
        | ~triaged["contract_compliant"].astype(bool)
        | ~triaged["deck_carriage_approved"].astype(bool)
        | ~triaged["declaration_matched"].astype(bool)
        | (triaged["claimed_amount_eur"] >= cfg.high_value_threshold_eur)
        | triaged["incident_type"].isin(cfg.complex_incidents)
    )
    assert triaged.loc[must_route, "route_to_human"].all()


def test_reject_subrogation_exceeding_estimated_payout() -> None:
    bad_df = pd.DataFrame(
        {
            "has_claim": [True],
            "claimed_amount_eur": [5000.0],
            "estimated_payout_eur": [4000.0],
            "subrogation_recovery_eur": [4500.0],
        }
    )
    with pytest.raises(ValueError, match="subrogation_recovery_eur exceeds estimated_payout_eur"):
        validate_ledger_contracts(bad_df)


def test_reject_zero_claim_with_nonzero_payout() -> None:
    bad_df = pd.DataFrame(
        {
            "has_claim": [False],
            "claimed_amount_eur": [1200.0],
            "estimated_payout_eur": [0.0],
            "subrogation_recovery_eur": [0.0],
        }
    )
    with pytest.raises(ValueError, match="has_claim is False"):
        validate_ledger_contracts(bad_df)


def test_forecast_leakage_and_non_negative_guard() -> None:
    train_df = pd.DataFrame({"claim_month": ["2026-01", "2026-02", "2026-03"]})
    val_df = pd.DataFrame({"claim_month": ["2026-04", "2026-05"]})
    assert_no_future_leakage(train_df, val_df)

    # Overlapping / out-of-order split must fail
    leaky_val = pd.DataFrame({"claim_month": ["2026-03", "2026-04"]})
    with pytest.raises(ValueError, match="Temporal leakage"):
        assert_no_future_leakage(train_df, leaky_val)

    # Negative forecast must be intercepted
    with pytest.raises(ValueError, match="Negative queue_forecast"):
        guard_predictions_non_negative([12.0, -0.5, 8.0], name="queue_forecast")

import inspect
from src.simulate_claims import simulate_claims


def _run_sim(n_rows: int = 200, seed: int = 42):
    sig = inspect.signature(simulate_claims)
    params = sig.parameters

    # 无参版本（直接读默认配置/写死 seed 的写法）
    if len(params) == 0:
        return simulate_claims()

    kwargs = {}
    for count_name in ("n_rows", "n_claims", "num_claims", "n", "rows"):
        if count_name in params:
            kwargs[count_name] = n_rows
            break

    for seed_name in ("seed", "random_seed", "rng_seed"):
        if seed_name in params:
            kwargs[seed_name] = seed
            break

    return simulate_claims(**kwargs)
