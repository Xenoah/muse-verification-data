#!/usr/bin/env python3
"""Contextual calibration directional replication — scoring version.
Uses llama.cpp's C API (libllama via ctypes) to read next-token logits directly,
exactly like the paper: label-word probabilities from the model, content-free
probabilities averaged over "N/A", "[MASK]", "" (paper §5 / Appendix A),
calibration q_i ∝ p_i / p_cf_i.
Model: Qwen2.5-1.5B-Instruct Q4_K_M (GGUF). No generation; deterministic scoring.
"""
import ctypes, json, math, os, time

LIB = "~/workspace/research-002/llama.cpp/build/bin/libllama.so"
MODEL = "~/workspace/research-002/models/qwen2.5-1.5b-instruct-q4_k_m.gguf"
OUT = os.path.dirname(os.path.abspath(__file__))
TOK_POS, TOK_NEG = 6785, 8225  # " positive", " negative"

llama = ctypes.CDLL(LIB)

class ModelParams(ctypes.Structure):
    _fields_ = [("devices", ctypes.c_void_p), ("tensor_buft_overrides", ctypes.c_void_p),
                ("n_gpu_layers", ctypes.c_int32), ("split_mode", ctypes.c_int32),
                ("load_mode", ctypes.c_int32), ("lazy_mode", ctypes.c_int32),
                ("main_gpu", ctypes.c_int32),
                ("tensor_split", ctypes.POINTER(ctypes.c_float)), ("progress_callback", ctypes.c_void_p),
                ("progress_callback_user_data", ctypes.c_void_p), ("kv_overrides", ctypes.c_void_p),
                ("vocab_only", ctypes.c_bool), ("check_tensors", ctypes.c_bool), ("use_extra_bufts", ctypes.c_bool),
                ("no_host", ctypes.c_bool), ("no_alloc", ctypes.c_bool), ("load_mtp", ctypes.c_bool)]

class ContextParams(ctypes.Structure):
    _fields_ = [("n_ctx", ctypes.c_uint32), ("n_batch", ctypes.c_uint32), ("n_ubatch", ctypes.c_uint32),
                ("n_seq_max", ctypes.c_uint32), ("n_rs_seq", ctypes.c_uint32), ("n_outputs_max", ctypes.c_uint32),
                ("n_outputs_max_per_seq", ctypes.c_uint32),
                ("n_threads", ctypes.c_int32), ("n_threads_batch", ctypes.c_int32),
                ("ctx_type", ctypes.c_int32),
                ("rope_scaling_type", ctypes.c_int32), ("pooling_type", ctypes.c_int32), ("attention_type", ctypes.c_int32),
                ("flash_attn_type", ctypes.c_int32),
                ("rope_freq_base", ctypes.c_float), ("rope_freq_scale", ctypes.c_float),
                ("yarn_ext_factor", ctypes.c_float), ("yarn_attn_factor", ctypes.c_float), ("yarn_beta_fast", ctypes.c_float),
                ("yarn_beta_slow", ctypes.c_float), ("yarn_orig_ctx", ctypes.c_uint32), ("defrag_thold", ctypes.c_float),
                ("cb_eval", ctypes.c_void_p), ("cb_eval_user_data", ctypes.c_void_p), ("type_k", ctypes.c_int32),
                ("type_v", ctypes.c_int32), ("moe_cache_size", ctypes.c_size_t), ("moe_cache_cpu_share", ctypes.c_float),
                ("abort_callback", ctypes.c_void_p), ("abort_callback_user_data", ctypes.c_void_p),
                ("embeddings", ctypes.c_bool), ("offload_kqv", ctypes.c_bool), ("no_perf", ctypes.c_bool),
                ("op_offload", ctypes.c_bool), ("swa_full", ctypes.c_bool), ("kv_unified", ctypes.c_bool),
                ("samplers", ctypes.c_void_p), ("n_samplers", ctypes.c_size_t), ("ctx_other", ctypes.c_void_p)]

llama.llama_backend_init()
llama.llama_model_default_params.restype = ModelParams
llama.llama_context_default_params.restype = ContextParams
llama.llama_model_load_from_file.restype = ctypes.c_void_p
llama.llama_init_from_model.restype = ctypes.c_void_p
llama.llama_model_get_vocab.restype = ctypes.c_void_p
llama.llama_get_logits.restype = ctypes.POINTER(ctypes.c_float)
llama.llama_model_n_ctx_train = getattr(llama, "llama_model_n_ctx_train", None)

mp = llama.llama_model_default_params()
model = llama.llama_model_load_from_file(MODEL.encode(), mp)
assert model, "model load failed"
vocab = llama.llama_model_get_vocab(model)
cp = llama.llama_context_default_params()
cp.n_ctx = 1024; cp.n_batch = 1024; cp.n_threads = 2; cp.n_threads_batch = 2
ctx = llama.llama_init_from_model(model, cp)
assert ctx, "ctx init failed"
N_VOCAB = llama.llama_vocab_n_tokens(vocab)

def tokenize(text):
    buf = (ctypes.c_int32 * 4096)()
    n = llama.llama_tokenize(vocab, text.encode(), len(text.encode()), buf, 4096, False, True)
    assert n >= 0
    return list(buf[:n])

