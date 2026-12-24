import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


def main() -> None:
    summary_path = Path("outputs/triage_summary.json")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    reasons = summary["reason_counts"]

    palette = {
        "no_claim_event": "#64748B",
        "auto_eligible": "#2F855A",
        "missing_supporting_docs": "#D97706",
        "coverage_exclusion_review": "#D97706",
        "complex_incident_type": "#D97706",
        "declaration_mismatch": "#B91C1C",
        "high_value_claim": "#B91C1C",
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=180, facecolor="#F8FAFC")
    fig.subplots_adjust(wspace=0.42, top=0.82, bottom=0.14, left=0.07, right=0.96)

    bars = ax1.bar(
        ["Human Review", "Auto-Eligible"],
        [summary["human_review_rows"], summary["auto_eligible_rows"]],
        color=["#C85A32", "#2B6CB0"],
        width=0.52,
        zorder=3,
    )
    ax1.set_facecolor("#FFFFFF")
    ax1.set_ylim(0, max(summary["human_review_rows"], summary["auto_eligible_rows"]) * 1.3)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.8, color="#E2E8F0", zorder=0)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.set_title("Queue Routing Split", loc="left", fontweight="bold")

    for bar in bars:
        h = bar.get_height()
        pct = h / summary["total_rows"] * 100
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 4, f"{int(h)}\n({pct:.1f}%)", ha="center", va="bottom", fontweight="bold")

    ordered = sorted(reasons.items(), key=lambda x: x[1])
    keys = [k for k, _ in ordered]
    vals = [v for _, v in ordered]
    colors = [palette.get(k, "#475569") for k in keys]

    ax2.set_facecolor("#FFFFFF")
    hbars = ax2.barh(keys, vals, color=colors, height=0.62, zorder=3)
    ax2.set_xlim(0, max(vals) * 1.22)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.8, color="#E2E8F0", zorder=0)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.set_title("Reason Code Breakdown", loc="left", fontweight="bold")

    for bar, v in zip(hbars, vals):
        ax2.text(v + 1.2, bar.get_y() + bar.get_height() / 2, f"{v}", va="center", fontweight="bold")

    legend_patches = [
        mpatches.Patch(color="#64748B", label="Non-claim"),
        mpatches.Patch(color="#2F855A", label="Auto-eligible"),
        mpatches.Patch(color="#D97706", label="Review / Guardrail"),
        mpatches.Patch(color="#B91C1C", label="Mismatch / High-value"),
    ]
    ax2.legend(handles=legend_patches, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.5)

    fig.suptitle(f"Freight Claims Triage Overview (n = {summary['total_rows']})", x=0.07, y=0.94, ha="left", fontsize=16, fontweight="bold")
    out = Path("outputs/triage_overview.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=180, facecolor="#F8FAFC")


if __name__ == "__main__":
    main()
