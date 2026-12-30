"""Mesa 3.x + NetworkX 舆论极化仿真世界（路线 A：纯 mock 规则世界，确定性同 seed 可复现）。"""
from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import mesa
import networkx as nx

from metrics import compute_round_metrics


@dataclass
class SimConfig:
    topic: str = "研究生在课程论文写作中应该尽可能多地使用AI工具辅助"
    n_agents: int = 20
    n_rounds: int = 8
    topology: str = "community"  # "community" | "small_world"
    bridges: int = 1             # community 拓扑下的跨群桥接边数
    init_center: float = 0.55    # 双峰初始立场中心强度（阵营 0 在 -center，阵营 1 在 +center）
    echo_strength: float = 0.14  # 同阵营强化步长
    cross_pull: float = 0.22     # 跨阵营缓和拉回步长
    intervention_enabled: bool = False  # A/B 干预开关：跨群桥接与理性评论推送
    intervention_round: int = 3         # 第几轮触发干预
    intervention_bridges: int = 6       # 干预新增的跨群桥接边数
    intervention_damping: float = 0.18  # 干预推送跨群理性评论带来的缓和力度
    seed: int = 42


def build_network(cfg: SimConfig, rng: random.Random) -> tuple[nx.Graph, dict[int, int]]:
    """构造社交网络并派生阵营 camp（0 或 1）。"""
    n = cfg.n_agents
    half = n // 2
    camps: dict[int, int] = {}

    if cfg.topology == "community":
        # 两个内部较密集的社区 + 少量跨群桥接边（回音室结构）
        G = nx.Graph()
        G.add_nodes_from(range(n))
        group0 = list(range(0, half))
        group1 = list(range(half, n))
        for i in group0:
            camps[i] = 0
        for i in group1:
            camps[i] = 1
        for group in (group0, group1):
            m = len(group)
            for idx, u in enumerate(group):
                for offset in (1, 2):
                    v = group[(idx + offset) % m]
                    if u != v:
                        G.add_edge(u, v)
        # 跨群桥接边
        possible_bridges = [(u, v) for u in group0 for v in group1]
        rng.shuffle(possible_bridges)
        for u, v in possible_bridges[: max(0, cfg.bridges)]:
            G.add_edge(u, v)
    else:
        # small_world 拓扑 + 奇偶交替阵营（天然跨群接触）
        k = min(4, max(2, n - 1))
        if k % 2 == 1:
            k -= 1
        G = nx.watts_strogatz_graph(n=n, k=k, p=0.25, seed=cfg.seed)
        for i in range(n):
            camps[i] = i % 2

    return G, camps


PERSONA_ROLES = [
    "经管类硕士生",
    "社会学博士生",
    "公共政策硕士生",
    "金融学硕士生",
    "法学研究生",
]


class OpinionAgent(mesa.Agent):
    """单个模拟参与者：每轮读取邻居立场并按规则更新立场、记录可审计痕迹。"""

    def __init__(
        self,
        model: "PolarizationModel",
        node_id: int,
        camp: int,
        init_opinion: float,
        persona: str,
    ) -> None:
        super().__init__(model)
        self.node_id = node_id
        self.camp = camp
        self.opinion = init_opinion
        self.persona = persona
        self.last_reason = "初始立场"

    def step(self) -> None:
        cfg = self.model.cfg
        neighbors_ids = list(self.model.G.neighbors(self.node_id))
        if not neighbors_ids:
            self.last_reason = "本轮无邻居连边，保持原立场。"
            return

        same_ops = []
        cross_ops = []
        for nid in neighbors_ids:
            other = self.model.agent_by_node[nid]
            if other.camp == self.camp:
                same_ops.append(other.opinion)
            else:
                cross_ops.append(other.opinion)

        old = self.opinion
        delta = 0.0
        reasons = []

        if same_ops and not cross_ops:
            # 纯同阵营回音室：立场向所属阵营极点强化
            target = -1.0 if self.camp == 0 else 1.0
            delta += cfg.echo_strength * (target - old)
            reasons.append(f"仅接触 {len(same_ops)} 位同阵营邻居，产生回音强化")
        else:
            if same_ops:
                same_mean = sum(same_ops) / len(same_ops)
                delta += 0.5 * cfg.echo_strength * (same_mean - old)
            if cross_ops:
                cross_mean = sum(cross_ops) / len(cross_ops)
                delta += cfg.cross_pull * (cross_mean - old)
                reasons.append(f"接触 {len(cross_ops)} 位跨阵营邻居，立场向理性折中拉回")

        # 若干预已激活，额外注入跨群理性评论缓和效应
        if self.model.intervention_active:
            delta += cfg.intervention_damping * (0.0 - old)
            reasons.append("收到跨群理性推荐评论，极端度收敛")

        new_op = max(-1.0, min(1.0, old + delta))
        self.opinion = round(new_op, 4)
        self.last_reason = "；".join(reasons) if reasons else "微调立场"


