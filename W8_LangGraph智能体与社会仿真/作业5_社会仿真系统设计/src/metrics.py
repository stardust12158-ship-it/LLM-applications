"""极化指标五件套与网络结构指标计算（对应 langgraph-sim-app-lab.md §3.3）。"""
from __future__ import annotations

import statistics
from typing import Any

import networkx as nx


def compute_n_clusters(opinions: list[float], gap_threshold: float = 0.35) -> int:
    """将全体立场排序后，按相邻断口 (> gap_threshold) 切分簇数。"""
    if not opinions:
        return 0
    vals = sorted(float(x) for x in opinions)
    clusters = 1
    for i in range(1, len(vals)):
        if vals[i] - vals[i - 1] > gap_threshold:
            clusters += 1
    return clusters


def compute_cross_cutting_ratio(G: nx.Graph, camps: dict[int, int]) -> float:
    """结构自变量：跨阵营边占总边数的比例。"""
    edges = list(G.edges())
    if not edges:
        return 0.0
    cross = sum(1 for u, v in edges if camps.get(u) != camps.get(v))
    return round(cross / len(edges), 4)


def compute_round_metrics(
    opinions: list[float],
    G: nx.Graph,
    camps: dict[int, int],
    extreme_threshold: float = 0.6,
    gap_threshold: float = 0.35,
) -> dict[str, Any]:
    """计算单轮极化指标五件套：
    1. polarization_std: 全体立场总体标准差（pstdev）
    2. n_clusters: 排序断口切分簇数
    3. extreme_ratio: |opinion| >= 0.6 的极端立场占比
    4. mean_opinion: 全体立场均值
    5. cross_cutting_ratio: 网络跨阵营连边占比（结构自变量）
    """
    n = len(opinions)
    if n == 0:
        return {
            "polarization_std": 0.0,
            "n_clusters": 0,
            "extreme_ratio": 0.0,
            "mean_opinion": 0.0,
            "cross_cutting_ratio": 0.0,
        }
    std = statistics.pstdev(opinions)
    n_clusters = compute_n_clusters(opinions, gap_threshold=gap_threshold)
    extreme_ratio = sum(1 for x in opinions if abs(x) >= extreme_threshold) / n
    mean_op = statistics.fmean(opinions)
    ccr = compute_cross_cutting_ratio(G, camps)
    return {
        "polarization_std": round(std, 4),
        "n_clusters": n_clusters,
        "extreme_ratio": round(extreme_ratio, 4),
        "mean_opinion": round(mean_op, 4),
        "cross_cutting_ratio": ccr,
    }
