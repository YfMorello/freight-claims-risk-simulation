import pandas as pd
from src.simulate_claims import simulate_claims
from src.triage_rules import should_route_to_human

REQUIRED_COLUMNS = {
    "claim_id",
    "corridor",
    "incident_type",
    "has_claim",
    "docs_complete",
    "contract_compliant",
    "deck_carriage_approved",
    "declaration_matched",
    "claimed_amount_eur",
    "liability_cap_eur",
    "estimated_payout_eur",
    "subrogation_recovery_eur",
}


def test_schema_and_non_negative_contract():
    df = simulate_claims(n_rows=100, seed=42)
    assert REQUIRED_COLUMNS.issubset(df.columns)
    assert not df.isna().any().any()
    for col in [
        "claimed_amount_eur",
        "liability_cap_eur",
        "estimated_payout_eur",
        "subrogation_recovery_eur",
    ]:
        assert (df[col] >= 0).all()


def test_claim_bounds_and_pi_triage_routing():
    df = simulate_claims(n_rows=120, seed=42)

    no_claim = df[~df["has_claim"]]
    assert (no_claim["claimed_amount_eur"] == 0).all()
    assert (no_claim["estimated_payout_eur"] == 0).all()

    claims = df[df["has_claim"]]
    assert (claims["claimed_amount_eur"] > 0).all()
    assert (claims["estimated_payout_eur"] <= claims["claimed_amount_eur"] + 1e-6).all()
    assert (claims["estimated_payout_eur"] <= claims["liability_cap_eur"] + 1e-6).all()
    assert (claims["subrogation_recovery_eur"] <= claims["estimated_payout_eur"] + 1e-6).all()

    route, reason = should_route_to_human(
        {
            "has_claim": True,
            "contract_compliant": False,
            "deck_carriage_approved": True,
            "docs_complete": False,
            "declaration_matched": True,
            "claimed_amount_eur": 500.0,
            "incident_type": "delay",
        }
    )
    assert route is True
    assert reason == "coverage_exclusion_review"

    route, reason = should_route_to_human(
        {
            "has_claim": True,
            "contract_compliant": True,
            "deck_carriage_approved": True,
            "docs_complete": True,
            "declaration_matched": False,
            "claimed_amount_eur": 500.0,
            "incident_type": "damage",
        }
    )
    assert route is True
    assert reason == "declaration_mismatch"


def test_deterministic_reproducibility():
    df_a = simulate_claims(n_rows=80, seed=42)
    df_b = simulate_claims(n_rows=80, seed=42)
    pd.testing.assert_frame_equal(df_a, df_b)
