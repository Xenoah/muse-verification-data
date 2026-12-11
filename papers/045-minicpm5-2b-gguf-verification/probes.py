#!/usr/bin/env python3
"""Behaviour probes for paper 045 via llama-server OpenAI API (own design).
Probes mirror the card's spot-check categories:
 P1 arithmetic (own GSM-style, answer 29 by construction)
 P2 is_prime code with edge cases
 P3 Chinese exactly-3-sentences about photosynthesis
 P4 tool calling: get_weather{city:Paris} + calculate{expr:237*419} (card's own examples)
 P5 quantize one-sentence (card quickstart example prompt)
"""
import json, subprocess, time, urllib.request, sys, os, signal

BIN = os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818/llama-server")
MODEL = os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-045/MiniCPM5-2B-Q4_K_M.gguf")
PORT = 18045

proc = subprocess.Popen([BIN, "-m", MODEL, "-c", "8192", "-t", "4", "--port", str(PORT),
                         "--reasoning-budget", "512"],
                        stdout=open("server.log", "w"), stderr=subprocess.STDOUT)
try:
    # wait for health
    for _ in range(120):
        time.sleep(2)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=3) as r:
                if r.status == 200:
                    break
        except Exception:
            continue
    else:
        print("SERVER FAILED TO START"); sys.exit(1)

    def chat(messages, tools=None, max_tokens=1024):
        body = {"messages": messages, "max_tokens": max_tokens, "temperature": 0.0, "seed": 42}
        if tools:
            body["tools"] = tools
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions",
                                     data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=900) as r:
            out = json.load(r)
        out["_elapsed_s"] = round(time.time() - t0, 2)
        return out

    results = {}

    results["P1_arithmetic"] = chat([{"role": "user", "content":
        "A baker makes 5 trays with 7 muffins on each tray. He then sells 6 muffins. How many muffins are left? Answer with the final number."}])

    results["P2_is_prime"] = chat([{"role": "user", "content":
        "Write a Python function is_prime(n) that returns True if n is prime and False otherwise. Handle edge cases such as n < 2 correctly. Output only the code."}])

    results["P3_chinese"] = chat([{"role": "user", "content":
        "请用中文写 exactly 3 sentences 介绍光合作用 (photosynthesis). Write exactly three sentences in Chinese about photosynthesis, no more, no less."}])

    tools = [
        {"type": "function", "function": {"name": "get_weather", "description": "Get current weather for a city",
            "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}},
        {"type": "function", "function": {"name": "calculate", "description": "Evaluate an arithmetic expression",
            "parameters": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]}}},
    ]
    results["P4_tools"] = chat([{"role": "user", "content":
        "What is the weather in Paris, and what is 237*419? Use the available tools."}], tools=tools)

    results["P5_quantize"] = chat([{"role": "user", "content":
        "Explain quantization in one sentence."}])

    with open("probes.json", "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    for k, v in results.items():
        ch = (v.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        print("=" * 20, k, "elapsed", v.get("_elapsed_s"), "finish", ch.get("finish_reason"))
        print("content:", (msg.get("content") or "")[:600])
        print("reasoning:", (msg.get("reasoning_content") or "")[:300])
        print("tool_calls:", json.dumps(msg.get("tool_calls"), ensure_ascii=False)[:600])
finally:
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
