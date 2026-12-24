import pandas as pd
from src.simulate_claims import simulate_claims

EXPECTED_COLUMNS = [
    "shipment_id",
    "corridor",
    "cargo_type",
    "revenue_eur",
    "declared_value_eur",
    "claim_count",
    "claim_amount",
    "stress_scenario",
]


def test_schema_and_non_negative():
    df = simulate_claims(n_shipments=500, seed=42)
    assert list(df.columns) == EXPECTED_COLUMNS
    assert not df[EXPECTED_COLUMNS].isna().any().any()
    assert (df["revenue_eur"] > 0).all()
    assert (df["declared_value_eur"] >= df["revenue_eur"]).all()
    assert (df["claim_count"] >= 0).all()
    assert (df["claim_amount"] >= 0).all()


def test_claim_amount_capped_at_declared_value():
    df = simulate_claims(n_shipments=1000, seed=42, freq_stress_mult=5.0, sev_stress_mult=10.0)
    assert (df["claim_amount"] <= df["declared_value_eur"] + 1e-6).all()
    assert (df.loc[df["claim_count"] == 0, "claim_amount"] == 0).all()


def test_fixed_seed_reproducibility():
    df_a = simulate_claims(n_shipments=500, seed=42)
    df_b = simulate_claims(n_shipments=500, seed=42)
    pd.testing.assert_frame_equal(df_a, df_b)
