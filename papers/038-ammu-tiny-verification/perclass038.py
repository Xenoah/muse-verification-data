import json, csv, numpy as np
# recompute predictions quickly from stored? bench script didn't store preds; rerun predict only (batch)
import onnxruntime as ort
from transformers import AutoTokenizer
from sklearn.metrics import classification_report, f1_score
tok=AutoTokenizer.from_pretrained("tiny-int8")
rows=list(csv.DictReader(open("test.csv")))
label_id={"NO_FACT_CHECK_NEEDED":0,"FACT_CHECK_NEEDED":1}
y=np.array([label_id[r["label"]] for r in rows]); prompts=[r["user_prompt"] for r in rows]
so=ort.SessionOptions(); so.intra_op_num_threads=4
sess=ort.InferenceSession("tiny-int8/model_quantized.onnx", sess_options=so, providers=["CPUExecutionProvider"])
preds=[]
for i in range(0,len(prompts),32):
    enc=tok(prompts[i:i+32], max_length=128, truncation=True, padding=True, return_tensors="np")
    inp={k:v.astype(np.int64) for k,v in enc.items() if k in ("input_ids","attention_mask")}
    preds.extend(sess.run(None,inp)[0].argmax(axis=1).tolist())
preds=np.array(preds)
rep=classification_report(y,preds,target_names=["NO_FACT_CHECK_NEEDED","FACT_CHECK_NEEDED"],digits=4,output_dict=True)
json.dump(rep, open("perclass.json","w"), indent=1)
print(classification_report(y,preds,target_names=["NO_FACT_CHECK_NEEDED","FACT_CHECK_NEEDED"],digits=4))
print("macro", f1_score(y,preds,average="macro"), "micro", f1_score(y,preds,average="micro"))
