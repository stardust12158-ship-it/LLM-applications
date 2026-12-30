"""路线 B：Streamlit 配置台 + Plotly 网络图与极化曲线 + A/B 对比闭环。
启动命令：
    streamlit run src/app.py
"""
from __future__ import annotations

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from world import SimConfig, PolarizationModel


st.set_page_config(page_title="舆论极化仿真配置台", layout="wide")
st.title("舆论极化与跨群干预仿真系统（Mesa 3.x + Streamlit）")
st.caption("对应 Week 08 社会仿真系统设计（路线 A + 路线 B）")

with st.sidebar:
    st.header("1. 实验参数配置")
    topology = st.selectbox("网络拓扑", ["community", "small_world"], index=0)
    n_agents = st.slider("Agent 数量 N", min_value=10, max_value=40, value=20, step=2)
    n_rounds = st.slider("仿真轮数 T", min_value=3, max_value=15, value=8, step=1)
    bridges = st.slider("初始跨群桥接边数（community）", min_value=0, max_value=10, value=1)
    init_center = st.slider("初始双峰立场强度", min_value=0.2, max_value=0.8, value=0.55, step=0.05)
    seed = st.number_input("随机种子 seed", min_value=0, max_value=9999, value=42, step=1)

    st.header("2. 人工裁决点（HITL 干预开关）")
    intervention_enabled = st.checkbox("启用跨群桥接与理性评论推送干预", value=False)
    intervention_round = st.slider("干预触发轮次", min_value=1, max_value=max(1, n_rounds), value=min(3, n_rounds))
    run_btn = st.button("运行仿真（同 seed A/B 对比）", type="primary")


def _plot_network(artifact: dict) -> go.Figure:
    last_agents = artifact["trajectory"][-1]["agents"]
    G = nx.Graph()
    for a in last_agents:
        G.add_node(a["id"], opinion=a["opinion"], camp=a["camp"], persona=a["persona"])
    G.add_edges_from(artifact["edges_final"])
    pos = nx.spring_layout(G, seed=int(artifact["config"]["seed"]))

    edge_x, edge_y = [], []
    for u, v in G.edges():
        edge_x.extend([pos[u][0], pos[v][0], None])
        edge_y.extend([pos[u][1], pos[v][1], None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y, mode="lines",
        line={"width": 0.8, "color": "#aaaaaa"}, hoverinfo="none",
    )
    node_x = [pos[a["id"]][0] for a in last_agents]
    node_y = [pos[a["id"]][1] for a in last_agents]
    opinions = [a["opinion"] for a in last_agents]
    hover = [
        f"{a['persona']}<br>阵营: {a['camp']}<br>立场: {a['opinion']:+.3f}<br>理由: {a['reason']}"
        for a in last_agents
    ]
    node_trace = go.Scatter(
        x=node_x, y=node_y, mode="markers", hovertext=hover, hoverinfo="text",
        marker={
            "size": 14,
            "color": opinions,
            "colorscale": "RdBu",
            "cmin": -1,
            "cmax": 1,
            "colorbar": {"title": "立场 [-1,+1]"},
            "line": {"width": 1, "color": "#333333"},
        },
    )
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title="终态社交网络与立场分布",
        showlegend=False,
        margin={"l": 10, "r": 10, "t": 40, "b": 10},
        xaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        yaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
    )
    return fig


if run_btn or "art_cur" not in st.session_state:
    cfg_cur = SimConfig(
        n_agents=n_agents,
        n_rounds=n_rounds,
        topology=topology,
        bridges=bridges,
        init_center=init_center,
        intervention_enabled=intervention_enabled,
        intervention_round=intervention_round,
        seed=int(seed),
    )
    cfg_ref = SimConfig(
        n_agents=n_agents,
        n_rounds=n_rounds,
        topology=topology,
        bridges=bridges,
        init_center=init_center,
        intervention_enabled=not intervention_enabled,
        intervention_round=intervention_round,
        seed=int(seed),
    )
    st.session_state["art_cur"] = PolarizationModel(cfg_cur).run_all()
    st.session_state["art_ref"] = PolarizationModel(cfg_ref).run_all()

art_cur = st.session_state["art_cur"]
art_ref = st.session_state["art_ref"]

df_cur = pd.DataFrame(art_cur["metrics_by_round"])
df_ref = pd.DataFrame(art_ref["metrics_by_round"])

c1, c2, c3, c4 = st.columns(4)
mf = art_cur["metrics_by_round"][-1]
c1.metric("终态极化指数 (std)", f"{mf['polarization_std']:.4f}")
c2.metric("终态簇数", f"{mf['n_clusters']}")
c3.metric("极端立场占比", f"{mf['extreme_ratio']:.1%}")
c4.metric("跨群连边比例", f"{mf['cross_cutting_ratio']:.4f}")

col_left, col_right = st.columns(2)
with col_left:
    st.plotly_chart(_plot_network(art_cur), width="stretch")

with col_right:
    label_cur = "当前配置（干预开）" if art_cur["config"]["intervention_enabled"] else "当前配置（干预关）"
    label_ref = "对照组（干预关）" if art_cur["config"]["intervention_enabled"] else "对照组（干预开）"
    fig_curve = go.Figure()
    fig_curve.add_trace(go.Scatter(x=df_cur["round"], y=df_cur["polarization_std"], mode="lines+markers", name=label_cur))
    fig_curve.add_trace(go.Scatter(x=df_ref["round"], y=df_ref["polarization_std"], mode="lines+markers", line={"dash": "dash"}, name=label_ref))
    fig_curve.update_layout(
        title="A/B 对照：逐轮极化指数 (std) 演化曲线",
        xaxis_title="轮次",
        yaxis_title="极化指数 (pstdev)",
    )
    st.plotly_chart(fig_curve, width="stretch")

st.subheader("Agent 逐轮轨迹抽查")
sel_id = st.selectbox("选择 Agent ID", options=list(range(art_cur["config"]["n_agents"])), index=0)
agent_rows = []
for snap in art_cur["trajectory"]:
    ag = snap["agents"][sel_id]
    agent_rows.append(
        {
            "轮次": snap["round"],
            "干预状态": "开" if snap["intervention_active"] else "关",
            "立场": ag["opinion"],
            "更新痕迹 / 理由": ag["reason"],
        }
    )
st.dataframe(pd.DataFrame(agent_rows), width="stretch")
