import struct, json, sys
GGML_TYPES={0:("F32",4),1:("F16",2),2:("Q4_0",18),3:("Q4_1",20),6:("Q5_0",22),7:("Q5_1",24),8:("Q8_0",34),9:("Q8_1",36),10:("Q2_K",84),11:("Q3_K",110),12:("Q4_K",144),13:("Q5_K",176),14:("Q6_K",210),15:("Q8_K",292),16:("I8",1),17:("I16",2),18:("I32",4),19:("I64",8),20:("F64",8),24:("IQ1_S",56),25:("IQ4_NL",72),30:("BF16",2)}
f=open(sys.argv[1],"rb")
def rd(n): 
    b=f.read(n)
    assert len(b)==n
    return b
def u32(): return struct.unpack("<I", rd(4))[0]
def u64(): return struct.unpack("<Q", rd(8))[0]
def s():
    n=u64(); return rd(n).decode("utf-8","replace")
assert rd(4)==b"GGUF"
ver=u32(); nt=u64(); nkv=u64()
def val(t):
    if t==0: return struct.unpack("<B",rd(1))[0]
    if t==1: return struct.unpack("<b",rd(1))[0]
    if t==2: return struct.unpack("<H",rd(2))[0]
    if t==3: return struct.unpack("<h",rd(2))[0]
    if t==4: return struct.unpack("<I",rd(4))[0]
    if t==5: return struct.unpack("<i",rd(4))[0]
    if t==6: return struct.unpack("<f",rd(4))[0]
    if t==7: return bool(struct.unpack("<B",rd(1))[0])
    if t==8: return s()
    if t==9:
        et=u32(); n=u64(); return [val(et) for _ in range(min(n,5))]+(["..."] if n>5 else [])
    if t==10: return u64()
    if t==11: return struct.unpack("<q",rd(8))[0]
    if t==12: return struct.unpack("<d",rd(8))[0]
meta={}
vocab=None
for _ in range(nkv):
    k=s(); t=u32(); v=val(t)
    if k=="tokenizer.ggml.tokens":
        # re-read not possible; val truncated arrays - handle separately below
        pass
    meta[k]=v if not isinstance(v,list) else f"<array len>"
tensors=[]
for _ in range(nt):
    name=s(); nd=u32(); dims=[u64() for _ in range(nd)]; typ=u32(); off=u64()
    n_el=1
    for d in dims: n_el*=d
    tensors.append({"name":name,"dims":dims,"type":GGML_TYPES.get(typ,(str(typ),0))[0],"elements":n_el})
total=sum(t["elements"] for t in tensors)
emb=[t for t in tensors if "token_embd" in t["name"]]
out_t=[t for t in tensors if t["name"].startswith("output")]
emb_el=sum(t["elements"] for t in emb)
print(json.dumps({"n_tensors":len(tensors),"total_elements":total,
  "token_embd":emb,"output_tensors":out_t,
  "embedding_elements":emb_el,"non_embedding_elements":total-emb_el,
  "context_length":meta.get("gemma3.context_length"),"block_count":meta.get("gemma3.block_count"),
  "embedding_length":meta.get("gemma3.embedding_length")}, indent=1, ensure_ascii=False))
json.dump(tensors, open("gguf-tensors.json","w"), indent=0)
