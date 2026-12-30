import json
import os
import re
import statistics
import sys
from typing import TypedDict

from dotenv import load_dotenv
from openai import OpenAI
from langgraph.graph import StateGraph, START, END

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

MAX_MEMORY = 8
OPINION_SCALE = "立场量表 [-1, +1]：-1 强烈反对，0 中立，+1 强烈支持。"


def _chat(system: str, user: str, temperature: float = 0.7) -> str:
    client = OpenAI(
        base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com"),
        api_key=os.getenv("LLM_API_KEY") or os.getenv("DEEPSEEK_API_KEY") or "not-needed",
    )
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "deepseek-flash"),
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
    )
    return resp.choices[0].message.content or ""


class MindState(TypedDict, total=False):
    persona: str
    topic: str
    opinion: float
    observation: list[float]
    seen_comments: list[str]
    memory: list[dict]
    round: int
    neighbor_mean: float
    has_neighbors: bool
    reflection: str
    new_opinion: float
    reason: str


def _format_memory(memory: list[dict]) -> str:
    if not memory:
        return "（尚无历史记忆）"
    lines = []
    for m in memory[-4:]:
        lines.append(
            f"第 {m['round']} 轮：我在 {m['opinion']:+.2f} → 调整为 {m['new']:+.2f}（理由：{m['reason']}）"
        )
    return "\n".join(lines)


def _format_context(state: MindState) -> str:
    obs = state.get("observation") or []
    comments = state.get("seen_comments") or []
    obs_str = ", ".join(f"{x:+.2f}" for x in obs) if obs else "（无）"
    comments_str = "\n".join(f"- {c}" for c in comments) if comments else "（无评论）"
    return (
        f"议题：{state.get('topic', '')}\n"
        f"你的身份：{state.get('persona', '')}\n"
        f"{OPINION_SCALE}\n"
        f"你当前的立场：{float(state.get('opinion', 0.0)):+.2f}\n"
        f"本轮听到的邻居立场：{obs_str}（均值 {float(state.get('neighbor_mean', 0.0)):+.2f}）\n"
        f"本轮刷到的邻居评论：\n{comments_str}\n"
        f"你的近期信念记忆：\n{_format_memory(state.get('memory') or [])}"
    )


def perceive(state: MindState) -> dict:
    """感知：纯代码，统计邻居立场均值与是否存在邻居。"""
    obs = [float(x) for x in (state.get("observation") or [])]
    mean = statistics.fmean(obs) if obs else 0.0
    return {"neighbor_mean": mean, "has_neighbors": bool(obs)}


def route_after_perceive(state: MindState) -> str:
    """条件边：听到邻居才反思；无邻居则短路走 hold。"""
    return "reflect" if state.get("has_neighbors") else "hold"


def reflect(state: MindState) -> dict:
    """反思：LLM 第一人称心理活动，不输出具体数值决定。"""
    user = (
        f"{_format_context(state)}\n\n"
        "请用第一人称写出 2–3 句简短的内心反思：你怎么看待邻居的观点和评论？你动摇了吗？"
        "不要给出具体数值决定。"
    )
    text = _chat(
        "你在扮演一个具体的人参与公共议题讨论。请保持角色、用第一人称说话。",
        user,
        temperature=0.7,
    )
    return {"reflection": text.strip()}


def decide(state: MindState) -> dict:
    """决策：LLM 输出严格 JSON；解析失败则兜底保持原立场。"""
    old_op = float(state.get("opinion", 0.0))
    user = (
        f"{_format_context(state)}\n\n"
        f"你刚才的内心反思：\n{state.get('reflection', '')}\n\n"
        "请据此决定你本轮的新立场，并只输出一个严格合法的 JSON 对象（不要额外解释或代码块）：\n"
        '{"new_opinion": <介于 -1.0 和 1.0 之间的浮点数>, "reason": "<1-2 句公开表态理由>"}'
    )
    raw = _chat(
        "你是一位理性的公共议题讨论参与者。请严格只输出一个合法 JSON 对象。",
        user,
        temperature=0.3,
    )
    new_op = old_op
    reason = "解析失败，保持原有立场。"
    try:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            data = json.loads(m.group(0))
            val = float(data["new_opinion"])
            new_op = max(-1.0, min(1.0, val))
            reason = str(data.get("reason", "")).strip() or "综合各方意见后做出调整。"
    except Exception:
        pass

    memory = list(state.get("memory") or [])
    memory.append(
        {
            "round": int(state.get("round", 0)),
            "opinion": old_op,
            "new": new_op,
            "reason": reason,
        }
    )
    memory = memory[-MAX_MEMORY:]
    return {"new_opinion": new_op, "reason": reason, "memory": memory}


