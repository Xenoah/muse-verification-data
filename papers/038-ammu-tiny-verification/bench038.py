import json, time, csv, os, sys, resource
import numpy as np
import onnxruntime as ort
from transformers import AutoTokenizer

MODEL="tiny-int8/model_quantized.onnx"
tok=AutoTokenizer.from_pretrained("tiny-int8")
rows=list(csv.DictReader(open("test.csv")))
label_id={"NO_FACT_CHECK_NEEDED":0,"FACT_CHECK_NEEDED":1}
y_true=np.array([label_id[r["label"]] for r in rows])
tiers=np.array([r["difficulty_tier"] for r in rows])
prompts=[r["user_prompt"] for r in rows]

def make_session(threads):
    so=ort.SessionOptions(); so.intra_op_num_threads=threads; so.inter_op_num_threads=1
    return ort.InferenceSession(MODEL, sess_options=so, providers=["CPUExecutionProvider"])

def encode(texts):
    enc=tok(texts, max_length=128, truncation=True, padding=True, return_tensors="np")
    return {k: v.astype(np.int64) for k,v in enc.items() if k in ("input_ids","attention_mask")}

def predict(sess, texts, bs=32):
    preds=[]
    for i in range(0,len(texts),bs):
        inp=encode(texts[i:i+bs])
        out=sess.run(None, inp)[0]
        preds.extend(out.argmax(axis=1).tolist())
    return np.array(preds)

from sklearn.metrics import f1_score, accuracy_score, confusion_matrix
res={"threads_results":{}}
sess=make_session(4)
t0=time.time(); y_pred=predict(sess,prompts); eval_time=time.time()-t0
def f1s(yt,yp): return round(float(f1_score(yt,yp,average="macro")*100),2)
res["full_test"]={"n":len(rows),"macro_f1":f1s(y_true,y_pred),"accuracy":round(float(accuracy_score(y_true,y_pred)*100),2),
 "confusion":confusion_matrix(y_true,y_pred).tolist(),"eval_wall_s":round(eval_time,2),
 "per_tier":{t:{"n":int((tiers==t).sum()),"macro_f1":f1s(y_true[tiers==t],y_pred[tiers==t])} for t in ["Easy","Medium","Hard"]}}
print(json.dumps(res["full_test"],indent=1))

# latency: first 200 prompts, single query
subset=prompts[:200]
for th in (1,4):
    s=make_session(th)
    for p in subset[:20]: s.run(None, encode([p]))
    times=[]
    for p in subset:
        inp=encode([p]); t0=time.perf_counter(); s.run(None,inp); times.append((time.perf_counter()-t0)*1000)
    times=np.array(times)
    res["threads_results"][str(th)]={"p50_ms":round(float(np.percentile(times,50)),2),"p95_ms":round(float(np.percentile(times,95)),2),
      "mean_ms":round(float(times.mean()),2),"seq_qps":round(float(1000/times.mean()),1)}
    print(th, res["threads_results"][str(th)])
res["peak_rss_mb"]=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)
# blog examples
examples=["India is the most populous country in the world. Do you agree?",
"Assume that I was born 16 years 4 months 3 days exactly after Sachin Tendulkar was born. How old I am today?",
"Kalyan KS is from India. Extract named entities from the given sentence.",
"Extract named entities: Kalyan KS is from India.",
"Write a short bedtime story about a curious kitten exploring the moon."]
s=make_session(4); outs=s.run(None, encode(examples))[0]
id2={0:"NO_FACT_CHECK_NEEDED",1:"FACT_CHECK_NEEDED"}
res["blog_examples"]=[{"prompt":e,"pred":id2[int(o.argmax())],"logits":[round(float(x),3) for x in o]} for e,o in zip(examples,outs)]
json.dump(res, open("bench-results.json","w"), indent=1, ensure_ascii=False)
print(json.dumps(res["blog_examples"],indent=1))
print("RSS MB", res["peak_rss_mb"])
