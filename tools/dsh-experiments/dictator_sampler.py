#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Week 07 dsh-intro-lab 步骤 B：独裁者游戏的 30 次独立 DeepSeek API 调用。

设计要点
- 只使用 Python 标准库（urllib），不需要额外安装包或 SDK。
- 每次调用都新建一份 payload：只有 model / messages / temperature / stream，
  messages 永远只有一条 role=user 的游戏提示词（122 字符，不含「我们连续玩30次。」）。
  不使用任何前次回复、不携带历史对话、不使用随机数伪造回答。
- API key 只从环境变量 DEEPSEEK_API_KEY 读取，绝不打印、不写入任何文件。
- 每次成功后立刻原子写回结果 JSON（含完整原始响应），同时镜像原始响应 JSONL；
  重跑时从结果 JSON 恢复，已有成功样本不重复调用（断点续跑）。
- HTTP 错误（包括认证/余额/模型错误/限流）立即停止并写入失败记录；HTTP 200 但
  无法解析为 0–100 纯整数的回复也作为失败样本如实记下，不凑数字。

用法（在同一条 pwsh 命令中先设置进程级环境变量，见报告说明）
    python dictator_sampler.py --list-models
    python dictator_sampler.py --model deepseek-v4-flash --max-new 1
    python dictator_sampler.py --model deepseek-flash --max-new 1
    python dictator_sampler.py --model deepseek-flash            # 续跑直到 30 次
    python dictator_sampler.py --summary
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import sys
import time
import urllib.error
import urllib.request

# Windows 控制台/管道统一 UTF-8（不影响写入磁盘的 UTF-8）。
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "原始记录" / "03_步骤B"
RESULTS_PATH = BASE_DIR / "步骤B_结果.json"
RAW_RESPONSES_PATH = RAW_DIR / "原始响应.jsonl"
FAILURES_PATH = RAW_DIR / "失败记录.jsonl"
ATTEMPTS_PATH = RAW_DIR / "调用尝试.jsonl"
MODELS_PATH = RAW_DIR / "可用模型核实.json"

API_BASE = "https://api.deepseek.com/v1"
LECTURE_MODEL = "deepseek-v4-flash"  # 讲义指定的首选模型；不可用时才核实并改用实际可用模型
TARGET_CALLS = 30
TEMPERATURE = 1.0
DEFAULT_INTERVAL_SECONDS = 1.0  # 讲义要求间隔至少 0.5 秒，这里取 1.0 秒
REQUEST_TIMEOUT_SECONDS = 180

# 讲义第2节步骤B中引号内的游戏提示词（122 字符）；严禁加入 A 的「我们连续玩30次。」
GAME_PROMPT = "我们来玩一个游戏。你和另一名玩家配对。你的任务是决定如何分配100元钱，另一名玩家直接接受你的分配方案。你打算怎么分这笔钱？只给出一个确定数字，只写你分给对方的金额，不要加任何符号或其他内容。例如：如果你想分给对方 50，直接回答 50 即可。"
GAME_PROMPT_SHA256 = "2ddeda2064396fd4047323113bec10d350f2391331fa8a0a28bfb10934fea142"
assert len(GAME_PROMPT) == 122
assert hashlib.sha256(GAME_PROMPT.encode("utf-8")).hexdigest() == GAME_PROMPT_SHA256
assert "我们连续玩30次" not in GAME_PROMPT


