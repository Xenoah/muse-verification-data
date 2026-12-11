import json, numpy as np
from safetensors import safe_open

def census(path):
    total=0; groups={}; shapes={}
    with safe_open(path, framework="numpy") as f:
        keys=list(f.keys())
        for k in keys:
            sl=f.get_slice(k)
            shape=sl.get_shape(); dt=str(sl.get_dtype())
            n=int(np.prod(shape)) if shape else 1
            total+=n
            top=k.split('.')[0]
            groups[top]=groups.get(top,0)+n
            shapes[k]=(shape,dt)
    return total, groups, shapes

out={}
for name in ["linnet-en-35m.safetensors","linnet-en-35m.fp16.safetensors"]:
    t,g,s=census(f"local/{name}")
    out[name]={"total":t,"groups":g,"n_tensors":len(s)}
    if name.endswith("35m.safetensors"):
        # find biggest tensors and text embedding candidates
        big=sorted(((int(np.prod(v[0])),k,v[0],v[1]) for k,v in s.items()), reverse=True)[:12]
        out[name]["biggest"]=[{"tensor":k,"shape":sh,"dtype":dt,"elems":n} for n,k,sh,dt in big]
        out[name]["all_prefixes"]=sorted(set(k.split('.')[0]+'.'+k.split('.')[1] if '.' in k else k for k in s))
        out["tensor_names_sample"]=sorted(s.keys())[:40]
for v in ["linnet-en-f1","linnet-en-m1"]:
    a=np.load(f"local/voices/{v}.npy")
    out[v]={"shape":list(a.shape),"dtype":str(a.dtype),"elems":int(a.size)}
print(json.dumps(out, indent=1, ensure_ascii=False))
json.dump(out, open("census-results.json","w"), indent=1, ensure_ascii=False)
