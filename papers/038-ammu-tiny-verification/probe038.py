import json, numpy as np, onnxruntime as ort
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained("tiny-int8")
so=ort.SessionOptions(); so.intra_op_num_threads=1
sess=ort.InferenceSession("tiny-int8/model_quantized.onnx", sess_options=so, providers=["CPUExecutionProvider"])
id2={0:"NO_FACT_CHECK_NEEDED",1:"FACT_CHECK_NEEDED"}
probes=[
 ("日本の首都はどこですか？","FACT_CHECK_NEEDED想定"),
 ("2024年のノーベル物理学賞は誰が受賞しましたか","FACT_CHECK_NEEDED想定"),
 ("猫が月を探検する短い就寝前のお話を書いて","NO_FACT_CHECK_NEEDED想定"),
 ("次の文から固有名詞を抜き出して: 田中太郎は大阪で生まれた","NO_FACT_CHECK_NEEDED想定"),
 ("日本の人口は約何人ですか","FACT_CHECK_NEEDED想定"),
 ("俳句を一つ作ってください","NO_FACT_CHECK_NEEDED想定"),
]
enc=tok([p for p,_ in probes], max_length=128, truncation=True, padding=True, return_tensors="np")
inp={k:v.astype(np.int64) for k,v in enc.items() if k in ("input_ids","attention_mask")}
outs=sess.run(None, inp)[0]
res=[]
for (p,exp),o in zip(probes,outs):
    e=np.exp(o-o.max()); pr=e/e.sum()
    res.append({"prompt":p,"expected":exp,"pred":id2[int(o.argmax())],"prob_pred":round(float(pr.max()),4)})
    print(res[-1])
json.dump(res, open("ja-probe.json","w"), indent=1, ensure_ascii=False)
