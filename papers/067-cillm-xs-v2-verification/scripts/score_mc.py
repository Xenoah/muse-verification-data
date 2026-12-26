#!/usr/bin/env python3
"""Replicate lm_eval 0.4.13 multiple_choice scoring for CiLLM-XS-v2-50M.
- context and continuation encoded separately (add_special_tokens=False; tokenizer_config add_bos_token=false)
- continuation = " " + choice
- acc: argmax sum logprob; acc_norm: argmax sum logprob / len(choice) in characters
- FP32, CPU
"""
import json, re, sys, time
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "~/workspace/goals/goal/hidden_files/audit-067/model"
DATA = "~/workspace/goals/goal/hidden_files/audit-067/data/datasets"
torch.set_num_threads(4)

def preprocess(text):
    text = text.strip()
    text = text.replace(" [title]", ". ")
    text = re.sub(r"\[.*?\]", "", text)
    text = text.replace("  ", " ")
    return text

def load_tasks():
    tasks = {}
    # ARC via parquet (pyarrow)
    import pyarrow.parquet as pq
    for name, fn in [("arc_easy", "arc_easy_test.parquet"), ("arc_challenge", "arc_challenge_test.parquet")]:
        rows = pq.read_table(f"{DATA}/{fn}").to_pylist()
        items = []
        for r in rows:
            labels = list(r["choices"]["label"]); texts = list(r["choices"]["text"])
            gold = labels.index(r["answerKey"])
            items.append({"ctx": f"Question: {r['question']}\nAnswer:", "choices": texts, "gold": gold})
        tasks[name] = items
    # PIQA official valid.jsonl + labels
    items = []
    labels = [int(x) for x in open(f"{DATA}/piqa_valid_labels.lst").read().split()]
    for line, lab in zip(open(f"{DATA}/piqa_valid.jsonl"), labels):
        r = json.loads(line)
        items.append({"ctx": f"Question: {r['goal']}\nAnswer:", "choices": [r["sol1"], r["sol2"]], "gold": lab})
    tasks["piqa"] = items
    # HellaSwag validation parquet
    rows = pq.read_table(f"{DATA}/hellaswag_validation.parquet").to_pylist()
    items = []
    for r in rows:
        ctx = r["ctx_a"] + " " + r["ctx_b"].capitalize()
        query = preprocess(r["activity_label"] + ": " + ctx)
        items.append({"ctx": query, "choices": [preprocess(e) for e in r["endings"]], "gold": int(r["label"])})
    tasks["hellaswag"] = items
    return tasks

def main():
    which = sys.argv[1:]
    tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=True, dtype=torch.float32).eval()
    tasks = load_tasks()
    for name in which:
        items = tasks[name]
        # build requests
        reqs = []  # (item_idx, tokens, cont_len, choice_char_len)
        for i, it in enumerate(items):
            ctx_ids = tok(it["ctx"], add_special_tokens=False).input_ids
            for c in it["choices"]:
                cont_ids = tok(" " + c, add_special_tokens=False).input_ids
                reqs.append((i, ctx_ids + cont_ids, len(cont_ids), len(c)))
        reqs_sorted = sorted(range(len(reqs)), key=lambda k: len(reqs[k][1]))
        lls = [0.0] * len(reqs)
        t0 = time.time()
        B = 64
        done = 0
        for s in range(0, len(reqs_sorted), B):
            batch_idx = reqs_sorted[s:s+B]
            seqs = [reqs[k][1] for k in batch_idx]
            maxlen = max(len(x) for x in seqs)
            pad = tok.pad_token_id
            input_ids = torch.tensor([x + [pad]*(maxlen-len(x)) for x in seqs])
            attn = torch.tensor([[1]*len(x) + [0]*(maxlen-len(x)) for x in seqs])
            with torch.inference_mode():
                logits = model(input_ids=input_ids, attention_mask=attn, use_cache=False).logits
            logp = F.log_softmax(logits.float(), dim=-1)
            for j, k in enumerate(batch_idx):
                _, seq, clen, _ = reqs[k]
                L = len(seq)
                tgt = torch.tensor(seq[-(clen):])
                lp = logp[j, L-clen-1:L-1].gather(1, tgt.unsqueeze(1)).squeeze(1)
                lls[k] = float(lp.sum())
            done += len(batch_idx)
            if done % 640 == 0 or done == len(reqs):
                print(f"{name}: {done}/{len(reqs)} seqs, {time.time()-t0:.0f}s", flush=True)
        # aggregate
        acc = accn = 0
        per_item = []
        pos = 0
        for i, it in enumerate(items):
            n = len(it["choices"])
            vals = lls[pos:pos+n]; pos += n
            lens = [len(c) for c in it["choices"]]
            pred = max(range(n), key=lambda j: vals[j])
            predn = max(range(n), key=lambda j: vals[j]/lens[j])
            acc += int(pred == it["gold"]); accn += int(predn == it["gold"])
            per_item.append({"gold": it["gold"], "pred": pred, "pred_norm": predn, "lls": vals})
        res = {"task": name, "n": len(items), "acc_correct": acc, "acc": acc/len(items),
               "acc_norm_correct": accn, "acc_norm": accn/len(items), "seconds": time.time()-t0}
        print(json.dumps(res), flush=True)
        with open(f"~/workspace/goals/goal/hidden_files/audit-067/data/results-{name}.json", "w") as f:
            json.dump({"summary": res, "items": per_item}, f)

if __name__ == "__main__":
    main()
