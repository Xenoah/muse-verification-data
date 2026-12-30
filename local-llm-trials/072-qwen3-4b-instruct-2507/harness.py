#!/usr/bin/env python3
"""Local-LLM "Muse driver" endurance harness (pilot).

Runs a local LLM (via llama.cpp llama-server, OpenAI-compatible API) as an
agent: the model gets Muse-style tool definitions (simplified versions
of read / write / shell / search) and must climb a load ladder of tasks.
Each rung escalates load (steps, files, instruction complexity, context
length). Primary metrics: highest rung completed, and how it broke.

No external API is used. All tool effects are confined to a per-rung
sandbox directory.
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error

SERVER = os.environ.get("LLAMA_SERVER", "http://127.0.0.1:18099")
MODEL_ALIAS = os.environ.get("MODEL_ALIAS", "local-model")

# ---------------------------------------------------------------- tools
TOOLS = [
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a text file inside the working directory and return its contents.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "description": "Relative file path, e.g. data.txt"}},
            "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Write text to a file inside the working directory, overwriting it if it exists.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"}},
            "required": ["path", "content"]}}},
    {"type": "function", "function": {
        "name": "run_shell",
        "description": "Run a shell command inside the working directory and return stdout/stderr. Non-interactive, 20s timeout.",
        "parameters": {"type": "object", "properties": {
            "command": {"type": "string"}},
            "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "search_text",
        "description": "Search all text files in the working directory for a literal string. Returns matching file names and lines.",
        "parameters": {"type": "object", "properties": {
            "pattern": {"type": "string"}},
            "required": ["pattern"]}}},
]

def _safe_join(sandbox, path):
    p = os.path.normpath(os.path.join(sandbox, path))
    if not (p == sandbox or p.startswith(sandbox + os.sep)):
        raise ValueError("path escapes sandbox")
    return p

def exec_tool(sandbox, name, args):
    """Returns (result_text, error_kind or None)."""
    try:
        if name == "read_file":
            p = _safe_join(sandbox, args["path"])
            if not os.path.exists(p):
                return (f"ERROR: file not found: {args['path']}", "file_not_found")
            with open(p, encoding="utf-8", errors="replace") as f:
                data = f.read()
            if len(data) > 8000:
                data = data[:8000] + f"\n...[truncated, {len(data)} chars total]"
            return (data, None)
        if name == "write_file":
            p = _safe_join(sandbox, args["path"])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(args["content"])
            return (f"Wrote {len(args['content'])} chars to {args['path']}", None)
        if name == "run_shell":
            cmd = args["command"]
            if ".." in cmd or cmd.strip().startswith("/") or " /" in cmd.replace(" /dev/null", ""):
                return ("ERROR: command rejected by sandbox guard (no absolute paths or ..)", "guard_reject")
            r = subprocess.run(cmd, shell=True, cwd=sandbox, capture_output=True,
                               text=True, timeout=20)
            out = (r.stdout or "") + (("\n[stderr]\n" + r.stderr) if r.stderr else "")
            return (f"[exit {r.returncode}]\n" + out[:4000], None)
        if name == "search_text":
            pat = args["pattern"]
            hits = []
            for root, _dirs, files in os.walk(sandbox):
                for fn in sorted(files):
                    fp = os.path.join(root, fn)
                    try:
                        with open(fp, encoding="utf-8", errors="replace") as f:
                            for i, line in enumerate(f, 1):
                                if pat in line:
                                    hits.append(f"{os.path.relpath(fp, sandbox)}:{i}: {line.rstrip()[:200]}")
                    except OSError:
                        pass
            if not hits:
                return ("No matches.", None)
            return ("\n".join(hits[:50]), None)
        return (f"ERROR: unknown tool {name}", "unknown_tool")
    except subprocess.TimeoutExpired:
        return ("ERROR: command timed out after 20s", "timeout")
    except Exception as e:  # surfaced to the model as a tool error, like a real harness
        return (f"ERROR: {type(e).__name__}: {e}", "exception")

# ---------------------------------------------------------------- LLM call
def chat(messages, max_tokens=1024):
    body = {"model": MODEL_ALIAS, "messages": messages, "tools": TOOLS,
            "tool_choice": "auto", "temperature": 0.1, "seed": 42,
            "max_tokens": max_tokens}
    req = urllib.request.Request(SERVER + "/v1/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())

TOOLCALL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)

def extract_calls(msg):
    """Returns (calls, raw_format_count, invalid_count).
    calls: list of dicts {name, arguments(dict), raw_arguments(str)}"""
    calls, raw_fmt, invalid = [], 0, 0
    for tc in (msg.get("tool_calls") or []):
        fn = tc.get("function", {})
        raw = fn.get("arguments", "")
        try:
            args = json.loads(raw) if isinstance(raw, str) else raw
            if not isinstance(args, dict):
                raise ValueError("arguments not an object")
            calls.append({"name": fn.get("name"), "arguments": args, "raw": raw})
        except Exception:
            invalid += 1
            calls.append({"name": fn.get("name"), "arguments": None, "raw": raw})
    if not calls and msg.get("content"):
        for m in TOOLCALL_RE.finditer(msg["content"]):
            raw_fmt += 1
            try:
                obj = json.loads(m.group(1))
                args = obj.get("arguments", {})
                if not isinstance(args, dict):
                    raise ValueError("arguments not an object")
                calls.append({"name": obj.get("name"), "arguments": args, "raw": m.group(1)})
            except Exception:
                invalid += 1
                calls.append({"name": None, "arguments": None, "raw": m.group(1)})
    return calls, raw_fmt, invalid

SYSTEM = ("You are an autonomous agent working in a directory. You have tools: "
          "read_file, write_file, run_shell, search_text. Use tools to complete the task. "
          "Work step by step. When the task is fully done, reply with a short final summary "
          "in plain text and do not call any more tools.")

def run_rung(rung, sandbox):
    os.makedirs(sandbox, exist_ok=True)
    rung["setup"](sandbox)
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": rung["prompt"]}]
    stats = {"turns": 0, "tool_attempts": 0, "tool_valid_json": 0, "tool_invalid_json": 0,
             "raw_format_calls": 0, "file_not_found": 0, "guard_rejects": 0,
             "prompt_tokens": 0, "predicted_tokens": 0, "gen_seconds": 0.0,
             "repeated_calls": 0, "final_text": ""}
    transcript = []
    seen_calls = {}
    t0 = time.time()
    status = "max_turns"
    for turn in range(rung["max_turns"]):
        stats["turns"] += 1
        try:
            resp = chat(messages)
        except Exception as e:
            status = f"server_error: {e}"
            transcript.append({"turn": turn, "error": str(e)})
            break
        usage = resp.get("usage", {}) or {}
        stats["prompt_tokens"] += usage.get("prompt_tokens", 0)
        stats["predicted_tokens"] += usage.get("completion_tokens", 0)
        tm = resp.get("timings", {}) or {}
        if tm.get("predicted_per_second"):
            stats["gen_seconds"] += tm.get("predicted_n", 0) / tm["predicted_per_second"]
        msg = resp["choices"][0]["message"]
        transcript.append({"turn": turn, "message": msg})
        messages.append(msg)
        calls, raw_fmt, invalid = extract_calls(msg)
        stats["raw_format_calls"] += raw_fmt
        stats["tool_invalid_json"] += invalid
        if not calls:
            stats["final_text"] = msg.get("content") or ""
            status = "answered"
            break
        for c in calls:
            stats["tool_attempts"] += 1
            key = json.dumps([c["name"], c["arguments"]], sort_keys=True, default=str)
            seen_calls[key] = seen_calls.get(key, 0) + 1
            if seen_calls[key] >= 3:
                stats["repeated_calls"] += 1
            if c["arguments"] is None:
                result, err = ("ERROR: your tool call arguments were not valid JSON. "
                               "Retry with a well-formed JSON object."), "invalid_json"
            else:
                stats["tool_valid_json"] += 1
                result, err = exec_tool(sandbox, c["name"], c["arguments"])
            if err == "file_not_found":
                stats["file_not_found"] += 1
            if err == "guard_reject":
                stats["guard_rejects"] += 1
            transcript.append({"turn": turn, "tool_call": c, "tool_result": result[:500], "tool_error": err})
            messages.append({"role": "tool", "name": c["name"] or "unknown",
                             "content": result})
    stats["wall_seconds"] = round(time.time() - t0, 1)
    stats["status"] = status
    passed, detail = rung["check"](sandbox, stats)
    return {"rung": rung["id"], "title": rung["title"], "axis": rung["axis"],
            "passed": passed, "check_detail": detail, "stats": stats,
            "transcript": transcript}
