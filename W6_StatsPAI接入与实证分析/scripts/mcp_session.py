"""Minimal stdio MCP client used to generate reproducible lab transcripts.

Usage:
    python mcp_session.py <spec.json> <out.json>

spec.json:
{
  "command": ["python.exe", "-m", "statspai.agent.mcp_server"],
  "calls": [
    {"method": "tools/list", "params": {}},
    {"method": "tools/call", "params": {"name": "load_data", "arguments": {...}}}
  ]
}
"""
import json
import os
import subprocess
import sys
import threading
import queue
import time


class McpClient:
    def __init__(self, command, cwd=None, env=None):
        self.proc = subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        self._q = queue.Queue()
        self.stderr_lines = []
        threading.Thread(target=self._reader, daemon=True).start()
        threading.Thread(target=self._err_reader, daemon=True).start()
        self._id = 0

    def _reader(self):
        for line in self.proc.stdout:
            line = line.strip()
            if line:
                self._q.put(line)
        self._q.put(None)

    def _err_reader(self):
        for line in self.proc.stderr:
            self.stderr_lines.append(line.rstrip())

    def send(self, obj):
        self.proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.send(msg)

    def request(self, method, params=None, timeout=300):
        self._id += 1
        rid = self._id
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        self.send(msg)
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                line = self._q.get(timeout=max(0.05, deadline - time.time()))
            except queue.Empty:
                break
            if line is None:
                raise RuntimeError("server closed stdout; stderr: " + "\n".join(self.stderr_lines[-20:]))
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("id") == rid:
                return obj
        raise TimeoutError(f"timeout waiting for response to {method}")

    def initialize(self):
        resp = self.request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "statspai-lab", "version": "1.0"},
            },
        )
        self.notify("notifications/initialized")
        return resp

    def close(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=10)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


def main():
    spec_path, out_path = sys.argv[1], sys.argv[2]
    with open(spec_path, encoding="utf-8-sig") as f:
        spec = json.load(f)
    log = {"initialize": None, "exchanges": [], "stderr_tail": []}
    client = McpClient(spec["command"], cwd=spec.get("cwd"), env=os.environ.copy())
    try:
        log["initialize"] = client.initialize()
        for i, call in enumerate(spec["calls"], 1):
            t0 = time.time()
            resp = client.request(call["method"], call.get("params"))
            log["exchanges"].append(
                {
                    "seq": i,
                    "label": call.get("label", ""),
                    "request": {"method": call["method"], "params": call.get("params")},
                    "response": resp,
                    "elapsed_s": round(time.time() - t0, 2),
                }
            )
            print(f"[{i}] {call.get('label', call['method'])} ok in {log['exchanges'][-1]['elapsed_s']}s", flush=True)
    finally:
        client.close()
        log["stderr_tail"] = client.stderr_lines[-40:]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("written", out_path)


if __name__ == "__main__":
    main()
