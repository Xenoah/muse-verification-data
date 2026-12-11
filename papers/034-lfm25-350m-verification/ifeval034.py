import json, urllib.request, time, sys
N = 60
rows = [json.loads(l) for l in open("ifeval_input_data.jsonl")][:N]
out = open("ifeval-responses.jsonl", "w")
t0 = time.time()
for i, r in enumerate(rows):
    body = {"messages": [{"role": "user", "content": r["prompt"]}],
            "temperature": 0.1, "top_k": 50, "repeat_penalty": 1.05,
            "max_tokens": 1024, "stream": False}
    req = urllib.request.Request("http://127.0.0.1:18080/v1/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            d = json.load(resp)
        text = d["choices"][0]["message"]["content"]
        ntok = d.get("usage", {}).get("completion_tokens")
    except Exception as e:
        text = ""; ntok = None; print("ERR", r["key"], e, flush=True)
    out.write(json.dumps({"key": r["key"], "prompt": r["prompt"], "response": text,
                          "completion_tokens": ntok,
                          "instruction_id_list": r["instruction_id_list"],
                          "kwargs": r["kwargs"]}, ensure_ascii=False) + "\n")
    out.flush()
    print(i + 1, r["key"], ntok, f"{time.time()-t0:.0f}s", flush=True)
print("done", time.time() - t0)
