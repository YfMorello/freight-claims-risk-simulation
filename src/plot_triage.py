import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LinearSegmentedColormap
import numpy as np


def main() -> None:
    summary_path = Path("outputs/triage_summary.json")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    reasons = summary["reason_counts"]

    cmap = LinearSegmentedColormap.from_list(
        "slate_mint_sky_yellow",
        ["#64888B", "#78A8A8", "#8FC9BA", "#A8D5E5", "#E8DF9B"],
    )

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.5), dpi=180, facecolor="#F7F9FA")
    fig.subplots_adjust(wspace=0.58, top=0.80, bottom=0.14, left=0.07, right=0.94)

    queue_labels = ["Human Review", "Auto-Eligible"]
    queue_vals = [summary["human_review_rows"], summary["auto_eligible_rows"]]
    bars = ax1.bar(
        queue_labels,
        queue_vals,
        color=["#64888B", "#98C9B8"],
        width=0.52,
        zorder=3,
    )
    ax1.set_facecolor("#FFFFFF")
    ax1.set_ylim(0, max(queue_vals) * 1.28)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.7, color="#DCE3E8", zorder=0)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.set_title("Queue Routing Split", loc="left", fontweight="bold", color="#1E293B", pad=12)

    for bar in bars:
        h = bar.get_height()
        pct = h / summary["total_rows"] * 100
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h + 4,
            f"{int(h)}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontweight="bold",
            color="#1E293B",
        )

    ordered = sorted(reasons.items(), key=lambda x: x[1])
    keys = [k for k, _ in ordered]
    vals = np.array([v for _, v in ordered], dtype=float)

    norm = mcolors.Normalize(vmin=vals.min(), vmax=vals.max())
    grad_colors = [cmap(1.0 - norm(v)) for v in vals]

    ax2.set_facecolor("#FFFFFF")
    hbars = ax2.barh(keys, vals, color=grad_colors, height=0.62, zorder=3)
    ax2.set_xlim(0, vals.max() * 1.20)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.7, color="#DCE3E8", zorder=0)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.set_title("Reason Code Breakdown (#64888B Gradient)", loc="left", fontweight="bold", color="#1E293B", pad=12)

    for bar, v in zip(hbars, vals):
        ax2.text(
            v + 1.2,
            bar.get_y() + bar.get_height() / 2,
            f"{int(v)}",
            va="center",
            fontweight="bold",
            color="#1E293B",
        )

    sm = plt.cm.ScalarMappable(cmap=cmap.reversed(), norm=norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax2, fraction=0.035, pad=0.03)
    cbar.set_label("Count", fontsize=9, color="#475569")

    fig.suptitle(
        f"Freight Claims Triage Overview (n = {summary['total_rows']})",
        x=0.07,
        y=0.93,
        ha="left",
        fontsize=16,
        fontweight="bold",
        color="#0F172A",
    )
    fig.text(0.07, 0.87, "Anchor #64888B -> Sage/Mint -> Sky Blue -> Soft Yellow", fontsize=10, color="#475569")

    out = Path("outputs/triage_overview.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=180, facecolor="#F7F9FA")


if __name__ == "__main__":
    main()
