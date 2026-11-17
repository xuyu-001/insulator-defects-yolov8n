"""Generate one archival report per experimental run."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs" / "all-trials-gpu"
WEIGHTS = ROOT / "实验权重"
ARCHIVE = ROOT / "实验归档"


def description_for(name: str) -> str:
    """Return the intended change for a known run name."""
    mappings = [
        ("baseline-seed", "基线重复实验，用于估计随机种子波动"),
        ("uvinsdet-baseline", "YOLOv8n 官方基线"),
        ("round3-m1", "M1：ADown 保留细节下采样"),
        ("round3-m2", "M2：AlignedFusion 跨尺度对齐融合"),
        ("round3-m3", "M3：EIoU 回归损失"),
        ("round4-m1", "M1：C2fCIB 紧凑倒残差特征提取"),
        ("round4-m2", "M2：C2fPSA 部分自注意力特征提取"),
        ("round4-m3", "M3：Focal-EIoU 回归损失"),
        ("round5-m1", "M1：C2fDSC 深度可分离特征提取"),
        ("round5-m2", "M2：DySample 内容感知上采样"),
        ("round5-m3", "M3：Focal-EIoU 重复验证"),
        ("round6-m1", "M1：ForegroundGuidedDetect 前景引导检测头"),
        ("round6-m2", "M2：C2fDSC + DySample 组合"),
        ("round6-m3", "M3：Focal-EIoU 重复验证"),
        ("round7-m1", "M1：ForegroundGuidedDetect 叠加 Focal-EIoU"),
        ("round7-m2", "M2：C2fDSC + DySample 叠加 Focal-EIoU"),
        ("round8-m1", "M1：YOLOv8s 教师蒸馏到 YOLOv8n"),
        ("round8-m2", "M2：SPPF 后接 C2PSA"),
        ("teacher-seed0", "YOLOv8s 教师模型"),
        ("teacher-m-seed0", "YOLOv8m 教师模型"),
        ("round9-m1", "M1：形状感知标签分配"),
        ("round9-m2", "M2：P3 竖向条带特征提取"),
        ("distill-m-seed", "M1：YOLOv8m 教师蒸馏 + Focal-EIoU"),
        ("distill-focal-mix-seed0", "M2 候选：MixUp 0.1"),
        ("distill-focal-cut-seed0", "M2 候选：CutMix 0.1"),
        ("distill-focal-both-seed", "最终组合：M1 蒸馏 + M2 MixUp/CutMix + M3 Focal-EIoU"),
    ]
    for prefix, text in mappings:
        if prefix in name:
            return text
    return "未分类实验"


def main() -> None:
    """Create per-run Markdown reports and a run index."""
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    records = []
    for result in sorted(RUNS.rglob("results.csv")):
        run_name = result.parent.name
        rows = list(csv.DictReader(result.open(newline="", encoding="utf-8")))
        if not rows:
            continue
        best = max(rows, key=lambda row: float(row["metrics/mAP50-95(B)"]))
        final = rows[-1]
        record = {
            "run_name": run_name,
            "description": description_for(run_name),
            "epoch": best["epoch"],
            "precision": best["metrics/precision(B)"],
            "recall": best["metrics/recall(B)"],
            "mAP50": best["metrics/mAP50(B)"],
            "mAP50_95": best["metrics/mAP50-95(B)"],
            "final_mAP50": final["metrics/mAP50(B)"],
            "final_mAP50_95": final["metrics/mAP50-95(B)"],
            "run_dir": result.parent,
            "weight": WEIGHTS / run_name / "best.pt",
        }
        records.append(record)
        case_dir = ARCHIVE / run_name
        case_dir.mkdir(parents=True, exist_ok=True)
        report = [
            f"# {run_name}",
            "",
            f"- 改动与目的：{record['description']}",
            f"- 最佳 epoch：{record['epoch']}",
            f"- Precision：{record['precision']}",
            f"- Recall：{record['recall']}",
            f"- mAP50：{record['mAP50']}",
            f"- mAP50-95：{record['mAP50_95']}",
            f"- 最后一轮 mAP50：{record['final_mAP50']}",
            f"- 最后一轮 mAP50-95：{record['final_mAP50_95']}",
            f"- 原始结果目录：`{record['run_dir']}`",
            f"- 独立权重：`{record['weight']}`",
            "",
            "## 判断",
            "",
        ]
        if float(record["mAP50_95"]) > 0.68:
            report.append("该实验达到高精度候选区间，应结合模块增量与稳定性继续保留。")
        elif float(record["mAP50_95"]) >= 0.668:
            report.append("该实验接近或略高于参考模型，需要更多种子确认，不能只凭一次结果判定有效。")
        else:
            report.append("该实验未达到参考模型的稳定增益门槛，作为失败对照归档。")
        (case_dir / "实验报告.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    index = [
        "# 单次实验报告索引",
        "",
        "| Run | Change | mAP50 | mAP50-95 | Report | Weight |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    for record in records:
        index.append(
            f"| {record['run_name']} | {record['description']} | {record['mAP50']} | "
            f"{record['mAP50_95']} | [报告]({record['run_name']}/实验报告.md) | "
            f"`{record['weight']}` |"
        )
    (ARCHIVE / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"reports={len(records)}")


if __name__ == "__main__":
    main()
