import os
import sys
from typing import TypedDict

from dotenv import load_dotenv
from openai import OpenAI
from langgraph.graph import StateGraph, START, END

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

MAX_ROUNDS = 3


def _chat(system: str, user: str, temperature: float = 0.7) -> str:
    """一次 LLM 调用：使用 openai SDK，配置从 .env / 环境变量读取。"""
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


class ResearchState(TypedDict):
    research_goal: str
    hypotheses: str
    critique: str
    round: int
    passed: bool


def generate(state: ResearchState) -> dict:
    next_round = state.get("round", 0) + 1
    print(f"[第 {next_round} 轮] generate：生成/修订研究假设...")
    if state.get("round", 0) == 0:
        user = (
            f"研究目标：「{state['research_goal']}」\n"
            "请据此提出 2 条面向研究目标的研究假设。要求：每条都是"
            "明确变量间关系、直指研究问题的陈述句，用编号列出。"
        )
    else:
        user = (
            f"研究目标：「{state['research_goal']}」\n"
            f"上一轮假设：\n{state.get('hypotheses', '')}\n\n"
            f"方法学批评意见：\n{state.get('critique', '')}\n\n"
            "请逐条回应批评意见，给出修订后的 2 条研究假设（仍紧扣研究目标、变量关系清晰、编号列出）。"
        )
    hyp = _chat(
        "你是一位科研假设生成器，只提出面向研究目标的研究假设。",
        user,
        temperature=0.8,
    )
    return {"hypotheses": hyp, "round": next_round}


def critic(state: ResearchState) -> dict:
    print(f"[第 {state.get('round', 0)} 轮] critic：审阅假设...")
    user = (
        f"研究目标：「{state['research_goal']}」\n"
        f"待审假设：\n{state['hypotheses']}\n\n"
        "请从以下四个标准严格审阅假设：\n"
        "① 目标一致性（是否紧扣研究目标）\n"
        "② 可行性（关键变量是否可操作化、能否用数据或实验检验）\n"
        "③ 新颖性（是否超越显而易见的常识）\n"
        "④ 伦理可行性（实证检验是否符合科研与教育伦理）\n\n"
        "输出格式要求：第一行只能是 VERDICT: PASS 或 VERDICT: REVISE；"
        "随后逐条给出具体、可操作的批评意见（若 PASS 则简述满足理由）。"
    )
    text = _chat("你是一位严格但公正的方法学批评者。", user, temperature=0.2)
    passed = "VERDICT: PASS" in text
    print(f"[第 {state.get('round', 0)} 轮] critic 裁决：{'PASS' if passed else 'REVISE'}")
    return {"critique": text, "passed": passed}


def route_after_critic(state: ResearchState) -> str:
    """条件边路由函数：通过或轮次用尽则结束，否则送回 generate 再修一轮。"""
    if state.get("passed") or state.get("round", 0) >= MAX_ROUNDS:
        return END
    return "generate"


g = StateGraph(ResearchState)
g.add_node("generate", generate)
g.add_node("critic", critic)
g.add_edge(START, "generate")
g.add_edge("generate", "critic")
g.add_conditional_edges(
    "critic",
    route_after_critic,
    {"generate": "generate", END: END},
)
graph = g.compile()

INIT: ResearchState = {
    "research_goal": "课程论文写作中使用AI对学生成长的影响机理是什么",
    "hypotheses": "",
    "critique": "",
    "round": 0,
    "passed": False,
}

state = dict(INIT)
process_log = []
for step in graph.stream(INIT, stream_mode="updates"):
    for node, update in step.items():
        process_log.append((node, dict(state), update))
        state.update(update)

result = state

print("\n===== 最终结果 =====")
print(f"轮数: {result['round']} | 通过: {result['passed']}")
print(f"最终假设:\n{result['hypotheses']}")
print(f"\n最终批评:\n{result['critique']}")
