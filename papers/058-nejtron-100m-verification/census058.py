import json, struct, sys
sys.path.insert(0, '~/workspace/goals/goal/hidden_files/audit-046/llama-b12934')
# Use gguf-py if available in llama.cpp source trees
import glob
for p in glob.glob('~/workspace/**/gguf-py', recursive=True)[:5]:
    sys.path.insert(0, p.rsplit('/gguf-py',1)[0])
try:
    import gguf
    HAVE=True
except Exception as e:
    HAVE=False
    print("no gguf module:", e)

def census(path):
    r = gguf.GGUFReader(path)
    total=0; tensors=[]
    for t in r.tensors:
        n=int(t.n_elements)
        total+=n
        tensors.append({"name":t.name,"type":str(t.tensor_type),"n":n,"shape":[int(x) for x in t.shape]})
    meta={}
    for f in r.fields.values():
        try:
            meta[f.name]= [v for v in f.parts[-1:]] and str(f.parts[-1])[:120]
        except Exception:
            pass
    return total, tensors, meta

if __name__=="__main__":
    import os
    out={}
    for fn in sorted(os.listdir('models')):
        if fn.endswith('.gguf'):
            total,tensors,meta=census(f'models/{fn}')
            out[fn]={"total_elements":total,"n_tensors":len(tensors),"tensors":tensors,"meta":{k:v for k,v in meta.items() if any(s in k for s in ('architecture','context_length','embedding_length','block_count','head_count','vocab','tokenizer.ggml.eos','tokenizer.ggml.bos','add_bos','feed_forward'))}}
            print(fn, total, len(tensors))
    json.dump(out, open('gguf-census.json','w'), indent=1)
