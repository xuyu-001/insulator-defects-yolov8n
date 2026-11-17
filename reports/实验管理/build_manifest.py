"""Build a complete manifest of experiment metrics, results, and saved weights."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs" / "all-trials-gpu"
WEIGHTS = ROOT / "实验权重"
OUT_CSV = ROOT / "实验管理" / "全部实验清单.csv"
OUT_MD = ROOT / "docs" / "experiment-archive.md"


def best_row(path: Path) -> dict[str, str] | None:
    """Return the row with the highest mAP50-95."""
    try:
        rows = list(csv.DictReader(path.open(newline="", encoding="utf-8")))
    except Exception:
        return None
    if not rows:
        return None
    return max(rows, key=lambda row: float(row["metrics/mAP50-95(B)"]))


def main() -> None:
    """Scan all run directories and write CSV and Markdown indexes."""
    records = []
    for result in sorted(RUNS.rglob("results.csv")):
        run_name = result.parent.name
        row = best_row(result)
        if row is None:
            continue
        weight = WEIGHTS / run_name / "best.pt"
        if not weight.exists() and run_name == "uvinsdet-baseline":
            weight = ROOT / "runs" / "uvinsdet-baseline-gpu" / "weights" / "best.pt"
        records.append(
            {
                "run_name": run_name,
                "epoch": row["epoch"],
                "precision": row["metrics/precision(B)"],
                "recall": row["metrics/recall(B)"],
                "mAP50": row["metrics/mAP50(B)"],
                "mAP50_95": row["metrics/mAP50-95(B)"],
                "results_csv": str(result),
                "weight": str(weight),
            }
        )

    fields = list(records[0]) if records else []
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

    lines = [
        "# 全部实验归档清单",
        "",
        "指标取每个实验 `results.csv` 中 mAP50-95 最高的 epoch。",
        "",
        "| Run | Epoch | Precision | Recall | mAP50 | mAP50-95 | Weight |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in records:
        try:
            weight = Path(row["weight"]).relative_to(ROOT).as_posix()
        except ValueError:
            weight = row["weight"]
        lines.append(
            f"| {row['run_name']} | {row['epoch']} | {row['precision']} | {row['recall']} | "
            f"{row['mAP50']} | {row['mAP50_95']} | {weight} |"
        )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"records={len(records)}")


if __name__ == "__main__":
    main()
