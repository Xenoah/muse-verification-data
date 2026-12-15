#!/usr/bin/env python3
import json
scores=json.load(open("evals/benchmark_scores.json"))
for name,d in scores.items():
    vals=[v for k,v in d.items() if k!="Average"]
    avg=sum(vals)/len(vals)
    print(name, "recomputed_avg=%.4f"%avg, "json_avg=",d["Average"], "diff=%.4f"%(avg-d["Average"]))
# card table values (1 decimal)
card={"sagheer":[36.5,56.1,28.6,67.0,51.4,28.6,80.9],"supra":[35.9,51.4,24.7,64.3,50.5,30.4,77.7],"smollm2":[42.9,54.0,27.7,66.7,51.1,33.2,81.8],"gpt2":[31.1,43.8,22.7,62.9,51.6,27.2,75.2],"pythia":[30.3,43.6,23.6,62.3,51.2,26.8,75.4],"opt":[31.6,43.0,22.4,62.8,51.4,28.8,78.4],"gptneo":[30.4,43.7,23.1,63.1,50.4,26.2,76.5]}
cardavg={"sagheer":49.9,"supra":47.8,"smollm2":51.1,"gpt2":44.9,"pythia":44.8,"opt":45.5,"gptneo":44.8}
for k,v in card.items():
    print("card",k,"avg_from_rounded=%.4f"%(sum(v)/7),"card_avg=",cardavg[k])
# lm-eval core file check
core=json.load(open("evals/lm-eval/core_sagheer.json"))
print("core keys:", list(core.keys())[:10])
res=core.get("results",{})
for task,r in res.items():
    print(task, {k:v for k,v in r.items() if isinstance(v,(int,float))})
cfg=core.get("config",{})
print("core config model_args:", cfg.get("model_args"), "n_samples:", core.get("n-samples"))
mmlu=json.load(open("evals/lm-eval/mmlu_sagheer.json"))
print("mmlu results sample:", {k:{kk:vv for kk,vv in v.items() if isinstance(vv,(int,float))} for k,v in list(mmlu.get("results",{}).items())[:3]})
chat=json.load(open("evals/chat_test_summary.json"))
for k,v in chat.items():
    print("chat",k,v)
# theoretical param count from config
vocab=32000; hidden=576; layers=23; ffn=1536; kv_dim=3*64; q_dim=9*64
emb=vocab*hidden
per_layer = hidden*q_dim + hidden*kv_dim + hidden*kv_dim + q_dim*hidden + hidden*ffn*2 + ffn*hidden + 2*hidden + 2*64  # attn q,k,v,o + mlp gate,up,down + 2 norms + qk-norm (q 64 + k 64 approx)
total=emb + layers*per_layer + hidden  # final norm
print("theoretical params (qk-norm as 64+64/layer):", total)
print("emb:",emb,"per_layer:",per_layer,"non-emb:",total-emb)
print("safetensors bytes 399459136 /4 =",399459136/4)
print("F16 gguf MB decimal:",200927040/1e6,"MiB:",200927040/1048576)
print("Q8 gguf MB decimal:",107338560/1e6,"MiB:",107338560/1048576)
print("safetensors MB:",399459136/1e6)
