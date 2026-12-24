-- 1. Scenario-level loss ratio overview
CREATE OR REPLACE TEMP TABLE scenario_kpi AS
SELECT
    stress_scenario,
    COUNT(*) AS shipments,
    SUM(claim_count) AS total_claims,
    ROUND(SUM(revenue_eur), 2) AS total_revenue_eur,
    ROUND(SUM(claim_amount), 2) AS total_claim_eur,
    ROUND(SUM(claim_amount) / NULLIF(SUM(revenue_eur), 0), 4) AS loss_ratio
FROM read_csv_auto('data/sample/claims_simulation.csv', header = true)
GROUP BY stress_scenario;

SELECT * FROM scenario_kpi ORDER BY stress_scenario;

-- 2. Corridor x cargo claim amounts and Pareto cumulative share (per scenario)
WITH slice_loss AS (
    SELECT
        stress_scenario,
        corridor,
        cargo_type,
        SUM(revenue_eur) AS revenue_eur,
        SUM(claim_amount) AS claim_eur,
        SUM(claim_amount) / NULLIF(SUM(revenue_eur), 0) AS loss_ratio
    FROM read_csv_auto('data/sample/claims_simulation.csv', header = true)
    GROUP BY stress_scenario, corridor, cargo_type
),
ranked AS (
    SELECT
        *,
        SUM(claim_eur) OVER (PARTITION BY stress_scenario) AS scenario_total_claim,
        SUM(claim_eur) OVER (
            PARTITION BY stress_scenario
            ORDER BY claim_eur DESC, corridor, cargo_type
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cum_claim_eur
    FROM slice_loss
)
SELECT
    stress_scenario,
    corridor,
    cargo_type,
    ROUND(revenue_eur, 2) AS revenue_eur,
    ROUND(claim_eur, 2) AS claim_eur,
    ROUND(loss_ratio, 4) AS loss_ratio,
    ROUND(claim_eur / NULLIF(scenario_total_claim, 0), 4) AS claim_share,
    ROUND(cum_claim_eur / NULLIF(scenario_total_claim, 0), 4) AS pareto_cum_share
FROM ranked
ORDER BY stress_scenario, claim_eur DESC;

-- 3. Normal vs. stressed delta comparison
WITH piv AS (
    SELECT
        corridor,
        cargo_type,
        SUM(CASE WHEN stress_scenario = 'normal' THEN revenue_eur ELSE 0 END) AS rev_normal,
        SUM(CASE WHEN stress_scenario = 'normal' THEN claim_amount ELSE 0 END) AS claim_normal,
        SUM(CASE WHEN stress_scenario = 'stressed' THEN claim_amount ELSE 0 END) AS claim_stressed
    FROM read_csv_auto('data/sample/claims_simulation.csv', header = true)
    GROUP BY corridor, cargo_type
)
SELECT
    corridor,
    cargo_type,
    ROUND(claim_normal / NULLIF(rev_normal, 0), 4) AS loss_ratio_normal,
    ROUND(claim_stressed / NULLIF(rev_normal, 0), 4) AS loss_ratio_stressed,
    ROUND((claim_stressed - claim_normal) / NULLIF(rev_normal, 0), 4) AS delta_loss_ratio,
    ROUND(claim_stressed - claim_normal, 2) AS delta_claim_eur
FROM piv
ORDER BY delta_claim_eur DESC;
