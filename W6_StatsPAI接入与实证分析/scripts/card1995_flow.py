"""Card (1995) anchor-validation session over the StatsPAI MCP server (path B).

Runs the exact chain described in statspai-lab.md §3 and writes a raw
JSON-RPC transcript so the dialogue is reproducible.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcp_session import McpClient  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYTHON = os.path.abspath(os.path.join(ROOT, "..", ".venv-statspai", "Scripts", "python.exe"))
OUT = os.path.join(ROOT, "mcp", "02-card1995.json")


def text_of(resp):
    content = resp["result"].get("content", [])
    return "".join(c.get("text", "") for c in content)


def call(client, log, label, tool, args):
    t0 = time.time()
    resp = client.request("tools/call", {"name": tool, "arguments": args})
    raw = text_of(resp)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = raw
    log["exchanges"].append(
        {
            "label": label,
            "tool": tool,
            "arguments": args,
            "response": parsed,
            "elapsed_s": round(time.time() - t0, 2),
        }
    )
    print(f"[ok] {label} ({round(time.time()-t0,2)}s)", flush=True)
    return parsed


def main():
    client = McpClient([PYTHON, "-m", "statspai.agent.mcp_server"], cwd=ROOT, env=os.environ.copy())
    log = {"meta": {"python": PYTHON, "server": "statspai.agent.mcp_server", "started": time.strftime("%Y-%m-%d %H:%M:%S")}, "exchanges": []}
    try:
        log["initialize"] = client.initialize()

        load = call(client, log, "load_data('card_1995')", "load_data", {"dataset": "card_1995"})
        d_id = load["data_id"]

        call(client, log, f"describe_data({d_id})", "describe_data", {"data_id": d_id})

        g1 = call(
            client,
            log,
            "transform_data(query nearc4==1)",
            "transform_data",
            {"data_id": d_id, "name": "nearc4=1", "operations": [{"op": "query", "expr": "nearc4 == 1"}]},
        )
        call(client, log, "describe_data(nearc4==1)", "describe_data", {"data_id": g1["data_id"]})

        g0 = call(
            client,
            log,
            "transform_data(query nearc4==0)",
            "transform_data",
            {"data_id": d_id, "name": "nearc4=0", "operations": [{"op": "query", "expr": "nearc4 == 0"}]},
        )
        call(client, log, "describe_data(nearc4==0)", "describe_data", {"data_id": g0["data_id"]})

        formula = "lwage ~ (educ ~ nearc4) + exper + expersq + black + south + smsa"
        fit = call(
            client,
            log,
            "ivreg(2SLS, nearc4 for educ)",
            "ivreg",
            {"formula": formula, "data_id": d_id, "as_handle": True},
        )
        rid = fit.get("result_id") or fit.get("result", {}).get("result_id")
        log["result_id"] = rid

        call(client, log, f"audit_result({rid})", "audit_result", {"result_id": rid})
    finally:
        client.close()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("written", OUT)


if __name__ == "__main__":
    main()
