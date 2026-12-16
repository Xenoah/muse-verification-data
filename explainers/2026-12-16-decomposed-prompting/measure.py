#!/usr/bin/env python3
"""DecomP letter-concatenation directional replication.
Model: Qwen2.5-0.5B-Instruct (local, CPU, float32), greedy decoding.
Condition A: single rolled-out CoT prompt. Condition B: decomposed sub-task prompts.
"""
import json, re, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "~/workspace/goals/note-10-000/hidden_files/explainer-measurements/2026-12-15/model"

TESTS = [
    "Herbert Alexander Simon Parker",
    "Margaret Wilson Barbara Johnson",
    "Charles Darwin Alfred Wallace",
    "Florence Nightingale Clara Barton",
    "Thomas Edison Nikola Tesla Graham",
    "Marie Curie Pierre Curie Irene",
    "Albert Einstein Niels Bohr Werner Heisenberg",
    "Leonardo Vinci Michelangelo Buonarroti Raphael Sanzio",
    "William Shakespeare Charles Dickens Jane Austen Emily",
    "Isaac Newton Gottfried Leibniz Blaise Pascal Rene",
    "Alexander Graham Bell Thomas Watson Antonio Meucci Elisha",
    "Katherine Johnson Dorothy Vaughan Mary Jackson Christine Darden",
]
K = 3

def answer_of(s):
    return " ".join(w[K-1] for w in s.split())

COT_PROMPT = """Task: Take the letter at a given position of each word in a string and concatenate them using a space.

Q: Take the letters at position 1 of the words in "Jack Ryan Cole" and concatenate them using a space.
A: The words in "Jack Ryan Cole" are "Jack", "Ryan", and "Cole". The letter at position 1 of "Jack" is "J". The letter at position 1 of "Ryan" is "R". The letter at position 1 of "Cole" is "C". Concatenating "J", "R", "C" using a space leads to "J R C". So the answer is J R C.

Q: Take the letters at position 4 of the words in "Herbert Alexander Simon" and concatenate them using a space.
A: The words in "Herbert Alexander Simon" are "Herbert", "Alexander", and "Simon". The letters and their positions in "Herbert" are [(H, 1), (e, 2), (r, 3), (b, 4), (e, 5), (r, 6), (t, 7)]. The letter at position 4 of "Herbert" is "b". The letters and their positions in "Alexander" are [(A, 1), (l, 2), (e, 3), (x, 4), (a, 5), (n, 6), (d, 7), (e, 8), (r, 9)]. The letter at position 4 of "Alexander" is "x". The letters and their positions in "Simon" are [(S, 1), (i, 2), (m, 3), (o, 4), (n, 5)]. The letter at position 4 of "Simon" is "o". Concatenating "b", "x", "o" using a space leads to "b x o". So the answer is b x o.

Q: Take the last letter of the words in "Ada Lovelace Byron" and concatenate them using a space.
A: The words in "Ada Lovelace Byron" are "Ada", "Lovelace", and "Byron". The last letter of "Ada" is "a". The last letter of "Lovelace" is "e". The last letter of "Byron" is "n". Concatenating "a", "e", "n" using a space leads to "a e n". So the answer is a e n.

Q: Take the letters at position {k} of the words in "{s}" and concatenate them using a space.
A:"""

SPLIT_PROMPT = """Task: Split a string into its words.

Q: What are the words in "Jack Ryan Cole"?
A: ["Jack", "Ryan", "Cole"]

Q: What are the words in "Ada Lovelace Byron King"?
A: ["Ada", "Lovelace", "Byron", "King"]

Q: What are the words in "{s}"?
A:"""

LETTERS_PROMPT = """Task: List the letters of a word with their positions.

Q: What are the letters and their positions in "Mathison"?
A: [(M, 1), (a, 2), (t, 3), (h, 4), (i, 5), (s, 6), (o, 7), (n, 8)]

Q: What are the letters and their positions in "Simon"?
A: [(S, 1), (i, 2), (m, 3), (o, 4), (n, 5)]

Q: What are the letters and their positions in "{w}"?
A:"""

SELECT_PROMPT = """Task: Return the letter at a given position from a list of (letter, position) pairs.

Q: In [(H, 1), (e, 2), (r, 3), (b, 4), (e, 5), (r, 6), (t, 7)], what is the letter at position 4?
A: b

Q: In [(S, 1), (i, 2), (m, 3), (o, 4), (n, 5)], what is the letter at position 1?
A: S

Q: In {lst}, what is the letter at position {k}?
A:"""

