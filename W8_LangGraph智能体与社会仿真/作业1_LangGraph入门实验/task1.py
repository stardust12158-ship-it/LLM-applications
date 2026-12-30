import os
import sys
from typing import TypedDict

from dotenv import load_dotenv
from openai import OpenAI
from langgraph.graph import StateGraph, START, END

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()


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


# 1) 共享状态：全图的白板
class ResearchState(TypedDict):
    research_goal: str
    hypotheses: str
    round: int


# 2) 节点函数：读状态 → 调 LLM → 返回增量 dict
def generate(state: ResearchState) -> dict:
    user = (
        f"研究目标：「{state['research_goal']}」\n"
        "请据此提出 2 条面向研究目标的研究假设。要求：每条都是"
        "明确变量间关系、直指研究问题的陈述句，用编号列出。"
    )
    hyp = _chat(
        "你是一位科研假设生成器，只提出面向研究目标的研究假设。",
        user,
        temperature=0.8,
    )
    return {"hypotheses": hyp, "round": state.get("round", 0) + 1}


# 3) 组装图：START → generate → END
g = StateGraph(ResearchState)
g.add_node("generate", generate)
g.add_edge(START, "generate")
g.add_edge("generate", END)
graph = g.compile()

# 4) 流式执行并回放每一步状态变化
INIT: ResearchState = {
    "research_goal": "课程论文写作中使用AI对学生成长的影响机理是什么",
    "hypotheses": "",
    "round": 0,
}

state = dict(INIT)
process_log = []
for step in graph.stream(INIT, stream_mode="updates"):
    for node, update in step.items():
        process_log.append((node, dict(state), update))
        state.update(update)

result = state

print(f"轮数: {result['round']}")
print(f"假设:\n{result['hypotheses']}")

FIELDS = ("research_goal", "hypotheses", "round")


def _show(label: str, snapshot: dict) -> None:
    print(f"  {label}:")
    for key in FIELDS:
        if key not in snapshot:
            print(f"    {key:<14}= （未更新）")
            continue
        text = "（空）" if snapshot[key] == "" else str(snapshot[key])
        text = text.replace("\n", "\n" + " " * 20)
        print(f"    {key:<14}= {text}")


print("\n===== 工作过程回放 =====")
for i, (node, received, update) in enumerate(process_log, 1):
    print(f"[第 {i} 步] 节点 {node}")
    _show("收到状态（完整）", received)
    _show("返回更新（增量）", update)
