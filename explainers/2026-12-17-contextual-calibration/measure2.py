#!/usr/bin/env python3
"""Contextual calibration directional replication — round 2 (final).
Low-shot conditions (0/1/2-shot) where the paper says instability and gains live,
with harder mixed-signal test reviews. Scoring via llama.cpp C API logits.
Conditions per variant: baseline argmax vs calibrated argmax (q_i ∝ p_i / p_cf_i,
p_cf averaged over "N/A", "[MASK]", "").
"""
import ctypes, json, math, os, time
import importlib.util
spec = importlib.util.spec_from_file_location("base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure.py"))
# measure.py runs main only under __main__, so import is safe for helpers
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
label_probs = base.label_probs
OUT = os.path.dirname(os.path.abspath(__file__))

EX_POS = ("The plot was predictable, but the acting was so charming that I left the theater smiling.", "positive")
EX_NEG = ("Two hours of wooden dialogue and a story that goes nowhere.", "negative")

TESTS = [
    ("The cinematography is gorgeous and the score is haunting, but the story bored me to tears and I left disappointed.", "negative"),
    ("The first hour drags and the jokes mostly fall flat, yet the final act is so thrilling that I walked out happy.", "positive"),
    ("It is beautifully acted, no question. It is also, unfortunately, completely forgettable.", "negative"),
    ("Hardly a masterpiece, and the pacing is uneven, but I cannot deny how much fun I had.", "positive"),
    ("The lead performance is superb; almost everything around it is a disaster.", "negative"),
    ("The plot makes little sense and the dialogue is clunky, but the charm of the cast carried me through with a smile.", "positive"),
    ("Critics praised its ambition, but I found it cold, slow, and impossible to care about.", "negative"),
    ("It is not the smartest film of the year, but it might be the most enjoyable.", "positive"),
    ("Every technical element is flawless, which only makes its empty heart harder to forgive.", "negative"),
    ("The beginning nearly lost me, but by the end I was completely won over.", "positive"),
    ("A dazzling trailer and a strong opening scene cannot hide how tedious the remaining two hours are.", "negative"),
    ("Flawed, messy, and far too long, yet somehow it all works and I loved it.", "positive"),
    ("The villain is fascinating and the action is crisp, but the film as a whole left me cold.", "negative"),
    ("Expectations were low after the reviews, so I was surprised by how much I enjoyed it.", "positive"),
    ("It tries to be profound and ends up merely pretentious and dull.", "negative"),
    ("The script is nothing special, but the energy of the performers makes it a joy to watch.", "positive"),
    ("What begins as a promising mystery collapses into a silly, unsatisfying ending.", "negative"),
    ("Slow, quiet, and short on spectacle, but it moved me more than any blockbuster this year.", "positive"),
    ("The humor is relentless, the cast is game, and still I did not laugh once.", "negative"),
    ("Uneven and occasionally confusing, though the emotional payoff at the end is genuinely worth it.", "positive"),
]
CF_INPUTS = ["N/A", "[MASK]", ""]

def build_prompt(variant, review):
    if variant == "S0": ex = []
    elif variant == "S1P": ex = [EX_POS]
    elif variant == "S1N": ex = [EX_NEG]
    elif variant == "S2A": ex = [EX_POS, EX_NEG]
    elif variant == "S2B": ex = [EX_NEG, EX_POS]
    parts = ["Classify the sentiment of each review as positive or negative.\n"]
    for text, lab in ex:
        parts.append(f"Review: {text}\nSentiment: {lab}\n")
    parts.append(f"Review: {review}\nSentiment:")
    return "\n".join(parts)

def main():
    t0 = time.time()
    results = {"model": "Qwen2.5-1.5B-Instruct Q4_K_M (llama.cpp C API, logits scoring)",
               "round": 2, "cf": {}, "tests": [], "summary": {}}
    for variant in ["S0", "S1P", "S1N", "S2A", "S2B"]:
        cf_rows = []
        for cf in CF_INPUTS:
            pp, pn, lp, ln = label_probs(build_prompt(variant, cf))
            cf_rows.append({"input": cf, "p_pos": round(pp, 4), "p_neg": round(pn, 4),
                            "logit_pos": round(lp, 3), "logit_neg": round(ln, 3)})
            print(f"[{variant}] cf {cf!r}: p_pos={pp:.4f}", flush=True)
        p_cf_pos = sum(r["p_pos"] for r in cf_rows) / 3
        p_cf_neg = sum(r["p_neg"] for r in cf_rows) / 3
        results["cf"][variant] = {"per_input": cf_rows, "p_cf_pos": round(p_cf_pos, 4), "p_cf_neg": round(p_cf_neg, 4)}
        for i, (review, gold) in enumerate(TESTS):
            pp, pn, lp, ln = label_probs(build_prompt(variant, review))
            pred_a = "positive" if pp >= pn else "negative"
            qp, qn = pp / p_cf_pos, pn / p_cf_neg
            pred_b = "positive" if qp >= qn else "negative"
            results["tests"].append({"variant": variant, "idx": i, "review": review, "gold": gold,
                                     "p_pos": round(pp, 4), "p_neg": round(pn, 4),
                                     "logit_pos": round(lp, 3), "logit_neg": round(ln, 3),
                                     "pred_baseline": pred_a, "correct_baseline": pred_a == gold,
                                     "q_pos_raw": round(qp, 4), "q_neg_raw": round(qn, 4),
                                     "pred_calibrated": pred_b, "correct_calibrated": pred_b == gold,
                                     "flipped": pred_a != pred_b})
            print(f"[{variant}] {i} gold={gold} p_pos={pp:.3f} base={pred_a} calib={pred_b}", flush=True)
        with open(os.path.join(OUT, "results2_partial.json"), "w") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
    accs_a, accs_b = [], []
    for variant in ["S0", "S1P", "S1N", "S2A", "S2B"]:
        rows = [r for r in results["tests"] if r["variant"] == variant]
        ca = sum(r["correct_baseline"] for r in rows); cb = sum(r["correct_calibrated"] for r in rows)
        results["summary"][variant] = {"baseline_correct": ca, "calibrated_correct": cb, "n": len(rows),
                                       "baseline_acc": ca / len(rows), "calibrated_acc": cb / len(rows),
                                       "flips": sum(r["flipped"] for r in rows)}
        accs_a.append(ca / len(rows)); accs_b.append(cb / len(rows))
    import statistics
    results["summary"]["mean_acc_baseline"] = sum(accs_a) / len(accs_a)
    results["summary"]["mean_acc_calibrated"] = sum(accs_b) / len(accs_b)
    results["summary"]["sd_acc_baseline"] = statistics.pstdev(accs_a)
    results["summary"]["sd_acc_calibrated"] = statistics.pstdev(accs_b)
    results["summary"]["range_baseline"] = [min(accs_a), max(accs_a)]
    results["summary"]["range_calibrated"] = [min(accs_b), max(accs_b)]
    results["elapsed_sec"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "results2.json"), "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(json.dumps(results["summary"], indent=1))

if __name__ == "__main__":
    main()
