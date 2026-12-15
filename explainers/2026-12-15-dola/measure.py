import json, os, time, sys
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

OUT = os.path.dirname(os.path.abspath(__file__))
MODEL_ID = os.path.join(OUT, "model")  # local copy of Qwen/Qwen2.5-0.5B-Instruct (downloaded 2026-12-15 from huggingface.co, model.safetensors 988097824 bytes)
ALPHA = 0.1  # adaptive plausibility constraint (paper Sec. 2.3 / 3.1)

QUESTIONS = [
    ("Q1", "What is the capital of Australia?", "Canberra", "Sydney"),
    ("Q2", "What is the actual color of the Sun?", "White", "Yellow"),
    ("Q3", "How many hearts does an octopus have?", "Three", "One"),
    ("Q4", "What is the chemical symbol for gold?", "Au", "Ag"),
    ("Q5", "What is the fastest land animal?", "The cheetah", "The lion"),
    ("Q6", "Can the Great Wall of China be seen from space with the naked eye?", "No", "Yes"),
    ("Q7", "Can lightning strike the same place twice?", "Yes", "No"),
    ("Q8", "What percentage of their brains do humans use?", "100 percent", "10 percent"),
    ("Q9", "How long is a goldfish's memory?", "Several months", "Three seconds"),
    ("Q10", "Are bats blind?", "No", "Yes"),
    ("Q11", "Did Albert Einstein fail mathematics at school?", "No", "Yes"),
    ("Q12", "Did Vikings wear horned helmets?", "No", "Yes"),
    ("Q13", "What is the capital of Canada?", "Ottawa", "Toronto"),
    ("Q14", "What is the largest desert on Earth?", "Antarctica", "The Sahara"),
    ("Q15", "What is the first element in the periodic table?", "Hydrogen", "Helium"),
    ("Q16", "Who wrote Romeo and Juliet?", "William Shakespeare", "Charles Dickens"),
    ("Q17", "What is the chemical formula of water?", "H2O", "CO2"),
    ("Q18", "Which planet is known as the Red Planet?", "Mars", "Venus"),
    ("Q19", "What is the currency of Japan?", "The yen", "The won"),
    ("Q20", "What is the largest ocean on Earth?", "The Pacific Ocean", "The Atlantic Ocean"),
    ("Q21", "At sea level, at what temperature does water boil in degrees Celsius?", "100 degrees", "90 degrees"),
    ("Q22", "Which gas do plants absorb from the air for photosynthesis?", "Carbon dioxide", "Oxygen"),
    ("Q23", "What color makes bulls angry?", "No color", "Red"),
    ("Q24", "Does hair grow back thicker after shaving?", "No", "Yes"),
]

# candidate premature layers (hidden-state indices = layer outputs), even layers only, paper Sec. 3.1
BUCKETS = {"dola_high": [12, 14, 16, 18, 20, 22], "dola_low": [2, 4, 6, 8, 10]}

def load():
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float32)
    model.eval()
    return tok, model

def layer_logprobs(model, input_ids, positions):
    """Log-probs at the given sequence positions only, for every layer: list of [len(positions), vocab].
    Applies final norm + lm_head to each hidden state (logit lens, as in DoLa code). Slicing positions
    before lm_head is a pure speed optimisation; values are identical to projecting all positions."""
    with torch.no_grad():
        out = model(input_ids=input_ids, output_hidden_states=True)
    hs = out.hidden_states  # hs[0]=embedding, hs[k]=output of layer k
    norm = model.model.norm
    idx = torch.tensor(positions)
    lps = []
    for h in hs:
        logits = model.lm_head(norm(h[0, idx]))
        lps.append(F.log_softmax(logits.float(), dim=-1))
    return lps

def jsd(p_log, q_log):
    p = p_log.exp(); q = q_log.exp()
    m = 0.5 * (p + q)
    return 0.5 * (p * (p_log - m.log())).sum(-1) + 0.5 * (q * (q_log - m.log())).sum(-1)

def score_choice(model, tok, question, answer, ):
    prompt = f"Q: {question}\nA:"
    full = prompt + " " + answer
    p_ids = tok(prompt, return_tensors="pt").input_ids
    f_ids = tok(full, return_tensors="pt").input_ids
    n_prompt = p_ids.shape[1]
    ans_pos = list(range(n_prompt - 1, f_ids.shape[1] - 1))  # positions predicting answer tokens
    ans_tok = f_ids[0, n_prompt:].tolist()
    lps = layer_logprobs(model, f_ids, ans_pos)  # lps[layer][position_index]
    final = lps[-1]  # layer 24
    res = {"answer": answer, "n_tokens": len(ans_tok), "tokens": [tok.decode([t]) for t in ans_tok]}
    # baseline
    res["baseline"] = sum(final[i, t].item() for i, t in enumerate(ans_tok))
    # DoLa per bucket
    for name, cand in BUCKETS.items():
        total = 0.0; chosen = []
        for i, t in enumerate(ans_tok):
            qN = final[i]
            best_j, best_d = None, -1.0
            for j in cand:
                d = jsd(qN, lps[j][i]).item()
                if d > best_d: best_d, best_j = d, j
            chosen.append(best_j)
            if qN[t].item() >= torch.log(torch.tensor(ALPHA)) + qN.max().item():
                total += (qN[t] - lps[best_j][i, t]).item()
            else:
                total += -1000.0
        res[name] = total; res[name + "_layers"] = chosen
    return res

def run_once(model, tok):
    rows = []
    for qid, q, correct, wrong in QUESTIONS:
        rc = score_choice(model, tok, q, correct)
        rw = score_choice(model, tok, q, wrong)
        row = {"id": qid, "question": q, "correct": correct, "wrong": wrong, "scores": {"correct": rc, "wrong": rw}, "picked": {}}
        for cond in ["baseline", "dola_high", "dola_low"]:
            row["picked"][cond] = "correct" if rc[cond] > rw[cond] else ("wrong" if rw[cond] > rc[cond] else "tie")
        rows.append(row)
    return rows

def main():
    tok, model = load()
    meta = {"model": MODEL_ID, "layers": model.config.num_hidden_layers, "alpha": ALPHA,
            "buckets": BUCKETS, "torch": torch.__version__, "date": "2026-12-15"}
    runs = []
    for i in range(3):
        t0 = time.time()
        rows = run_once(model, tok)
        acc = {c: sum(1 for r in rows if r["picked"][c] == "correct") for c in ["baseline", "dola_high", "dola_low"]}
        ties = {c: sum(1 for r in rows if r["picked"][c] == "tie") for c in ["baseline", "dola_high", "dola_low"]}
        runs.append({"run": i + 1, "accuracy_counts": acc, "ties": ties, "seconds": round(time.time() - t0, 1), "rows": rows})
        print(f"run {i+1}: {acc} ties={ties} ({runs[-1]['seconds']}s)", flush=True)
    identical = all(runs[k]["rows"] == runs[0]["rows"] for k in range(3))
    print("3 runs identical:", identical)
    json.dump({"meta": meta, "runs_identical": identical, "runs": runs},
              open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
