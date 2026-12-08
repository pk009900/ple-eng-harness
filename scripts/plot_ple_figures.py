"""
Generates the 3 mandatory Kaggle Writeup figures from your real PLE dev-set eval results JSON.
Usage: python scripts/plot_ple_figures.py eval_summary.json
"""
import json
import sys
from pathlib import Path
import matplotlib.pyplot as plt


def plot_figures(summary_path: str, out_dir: str = "writeup_figures"):
    data = json.loads(Path(summary_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Figure 2: Score vs Cost across models/ablations
    runs = data.get("runs", [])
    if runs:
        fig, ax = plt.subplots(figsize=(7, 4.2), dpi=180)
        for r in runs:
            ax.scatter(r["cost_usd"], r["score_pct"], s=110, label=r["name"])
            ax.annotate(r["name"], (r["cost_usd"], r["score_pct"]), xytext=(6, 4), textcoords="offset points", fontsize=9)
        ax.set_xlabel("Mean Cost per Dev Task (USD)")
        ax.set_ylabel("Dev-Set Score (%)")
        ax.set_title("PLE 29-Task Dev Set: Score vs. Cost Across Models & Ablations")
        ax.grid(True, linestyle="--", alpha=0.35)
        fig.tight_layout()
        fig.savefig(out / "fig2_score_vs_cost.png")
        plt.close(fig)

    # Figure 3: Dev-set Failure Breakdown
    failures = data.get("failure_breakdown", {})
    if failures:
        labels = list(failures.keys())
        counts = list(failures.values())
        fig, ax = plt.subplots(figsize=(7, 4.2), dpi=180)
        bars = ax.barh(labels, counts, color="#2563eb")
        ax.invert_yaxis()
        ax.set_xlabel("Number of Dev Tasks")
        ax.set_title("PLE 29-Task Dev Set: Root-Cause Failure Breakdown")
        for bar, v in zip(bars, counts):
            ax.text(v + 0.15, bar.get_y() + bar.get_height() / 2, str(v), va="center", fontsize=9)
        ax.grid(True, axis="x", linestyle="--", alpha=0.35)
        fig.tight_layout()
        fig.savefig(out / "fig3_failure_breakdown.png")
        plt.close(fig)

    print(f"Saved figures to {out.resolve()}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/plot_ple_figures.py <eval_summary.json>")
        sys.exit(1)
    plot_figures(sys.argv[1])