MERGE_PROMPT = """Task: Concatenate letters using a space.

Q: Concatenate the letters ["b", "x", "o"] using a space.
A: b x o

Q: Concatenate the letters ["J", "R", "C", "D"] using a space.
A: J R C D

Q: Concatenate the letters {lst} using a space.
A:"""

tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float32)
model.eval()

def gen(prompt, max_new=160):
    ids = tok(prompt, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=max_new, do_sample=False,
                             pad_token_id=tok.eos_token_id)
    text = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
    return text.split("\n")[0].strip()

def parse_cot(text):
    m = re.search(r"answer is ([A-Za-z](?: [A-Za-z])*)\s*\.?\s*$", text)
    return m.group(1) if m else None

def parse_list(text):
    m = re.search(r"\[.*?\]", text)
    if not m: return None
    return re.findall(r'"([^"]+)"', m.group(0)) or re.findall(r"'([^']+)'", m.group(0))

def parse_pairs(text):
    pairs = re.findall(r"\(\s*([A-Za-z])\s*,\s*(\d+)\s*\)", text)
    return pairs if pairs else None

def run_cot(s):
    raw = gen(COT_PROMPT.format(k=K, s=s), max_new=220)
    return raw, parse_cot(raw)

def run_decomp(s):
    steps = {}
    raw_split = gen(SPLIT_PROMPT.format(s=s), max_new=60)
    words = parse_list(raw_split)
    steps["split_raw"] = raw_split; steps["words"] = words
    if not words:
        return steps, None, "format_split"
    letters = []
    for w in words:
        raw_let = gen(LETTERS_PROMPT.format(w=w), max_new=80)
        pairs = parse_pairs(raw_let)
        steps.setdefault("letters_raw", []).append(raw_let)
        if not pairs:
            return steps, None, "format_letters"
        lst = "[" + ", ".join(f"({c}, {i})" for c, i in pairs) + "]"
        raw_sel = gen(SELECT_PROMPT.format(lst=lst, k=K), max_new=10)
        sel = re.search(r"[A-Za-z]", raw_sel)
        steps.setdefault("select_raw", []).append(raw_sel)
        if not sel:
            return steps, None, "format_select"
        letters.append(sel.group(0))
    raw_merge = gen(MERGE_PROMPT.format(lst=json.dumps(letters)), max_new=20)
    steps["merge_raw"] = raw_merge; steps["letters"] = letters
    cand = " ".join(re.findall(r"[A-Za-z]", raw_merge))
    if cand != " ".join(letters):
        return steps, (cand if cand else None), "format_merge" if not cand else "content"
    return steps, cand, None

results = {"model": "Qwen2.5-0.5B-Instruct", "k": K, "tests": [], "started": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
for rep in (1, 2):
    for s in TESTS:
        gold = answer_of(s)
        raw_a, pred_a = run_cot(s)
        steps_b, pred_b, err_b = run_decomp(s)
        results["tests"].append({
            "rep": rep, "input": s, "n_words": len(s.split()), "gold": gold,
            "cot_raw": raw_a, "cot_pred": pred_a,
            "cot_correct": pred_a == gold,
            "cot_error_type": None if pred_a == gold else ("format" if pred_a is None else "content"),
            "decomp_steps": steps_b, "decomp_pred": pred_b,
            "decomp_correct": pred_b == gold,
            "decomp_error_type": None if pred_b == gold else err_b,
        })
        print(f"rep{rep} | {s[:40]:40s} gold={gold!r} cot={pred_a!r} decomp={pred_b!r}", flush=True)

for cond in ("cot", "decomp"):
    sub = [t for t in results["tests"]]
    ok = sum(t[f"{cond}_correct"] for t in sub)
    results[f"{cond}_summary"] = {"correct": ok, "total": len(sub), "accuracy": ok/len(sub)}
    for n in (4, 5):
        subn = [t for t in sub if t["n_words"] == n]
        okn = sum(t[f"{cond}_correct"] for t in subn)
        results[f"{cond}_summary"][f"n{n}"] = f"{okn}/{len(subn)}"
results["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
with open("results.json", "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in results.items() if k.endswith("summary")}, indent=1))
