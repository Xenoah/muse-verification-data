import sys
sys.path.insert(0, '~/workspace/research-002/llama.cpp/gguf-py')
import gguf, numpy as np
src='models/pebblelm-v1-80m-q8_0.gguf'; dst='models/pebblelm-q8-pre-gpt2dash.gguf'
r=gguf.GGUFReader(src)
w=gguf.GGUFWriter(dst, arch=r.fields['general.architecture'].parts[-1].tobytes().decode() if False else 'llama')
# copy fields generically
for name, f in r.fields.items():
    if name in ('general.architecture',): continue
    vals = f.parts
    # Use writer's add_* via low-level: gguf-py GGUFWriter has add_field? Use generic approach:
    try:
        w.add_val(f)
    except Exception as e:
        print('skip field', name, e)
print('fields copied attempt done')