def hold(state: MindState) -> dict:
    """无邻居短路：不调 LLM，保持原立场并记录记忆。"""
    old_op = float(state.get("opinion", 0.0))
    reason = "这轮没有听到邻居的声音，暂时保持原有立场。"
    memory = list(state.get("memory") or [])
    memory.append(
        {
            "round": int(state.get("round", 0)),
            "opinion": old_op,
            "new": old_op,
            "reason": reason,
        }
    )
    memory = memory[-MAX_MEMORY:]
    return {
        "reflection": "（跳过反思：本轮无邻居输入）",
        "new_opinion": old_op,
        "reason": reason,
        "memory": memory,
    }


def build_mind_graph():
    g = StateGraph(MindState)
    g.add_node("perceive", perceive)
    g.add_node("reflect", reflect)
    g.add_node("decide", decide)
    g.add_node("hold", hold)
    g.add_edge(START, "perceive")
    g.add_conditional_edges(
        "perceive",
        route_after_perceive,
        {"reflect": "reflect", "hold": "hold"},
    )
    g.add_edge("reflect", "decide")
    g.add_edge("decide", END)
    g.add_edge("hold", END)
    return g.compile()


DEMO_SCRIPT = [
    (
        [-0.7, -0.5],
        [
            "过度依赖 AI 写课程论文会让研究生丧失文献精读和独立论证的训练机会。",
            "很多同学直接让 AI 生成文献综述，甚至没核对引用真实性，学术基本功反而退化了。",
        ],
    ),
    (
        [],
        [],
    ),
    (
        [0.4, -0.2],
        [
            "把 AI 当作润色、查漏补缺和代码调试助手可以大幅提高效率，关键是要设定使用边界。",
            "只要核心论点和实证设计自己把控，适当借助 AI 工具未尝不可，但绝不能‘尽可能多地使用’。",
        ],
    ),
]


if __name__ == "__main__":
    graph = build_mind_graph()
    state = {
        "persona": "我是一名财经高校的硕士研究生，平时用 AI 查资料、改代码，也担心被它替代思考。",
        "topic": "研究生在课程论文写作中应该尽可能多地使用AI工具辅助",
        "opinion": 0.3,
        "memory": [],
    }
    print(f"议题：{state['topic']}\n初始立场：{state['opinion']:+.2f}\n")

    if "--demo" in sys.argv:
        for i, (observation, comments) in enumerate(DEMO_SCRIPT, 1):
            print(f"【第 {i} 轮输入】邻居立场：{observation or '（无邻居）'}")
            for c in comments:
                print(f"  评论：{c}")
            out = graph.invoke(
                {**state, "observation": observation, "seen_comments": comments, "round": i}
            )
            state["opinion"], state["memory"] = out["new_opinion"], out["memory"]
            print(f"--- 第 {i} 轮输出 ---")
            print(f"反思：{out.get('reflection', '')}")
            print(f"决策：{out['new_opinion']:+.2f}\n理由：{out['reason']}\n")
    else:
        i = 0
        while True:
            i += 1
            try:
                raw = input("① 这轮听到的邻居立场 [-1,+1]（如 -0.7, -0.5, +0.6；回车=无邻居）：")
            except EOFError:
                break
            observation = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", raw or "")]
            print("② 这轮刷到的评论（逐行输入，空行结束）：")
            comments = []
            while True:
                try:
                    line = input("   > ").strip()
                except EOFError:
                    line = ""
                if not line:
                    break
                comments.append(line)
            out = graph.invoke(
                {**state, "observation": observation, "seen_comments": comments, "round": i}
            )
            state["opinion"], state["memory"] = out["new_opinion"], out["memory"]
            print(f"--- 第 {i} 轮 ---\n反思：{out.get('reflection', '')}")
            print(f"决策：{out['new_opinion']:+.2f}\n理由：{out['reason']}\n")
            try:
                cont = input("回车继续下一轮（输入 q 结束）：").strip().lower()
            except EOFError:
                break
            if cont == "q":
                break

    print(f"最终立场：{state['opinion']:+.2f}")
    print("\n=== 记忆轨迹（可被「访谈」） ===")
    for m in state["memory"]:
        print(f"第 {m['round']} 轮：{m['opinion']:+.2f} → {m['new']:+.2f}｜{m['reason']}")