class PolarizationModel(mesa.Model):
    """Mesa 3.x 世界模型：管理网络、逐轮调度、干预开关与完整落盘工件。"""

    def __init__(self, cfg: SimConfig) -> None:
        super().__init__(rng=cfg.seed)
        self.cfg = cfg
        self.py_rng = random.Random(cfg.seed)
        self.G, self.camps = build_network(cfg, self.py_rng)
        self.agent_by_node: dict[int, OpinionAgent] = {}
        self.intervention_active = False
        self.current_round = 0

        # 初始化双峰立场（围绕 -init_center 与 +init_center 加小幅均匀扰动）
        for nid in range(cfg.n_agents):
            camp = self.camps[nid]
            base = -cfg.init_center if camp == 0 else cfg.init_center
            jitter = self.py_rng.uniform(-0.12, 0.12)
            init_op = round(max(-1.0, min(1.0, base + jitter)), 4)
            persona = f"{PERSONA_ROLES[nid % len(PERSONA_ROLES)]} #{nid:02d}"
            ag = OpinionAgent(self, nid, camp, init_op, persona)
            self.agent_by_node[nid] = ag

        self.history_metrics: list[dict[str, Any]] = []
        self.trajectory: list[dict[str, Any]] = []
        self._record_snapshot(round_idx=0)

    def _apply_intervention_if_needed(self) -> None:
        cfg = self.cfg
        if (
            cfg.intervention_enabled
            and not self.intervention_active
            and self.current_round >= cfg.intervention_round
        ):
            self.intervention_active = True
            group0 = [u for u, c in self.camps.items() if c == 0]
            group1 = [u for u, c in self.camps.items() if c == 1]
            candidates = [(u, v) for u in group0 for v in group1 if not self.G.has_edge(u, v)]
            self.py_rng.shuffle(candidates)
            for u, v in candidates[: cfg.intervention_bridges]:
                self.G.add_edge(u, v)

    def _record_snapshot(self, round_idx: int) -> None:
        opinions = [self.agent_by_node[i].opinion for i in range(self.cfg.n_agents)]
        m = compute_round_metrics(opinions, self.G, self.camps)
        m["round"] = round_idx
        m["intervention_active"] = self.intervention_active
        self.history_metrics.append(m)
        self.trajectory.append(
            {
                "round": round_idx,
                "intervention_active": self.intervention_active,
                "agents": [
                    {
                        "id": i,
                        "camp": self.camps[i],
                        "persona": self.agent_by_node[i].persona,
                        "opinion": self.agent_by_node[i].opinion,
                        "reason": self.agent_by_node[i].last_reason,
                    }
                    for i in range(self.cfg.n_agents)
                ],
            }
        )

    def step(self) -> None:
        self.current_round += 1
        self._apply_intervention_if_needed()
        # Mesa 3.x 标准随机顺序激活
        self.agents.shuffle_do("step")
        self._record_snapshot(self.current_round)

    def run_all(self) -> dict[str, Any]:
        for _ in range(self.cfg.n_rounds):
            self.step()
        return {
            "config": asdict(self.cfg),
            "cost": {"backend": "mock", "llm_calls": 0, "estimated_cny": 0.0},
            "edges_final": [[int(u), int(v)] for u, v in self.G.edges()],
            "metrics_by_round": self.history_metrics,
            "trajectory": self.trajectory,
        }


def run_and_save(cfg: SimConfig, save_path: Path | None = None) -> dict[str, Any]:
    model = PolarizationModel(cfg)
    artifact = model.run_all()
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(json.dumps(artifact, ensure_ascii=False, indent=2), encoding="utf-8")
    return artifact
