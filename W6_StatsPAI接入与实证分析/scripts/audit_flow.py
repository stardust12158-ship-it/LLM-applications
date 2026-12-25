"""Audit chain over the StatsPAI MCP server (path B).

Reloads Card (1995), refits the 2SLS with a result handle, runs
audit_result, then completes the checklist with the Anderson-Rubin
weak-IV-robust test/CI via call_function (the escape hatch for the
~1,200 registered functions that are not exposed as individual tools).
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcp_session import McpClient  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYTHON = os.path.abspath(os.path.join(ROOT, "..", ".venv-statspai", "Scripts", "python.exe"))
OUT = os.path.join(ROOT, "mcp", "03-audit.json")

FORMULA = "lwage ~ (educ ~ nearc4) + exper + expersq + black + south + smsa"
EXOG = ["exper", "expersq", "black", "south", "smsa"]


def text_of(resp):
    return "".join(c.get("text", "") for c in resp["result"].get("content", []))


def call(client, log, label, tool, args):
    t0 = time.time()
    resp = client.request("tools/call", {"name": tool, "arguments": args})
    raw = text_of(resp)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = raw
    log["exchanges"].append({"label": label, "tool": tool, "arguments": args, "response": parsed, "elapsed_s": round(time.time() - t0, 2)})
    print(f"[ok] {label} ({log['exchanges'][-1]['elapsed_s']}s)", flush=True)
    return parsed


def main():
    client = McpClient([PYTHON, "-m", "statspai.agent.mcp_server"], cwd=ROOT, env=os.environ.copy())
    log = {"meta": {"server": "statspai.agent.mcp_server", "started": time.strftime("%Y-%m-%d %H:%M:%S")}, "exchanges": []}
    try:
        log["initialize"] = client.initialize()
        ld = call(client, log, "load_data('card_1995')", "load_data", {"dataset": "card_1995"})
        d_id = ld["data_id"]
        fit = call(client, log, "ivreg(..., as_handle=true)", "ivreg", {"formula": FORMULA, "data_id": d_id, "as_handle": True})
        rid = fit["result_id"]
        log["result_id"] = rid
        call(client, log, f"audit_result({rid})", "audit_result", {"result_id": rid})
        call(
            client,
            log,
            "call_function anderson_rubin_test",
            "call_function",
            {"function": "anderson_rubin_test", "data_id": d_id, "arguments": {"y": "lwage", "endog": "educ", "instruments": ["nearc4"], "exog": EXOG}},
        )
        call(
            client,
            log,
            "call_function anderson_rubin_ci",
            "call_function",
            {"function": "anderson_rubin_ci", "data_id": d_id, "arguments": {"y": "lwage", "endog": "educ", "instruments": ["nearc4"], "exog": EXOG}},
        )
    finally:
        client.close()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("written", OUT)


if __name__ == "__main__":
    main()