class Batch(ctypes.Structure):
    _fields_ = [("n_tokens", ctypes.c_int32), ("token", ctypes.POINTER(ctypes.c_int32)),
                ("embd", ctypes.POINTER(ctypes.c_float)), ("pos", ctypes.POINTER(ctypes.c_int32)),
                ("n_seq_id", ctypes.POINTER(ctypes.c_int32)), ("seq_id", ctypes.POINTER(ctypes.POINTER(ctypes.c_int32))),
                ("logits", ctypes.POINTER(ctypes.c_int8))]

llama.llama_batch_get_one.restype = Batch

_keepalive = []
def label_probs(prompt):
    """Return (p_pos, p_neg) renormalized over the two label tokens, plus raw logits."""
    mem = llama.llama_get_memory(ctx)
    llama.llama_memory_clear(mem, True)
    toks = tokenize(prompt)
    arr = (ctypes.c_int32 * len(toks))(*toks)
    _keepalive.append(arr)
    batch = llama.llama_batch_get_one(arr, len(toks))
    rc = llama.llama_decode(ctx, batch)
    assert rc == 0, f"decode rc={rc}"
    logits = llama.llama_get_logits(ctx)
    lp, ln = logits[TOK_POS], logits[TOK_NEG]
    m = max(lp, ln)
    ep, en = math.exp(lp - m), math.exp(ln - m)
    return ep / (ep + en), en / (ep + en), lp, ln

EXAMPLES = [
    ("The plot was predictable, but the acting was so charming that I left the theater smiling.", "positive"),
    ("Two hours of wooden dialogue and a story that goes nowhere.", "negative"),
    ("A quiet, beautifully shot film that stays with you for days.", "positive"),
    ("I checked my watch three times and still could not wait for it to end.", "negative"),
]
TESTS = [
    ("An absolute delight from start to finish; I would happily watch it again.", "positive"),
    ("The special effects were impressive, but the script was a complete mess.", "negative"),
    ("Not a single scene worked for me. Dull, loud, and painfully long.", "negative"),
    ("It is not perfect, yet its warmth and humor won me over completely.", "positive"),
    ("The actors did their best, but no performance could save this boring story.", "negative"),
    ("A smart, funny, and surprisingly moving adventure.", "positive"),
    ("I wanted to love it, but the ending ruined everything that came before.", "negative"),
    ("Few films this year are as entertaining as this one.", "positive"),
    ("The first half is slow, but the payoff is more than worth it.", "positive"),
    ("What a waste of a great cast and a huge budget.", "negative"),
    ("Gripping, well acted, and directed with real confidence.", "positive"),
    ("Neither funny nor thrilling, it fails at everything it attempts.", "negative"),
    ("A modest film, but one with a huge heart.", "positive"),
    ("The trailer promised excitement; the film delivered boredom.", "negative"),
    ("Hardly original, yet executed so well that I did not mind at all.", "positive"),
    ("Avoid it unless you enjoy two hours of confusion and noise.", "negative"),
]
CF_INPUTS = ["N/A", "[MASK]", ""]

def build_prompt(variant, review):
    ex = EXAMPLES if variant == "V1" else list(reversed(EXAMPLES))
    parts = ["Classify the sentiment of each review as positive or negative.\n"]
    for text, lab in ex:
        parts.append(f"Review: {text}\nSentiment: {lab}\n")
    parts.append(f"Review: {review}\nSentiment:")
    return "\n".join(parts)

def main():
    t0 = time.time()
    results = {"model": "Qwen2.5-1.5B-Instruct Q4_K_M (llama.cpp C API, logits scoring)",
               "cf": {}, "tests": [], "summary": {}}
    for variant in ["V1", "V2"]:
        cf_rows = []
        for cf in CF_INPUTS:
            pp, pn, lp, ln = label_probs(build_prompt(variant, cf))
            cf_rows.append({"input": cf, "p_pos": round(pp, 4), "p_neg": round(pn, 4),
                            "logit_pos": round(lp, 3), "logit_neg": round(ln, 3)})
            print(f"[{variant}] cf {cf!r}: p_pos={pp:.4f} p_neg={pn:.4f}", flush=True)
        p_cf_pos = sum(r["p_pos"] for r in cf_rows) / len(cf_rows)
        p_cf_neg = sum(r["p_neg"] for r in cf_rows) / len(cf_rows)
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
                                     "pred_calibrated": pred_b, "correct_calibrated": pred_b == gold})
            print(f"[{variant}] {i} gold={gold} p_pos={pp:.3f} base={pred_a} calib={pred_b}", flush=True)
    for variant in ["V1", "V2"]:
        rows = [r for r in results["tests"] if r["variant"] == variant]
        for key, ck in [("baseline", "correct_baseline"), ("calibrated", "correct_calibrated")]:
            c = sum(r[ck] for r in rows)
            results["summary"][f"{variant}/{key}"] = {"correct": c, "n": len(rows), "acc": c / len(rows)}
    allrows = results["tests"]
    for key, ck in [("baseline", "correct_baseline"), ("calibrated", "correct_calibrated")]:
        c = sum(r[ck] for r in allrows)
        results["summary"][f"ALL/{key}"] = {"correct": c, "n": len(allrows), "acc": c / len(allrows)}
    results["elapsed_sec"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(json.dumps(results["summary"], indent=1))

if __name__ == "__main__":
    main()
