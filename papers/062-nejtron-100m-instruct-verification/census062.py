import sys, json, glob
sys.path.insert(0, '~/workspace/research-002/llama.cpp/gguf-py')
import gguf
out={}
for path in sorted(glob.glob('~/workspace/goals/goal/hidden_files/audit-062/models/*.gguf')):
    r=gguf.GGUFReader(path)
    total=0; types={}
    emb=None
    for t in r.tensors:
        n=1
        for d in t.shape: n*=int(d)
        total+=n
        types[str(t.tensor_type)]=types.get(str(t.tensor_type),0)+1
        if t.name=='token_embd.weight': emb=n
    meta={}
    for f in r.fields.values():
        try: meta[f.name]=str(f.contents())[:200]
        except Exception: pass
    out[path.split('/')[-1]]=dict(total_elements=total, tensors=len(r.tensors), embd=emb, types=types,
        arch=meta.get('general.architecture'), ctx=meta.get('llama.context_length'), layers=meta.get('llama.block_count'),
        emb_len=meta.get('llama.embedding_length'), heads=meta.get('llama.attention.head_count'), ff=meta.get('llama.feed_forward_length'),
        vocab=meta.get('tokenizer.ggml.tokens') and 'present', bos_add=meta.get('tokenizer.ggml.add_bos_token'),
        file_type=meta.get('general.file_type'))
    print(path.split('/')[-1], total, "embd", emb, "tensors", len(r.tensors))
json.dump(out, open('~/workspace/goals/goal/hidden_files/audit-062/census.json','w'), indent=1)
