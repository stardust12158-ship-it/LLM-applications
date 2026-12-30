"""一键运行路线 A 全部对照实验（基线 vs A/B 干预 vs 拓扑对照 + 同 seed 复现断言）并落盘 runs/。"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from world import SimConfig, run_and_save


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    runs_dir = root / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    # 1) A 组基线：community 回音室（bridges=1，关闭干预）
    cfg_baseline = SimConfig(topology="community", bridges=1, intervention_enabled=False, seed=42)
    art_base = run_and_save(cfg_baseline, runs_dir / "run_baseline.json")

    # 2) 同 seed 复现校验（再跑一次基线，断言逐项一致）
    art_base_repeat = run_and_save(cfg_baseline)
    assert art_base["metrics_by_round"] == art_base_repeat["metrics_by_round"], "同 seed 指标不一致！"
    assert art_base["trajectory"] == art_base_repeat["trajectory"], "同 seed 轨迹不一致！"

    # 3) B 组干预：同 seed=42，仅打开 intervention_enabled=True（第 3 轮触发跨群桥接与理性评论推送）
    cfg_ab = SimConfig(topology="community", bridges=1, intervention_enabled=True, seed=42)
    art_ab = run_and_save(cfg_ab, runs_dir / "run_intervention.json")

    # 4) 拓扑对照：同 seed=42，将 community 切换为 small_world（跨群接触结构）
    cfg_sw = SimConfig(topology="small_world", bridges=1, intervention_enabled=False, seed=42)
    art_sw = run_and_save(cfg_sw, runs_dir / "run_small_world.json")

    rows = []
    for name, art in [
        ("基线(community, bridges=1, 无干预)", art_base),
        ("干预(community, bridges=1, 第3轮起跨群干预)", art_ab),
        ("拓扑对照(small_world, 无干预)", art_sw),
    ]:
        m0 = art["metrics_by_round"][0]
        mf = art["metrics_by_round"][-1]
        row = {
            "scenario": name,
            "seed": art["config"]["seed"],
            "init_std": m0["polarization_std"],
            "final_std": mf["polarization_std"],
            "init_clusters": m0["n_clusters"],
            "final_clusters": mf["n_clusters"],
            "final_extreme_ratio": mf["extreme_ratio"],
            "init_cross_cutting_ratio": m0["cross_cutting_ratio"],
            "final_cross_cutting_ratio": mf["cross_cutting_ratio"],
        }
        rows.append(row)

    csv_path = runs_dir / "summary_ab.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("[OK] 同 seed=42 复现校验通过：两次基线运行指标与逐轮轨迹 100% 一致。\n")
    print("===== 实验结果对比汇总 =====")
    for r in rows:
        print(
            f"- {r['scenario']}:\n"
            f"    极化指数 std: {r['init_std']:.4f} → {r['final_std']:.4f} | "
            f"簇数: {r['init_clusters']} → {r['final_clusters']} | "
            f"极端占比: {r['final_extreme_ratio']:.2%} | "
            f"跨群边比例: {r['init_cross_cutting_ratio']:.4f} → {r['final_cross_cutting_ratio']:.4f}"
        )

    print("\n===== 抽查 Agent #00 逐轮轨迹（基线 vs 干预） =====")
    for r_idx in (0, 2, 4, 8):
        a0_base = art_base["trajectory"][r_idx]["agents"][0]
        a0_ab = art_ab["trajectory"][r_idx]["agents"][0]
        print(
            f"  第 {r_idx} 轮 | 基线: {a0_base['opinion']:+.4f} ({a0_base['reason']}) "
            f"|| 干预: {a0_ab['opinion']:+.4f} ({a0_ab['reason']})"
        )


if __name__ == "__main__":
    main()
