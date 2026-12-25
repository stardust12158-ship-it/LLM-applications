"""Personal-data entry point over StatsPAI MCP (path B).

Two of the lab's three entry routes are exercised:
  1) from_stata: translate the student's own Stata commands (W5 research
     design: energy-transition policy mix -> firm energy innovation, panel FE).
  2) detect_design + recommend: auto-detect the design and rank estimators
     on a SMALL SIMULATED firm panel that stands in for the real data.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcp_session import McpClient  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYTHON = os.path.abspath(os.path.join(ROOT, "..", ".venv-statspai", "Scripts", "python.exe"))
DATA_PATH = os.path.join(ROOT, "data", "sim_energy_firms.csv")
OUT = os.path.join(ROOT, "mcp", "04-personal.json")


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
    log = {"meta": {"server": "statspai.agent.mcp_server", "started": time.strftime("%Y-%m-%d %H:%M:%S"), "data": DATA_PATH}, "exchanges": []}
    try:
        log["initialize"] = client.initialize()

        call(client, log, "from_stata reghdfe (panel FE)", "from_stata", {"command": "reghdfe ln_energy_patent policy_mix size age roa lev, absorb(firm_id year) cluster(firm_id)"})
        call(client, log, "from_stata ivreg2 (IV)", "from_stata", {"command": "ivreg2 ln_energy_patent size age roa lev (policy_mix = iv_instrument), cluster(firm_id)"})
        call(client, log, "from_stata csdid (staggered DID)", "from_stata", {"command": "csdid ln_energy_patent size age roa lev, ivar(firm_id) time(year) gvar(first_treat)"})

        ld = call(client, log, "load_data(sim_energy_firms.csv)", "load_data", {"data_path": DATA_PATH})
        d_id = ld["data_id"]
        call(client, log, "detect_design", "detect_design", {"data_id": d_id, "id_col_hint": "firm_id", "time_col_hint": "year"})
        call(
            client,
            log,
            "recommend(panel, policy_mix -> ln_energy_patent)",
            "recommend",
            {
                "data_id": d_id,
                "y": "ln_energy_patent",
                "treatment": "policy_mix",
                "id": "firm_id",
                "time": "year",
                "covariates": ["size", "age", "roa", "lev"],
            },
        )
    finally:
        client.close()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("written", OUT)


if __name__ == "__main__":
    main()