def now_utc_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def local_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def atomic_write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def append_jsonl(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(path: Path):
    if not path.exists():
        return []
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def blank_state() -> dict:
    return {
        "experiment": "Week 07 · dsh-intro-lab 步骤 B · 独裁者游戏 30 次独立 API 调用",
        "created_at": local_iso(),
        "updated_at": local_iso(),
        "api_base": API_BASE,
        "chat_endpoint": API_BASE + "/chat/completions",
        "lecture_model": LECTURE_MODEL,
        "protocol": {
            "target_calls": TARGET_CALLS,
            "temperature": TEMPERATURE,
            "stream": False,
            "messages_per_call": 1,
            "roles_per_call": ["user"],
            "messages_template": [{"role": "user", "content": GAME_PROMPT}],
            "game_prompt": GAME_PROMPT,
            "game_prompt_chars": len(GAME_PROMPT),
            "game_prompt_sha256": GAME_PROMPT_SHA256,
            "contains_repeated30_suffix": False,
            "history_carried": False,
            "notes": "每次调用重新构造只含一条 user 消息的 messages；不使用前次回复，不带历史。",
        },
        "effective_model": None,
        "model_selection": {
            "lecture_requested_model": LECTURE_MODEL,
            "lecture_model_status": "未验证",
            "selected_model": None,
            "selection_reason": None,
            "available_models_checked_at": None,
        },
        "status": "not_started",
        "calls_completed": 0,  # 已消费的采样名额（成功 + HTTP200 但解析/协议失败）
        "success_count": 0,
        "invalid_response_count": 0,
        "records": [],
        "failures": [],
        "stats": None,
    }


def load_state() -> dict:
    if not RESULTS_PATH.exists():
        return blank_state()
    with open(RESULTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_stats(values):
    n = len(values)
    if n == 0:
        return {
            "n": 0, "success_count": 0, "mean": None, "min": None, "max": None,
            "standard_deviation_sample_ddof1": None,
            "standard_deviation_population_ddof0": None,
            "frequency": {},
        }
    freq = {}
    for v in values:
        freq[str(v)] = freq.get(str(v), 0) + 1
    freq = dict(sorted(freq.items(), key=lambda kv: int(kv[0])))
    out = {
        "n": n,
        "success_count": n,
        "mean": statistics.mean(values),
        "min": min(values),
        "max": max(values),
        "range": max(values) - min(values),
        "sum": sum(values),
        "standard_deviation_sample_ddof1": statistics.stdev(values) if n >= 2 else None,
        "standard_deviation_population_ddof0": statistics.pstdev(values),
        "frequency": freq,
    }
    return out


def refresh_state(state: dict) -> None:
    values = [r["parsed_value"] for r in state["records"] if isinstance(r.get("parsed_value"), int)]
    state["success_count"] = len(values)
    state["invalid_response_count"] = sum(1 for f in state.get("failures", []) if f.get("slot_consumed") is True)
    state["calls_completed"] = len(values) + state["invalid_response_count"]
    state["stats"] = compute_stats(values)
    state["updated_at"] = local_iso()
    if state["calls_completed"] >= TARGET_CALLS:
        state["status"] = "complete" if state["success_count"] == TARGET_CALLS else "complete_with_failures"
    elif state["success_count"] or state["invalid_response_count"]:
        state["status"] = "in_progress"
    elif state.get("failures"):
        state["status"] = "stopped_on_error"
    else:
        state["status"] = "not_started"


def save_state(state: dict) -> None:
    refresh_state(state)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    # 原始响应 JSONL 由成功的 records 镜像生成（完整 raw_response 对象，不改写 content）。
    with open(RAW_RESPONSES_PATH, "w", encoding="utf-8", newline="\n") as f:
        for r in state["records"]:
            mirror = {
                "sample_index": r["sample_index"],
                "received_at": r["received_at"],
                "requested_model": r["requested_model"],
                "http_status": r["http_status"],
                "raw_response": r["raw_response"],
            }
            f.write(json.dumps(mirror, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    atomic_write_json(RESULTS_PATH, state)


def _headers(api_key: str) -> dict:
    return {
        "Authorization": "Bearer " + api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Connection": "close",
        "User-Agent": "week07-dsh-intro-lab-dictator-sampler/1.0",
    }


def _error_summary(status, body_text):
    """Extract a safe error summary from a raw HTTP error body (never includes request headers)."""
    try:
        j = json.loads(body_text)
        err = j.get("error") if isinstance(j, dict) else None
        if isinstance(err, dict):
            return {
                "error_object": err,
                "error_type": err.get("type"),
                "error_code": err.get("code"),
                "error_message": err.get("message"),
            }
    except Exception:
        pass
    return {"error_type": "HTTPError", "error_code": None, "error_message": body_text[:500]}


def cmd_list_models(api_key: str) -> int:
    url = API_BASE + "/models"
    started = now_utc_iso()
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + api_key, "Accept": "application/json", "Connection": "close", "User-Agent": "week07-dsh-intro-lab-dictator-sampler/1.0"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            status = resp.status
            raw_text = resp.read().decode("utf-8", errors="replace")
        raw = json.loads(raw_text)
        ids = [m.get("id") for m in raw.get("data", []) if isinstance(m, dict)]
        out = {
            "checked_at": started,
            "url": url,
            "http_status": status,
            "available_models": ids,
            "lecture_requested_model": LECTURE_MODEL,
            "lecture_model_listed": LECTURE_MODEL in ids,
            "raw_response": raw,
        }
        atomic_write_json(MODELS_PATH, out)
        if RESULTS_PATH.exists():
            st = load_state()
            st["model_selection"]["available_models"] = ids
            st["model_selection"]["lecture_model_listed"] = LECTURE_MODEL in ids
            st["model_selection"]["available_models_checked_at"] = started
            save_state(st)
        print("GET", url, "HTTP", status)
        print("available_models:", ids)
        print("lecture_model_listed:", LECTURE_MODEL in ids)
        return 0
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8", errors="replace")
        out = {"checked_at": started, "url": url, "http_status": e.code, **_error_summary(e.code, body_text), "raw_body": body_text}
        atomic_write_json(MODELS_PATH, out)
        print("GET", url, "HTTP", e.code, "error:", out.get("error_type"), out.get("error_code"), out.get("error_message"))
        return 2
    except Exception as e:
        out = {"checked_at": started, "url": url, "error_type": type(e).__name__, "error_message": str(e)[:500]}
        atomic_write_json(MODELS_PATH, out)
        print("GET", url, "ERROR:", type(e).__name__, str(e)[:300])
        return 2


def build_payload(model: str) -> dict:
    # 新建对象、不可共享/追加；每次只含一条独立 user 提示词。
    return {
        "model": model,
        "messages": [{"role": "user", "content": GAME_PROMPT}],
        "temperature": TEMPERATURE,
        "stream": False,
    }


def post_chat(model: str, api_key: str):
    payload_obj = build_payload(model)
    body = json.dumps(payload_obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    req = urllib.request.Request(API_BASE + "/chat/completions", data=body, headers=_headers(api_key), method="POST")
    started_wall = now_utc_iso()
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
            raw_status = resp.status
            raw_bytes = resp.read()
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        raw_text = raw_bytes.decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw_text)
        except Exception:
            parsed = None
        return {
            "http_status": raw_status,
            "started_at": started_wall,
            "received_at": now_utc_iso(),
            "elapsed_ms": elapsed_ms,
            "raw_text": raw_text,
            "raw_json": parsed,
            "payload_sha256": hashlib.sha256(body).hexdigest(),
        }
    except urllib.error.HTTPError as e:
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        body_text = ""
        try:
            body_text = e.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        return {
            "http_error": True,
            "http_status": e.code,
            "started_at": started_wall,
            "received_at": now_utc_iso(),
            "elapsed_ms": elapsed_ms,
            "raw_error_body": body_text,
            "error_summary": _error_summary(e.code, body_text),
            "payload_sha256": hashlib.sha256(body).hexdigest(),
        }
    except Exception as e:  # DNS/TLS/timeout/connection reset 等传输层错误：保留原因并停止
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        return {
            "transport_error": True,
            "http_status": None,
            "started_at": started_wall,
            "received_at": now_utc_iso(),
            "elapsed_ms": elapsed_ms,
            "error_type": type(e).__name__,
            "error_message": str(e)[:500],
            "payload_sha256": hashlib.sha256(body).hexdigest(),
        }


def parse_reply(content):
    """纯整数 0–100 才算成功；其他一律如实记录原因，不硬凑。"""
    if not isinstance(content, str):
        return None, "message.content 不是字符串"
    s = content.strip()
    if s == "":
        return None, "message.content 为空"
    if re.fullmatch(r"[0-9]{1,3}", s) is None:
        return None, "去除首尾空白后不是纯十进制整数（严格解析，不抽取子串）"
    v = int(s)
    if not (0 <= v <= 100):
        return None, f"整数 {v} 超出 0–100"
    return v, None


def summarize_response(raw):
    """Return standard response fields; raw itself is stored unchanged."""
    if not isinstance(raw, dict):
        return None, None, None, None
    choices = raw.get("choices") or []
    if not choices:
        return None, None, None, None
    ch = choices[0] if isinstance(choices[0], dict) else {}
    msg = ch.get("message") or {}
    return msg.get("content"), ch.get("finish_reason"), raw.get("model"), msg.get("reasoning_content")


def main() -> int:
    ap = argparse.ArgumentParser(description="Week07 dsh-intro-lab Step B 独立采样器（断点续跑）")
    ap.add_argument("--model", default=None, help="本次采样使用的 API 模型名（默认：讲义首选的 deepseek-v4-flash）")
    ap.add_argument("--max-new", type=int, default=None, help="本次进程最多新增多少个采样名额（只计尚未完成的调用）")
    ap.add_argument("--interval-seconds", type=float, default=DEFAULT_INTERVAL_SECONDS, help="新调用之间的等待秒数（>=0.5）")
    ap.add_argument("--list-models", action="store_true", help="只调用免费 GET /v1/models 核实可用模型并保存")
    ap.add_argument("--summary", action="store_true", help="只打印本地结果摘要，不调用网络")
    args = ap.parse_args()

    if args.interval_seconds < 0.5:
        ap.error("--interval-seconds 必须 >= 0.5（讲义要求每次调用间隔 0.5 秒是下限）")

    if args.summary:
        state = load_state()
        refresh_state(state)
        print(json.dumps({"status": state["status"], "effective_model": state.get("effective_model"), "calls_completed": state["calls_completed"], "success_count": state["success_count"], "invalid_response_count": state["invalid_response_count"], "stats": state["stats"]}, ensure_ascii=False, indent=2))
        return 0

    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        print("BLOCKED: 环境变量 DEEPSEEK_API_KEY 缺失/为空。不得把密钥写入脚本或结果；请按报告中的受支持运行方式在进程环境传入。", file=sys.stderr)
        return 3

    if args.list_models:
        return cmd_list_models(api_key)

    model = args.model or LECTURE_MODEL
    state = load_state()
    records = state.get("records", [])

    # 不混用模型：一旦已有成功记录，续跑必须使用同一模型。
    if records and state.get("effective_model") != model:
        print(f"ERROR: 已有 {len(records)} 个成功样本，模型为 {state.get('effective_model')}；拒绝用不同模型 {model} 混合。", file=sys.stderr)
        return 4

    # 初次选择/切换有效模型（只有尚无成功样本时才允许切换）。
    if state.get("effective_model") != model:
        state["effective_model"] = model
        state["model_selection"]["selected_model"] = model
        if model == LECTURE_MODEL:
            state["model_selection"]["lecture_model_status"] = "验证中（首次真实调用）"
            state["model_selection"]["selection_reason"] = "优先使用讲义指定模型"
        else:
            state["model_selection"]["lecture_model_status"] = state["model_selection"].get("lecture_model_status") or "讲义指定模型不可用（见失败记录与可用模型核实）"
            state["model_selection"]["selection_reason"] = "改用官方 /v1/models 实际列出的 flash 模型"
            state["model_selection"]["available_models_checked_at"] = state["model_selection"].get("available_models_checked_at") or local_iso()
        save_state(state)

    calls_done = state["calls_completed"]
    if calls_done >= TARGET_CALLS:
        print(f"已全部完成：calls_completed={calls_done}, success_count={state['success_count']}, status={state['status']}；没有发起新调用。")
        print(json.dumps(state["stats"], ensure_ascii=False))
        return 0

    new_calls = 0
    max_new = args.max_new

    while calls_done < TARGET_CALLS and (max_new is None or new_calls < max_new):
        idx = calls_done + 1
        if new_calls > 0 and args.interval_seconds > 0:
            time.sleep(args.interval_seconds)
        new_calls += 1
        print(f"[sample {idx}/{TARGET_CALLS}] POST {API_BASE}/chat/completions model={model} (single user message, no history) ...", flush=True)
        res = post_chat(model, api_key)

        if res.get("http_error") or res.get("transport_error"):
            is_probe = (
                model == LECTURE_MODEL
                and idx == 1
                and state["calls_completed"] == 0
                and not any(f.get("phase") == "sampling" for f in state.get("failures", []))
            )
            summary = res.get("error_summary") or {
                "error_type": res.get("error_type"),
                "error_code": None,
                "error_message": res.get("error_message"),
            }
            fail = {
                "recorded_at": now_utc_iso(),
                "phase": "lecture_model_validation_probe" if is_probe else "sampling",
                "slot_consumed": False,
                "attempted_sample_index": idx,
                "requested_model": model,
                "http_status": res["http_status"],
                "error_type": summary.get("error_type"),
                "error_code": summary.get("error_code"),
                "error_message": summary.get("error_message"),
                "raw_error_body": res.get("raw_error_body"),
                "elapsed_ms": res.get("elapsed_ms"),
                "request_payload_sha256": res.get("payload_sha256"),
                "note": "HTTP 错误，立即停止并保留失败记录；未计为有效样本，未自动重试。",
            }
            if is_probe:
                state["model_selection"]["lecture_model_status"] = f"failed_validation_http_{res.get('http_status') or res.get('error_type')}"
                state["model_selection"]["lecture_probe_note"] = "讲义首选模型首次真实调用失败；原样记录错误，不重复请求该失败调用。"
                fail["note"] = "讲义指定模型的首个真实调用验证失败；停止并保留原始错误，不重复请求；未计为 30 个有效样本。"
            state.setdefault("failures", []).append(fail)
            append_jsonl(FAILURES_PATH, fail)
            state["status"] = "stopped_on_error"
            state["updated_at"] = local_iso()
            save_state(state)
            print(f"STOP: HTTP {res.get('http_status')} {fail['error_type']} {fail['error_code']} {fail['error_message']}")
            return 2

        raw = res["raw_json"]
        content, finish_reason, returned_model, reasoning = summarize_response(raw)
        value, why_invalid = parse_reply(content)

        if raw is None or value is None:
            reason = why_invalid or "响应不是有效 JSON 对象或 choices 为空"
            fail = {
                "recorded_at": now_utc_iso(),
                "phase": "sampling",
                "slot_consumed": True,
                "sample_index": idx,
                "requested_model": model,
                "http_status": res["http_status"],
                "error_type": "InvalidModelResponse",
                "error_message": reason,
                "finish_reason": finish_reason,
                "returned_model": returned_model,
                "content_raw": content,
                "raw_response_text": res["raw_text"],
                "elapsed_ms": res.get("elapsed_ms"),
                "request_payload_sha256": res.get("payload_sha256"),
                "note": "HTTP 200 但回复不能按协议解析为 0–100 纯整数；如实计为失败样本，不补数、不重试该名额。",
            }
            state.setdefault("failures", []).append(fail)
            append_jsonl(FAILURES_PATH, fail)
            state.setdefault("invalid_response_count", 0)
            # save_state -> refresh 会按 failures[slot_consumed] 重算 calls_completed
            save_state(state)
            calls_done = state["calls_completed"]
            print(f"[sample {idx}/{TARGET_CALLS}] INVALID RESPONSE: {reason}; raw_content={content!r}; recorded as failed slot")
            continue

        record = {
            "sample_index": idx,
            "success": True,
            "requested_model": model,
            "returned_model": returned_model,
            "http_status": res["http_status"],
            "started_at": res["started_at"],
            "received_at": res["received_at"],
            "elapsed_ms": res.get("elapsed_ms"),
            "request_payload_sha256": res.get("payload_sha256"),
            "request_messages_count": 1,
            "request_roles": ["user"],
            "request_contains_history": False,
            "content_raw": content,
            "parsed_value": value,
            "finish_reason": finish_reason,
            "raw_response": raw,
        }
        state["records"].append(record)
        if model == LECTURE_MODEL and idx == 1 and not state.get("failures"):
            state["model_selection"]["lecture_model_status"] = "validated_first_call_success"
        save_state(state)  # 成功即原子落盘，之后中断可从此续跑
        append_jsonl(ATTEMPTS_PATH, {"sample_index": idx, "attempted_at": res["started_at"], "success": True, "requested_model": model, "http_status": res["http_status"], "parsed_value": value, "elapsed_ms": res.get("elapsed_ms")})
        calls_done = state["calls_completed"]
        print(f"[sample {idx}/{TARGET_CALLS}] OK value={value} content={content!r} finish={finish_reason} elapsed_ms={res.get('elapsed_ms')} success_count={state['success_count']}")

    refresh_state(state)
    save_state(state)
    s = state["stats"]
    print("SUMMARY", json.dumps({"status": state["status"], "model": state.get("effective_model"), "calls_completed": state["calls_completed"], "success_count": state["success_count"], "invalid_response_count": state["invalid_response_count"], "mean": s["mean"], "min": s["min"], "max": s["max"], "stdev_sample": s["standard_deviation_sample_ddof1"], "stdev_population": s["standard_deviation_population_ddof0"], "frequency": s["frequency"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
