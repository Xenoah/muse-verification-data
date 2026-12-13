#!/usr/bin/env python3
"""GGUF header/metadata/tensor census for paper 051 (own code, read-only parsing)."""
import struct, json, sys
from collections import Counter

path = sys.argv[1]
TYPES = {0:"U8",1:"I8",2:"U16",3:"I16",4:"U32",5:"I32",6:"F32",7:"BOOL",8:"STR",9:"ARR",10:"U64",11:"I64",12:"F64"}
# GGML tensor type names (ggml_type enum order, stock llama.cpp)
GGML = ["F32","F16","Q4_0","Q4_1","Q4_2","Q4_3","Q5_0","Q5_1","Q8_0","Q8_1","Q2_K","Q3_K","Q4_K","Q5_K","Q6_K","Q8_K","IQ2_XXS","IQ2_XS","IQ3_XXS","IQ1_S","IQ4_NL","IQ3_S","IQ2_S","IQ4_XS","I8","I16","I32","I64","F64","IQ1_M","BF16","Q4_0_4_4","Q4_0_4_8","Q4_0_8_8","TQ1_0","TQ2_0","MXFP4"]

with open(path, "rb") as f:
    data = f.read(64)
    magic, version, n_tensors, n_kv = struct.unpack_from("<4sIQQ", data, 0)
    assert magic == b"GGUF", magic
    off = 24
    f.seek(off)
    def read_str():
        global off
        f.seek(off); (n,) = struct.unpack("<Q", f.read(8)); off += 8
        f.seek(off); s = f.read(n); off += n
        return s.decode("utf-8", "replace")
    def read_val(t):
        global off
        f.seek(off)
        if t == 0: v, = struct.unpack("<B", f.read(1)); off += 1
        elif t == 1: v, = struct.unpack("<b", f.read(1)); off += 1
        elif t == 2: v, = struct.unpack("<H", f.read(2)); off += 2
        elif t == 3: v, = struct.unpack("<h", f.read(2)); off += 2
        elif t == 4: v, = struct.unpack("<I", f.read(4)); off += 4
        elif t == 5: v, = struct.unpack("<i", f.read(4)); off += 4
        elif t == 6: v, = struct.unpack("<f", f.read(4)); off += 4
        elif t == 7: v, = struct.unpack("<B", f.read(1)); off += 1
        elif t == 8: v = read_str()
        elif t == 9:
            et, = struct.unpack("<I", f.read(4)); off += 4
            cnt, = struct.unpack("<Q", f.read(8)); off += 8
            v = [read_val(et) for _ in range(cnt)]
        elif t == 10: v, = struct.unpack("<Q", f.read(8)); off += 8
        elif t == 11: v, = struct.unpack("<q", f.read(8)); off += 8
        elif t == 12: v, = struct.unpack("<d", f.read(8)); off += 8
        else: raise ValueError(t)
        return v
    kv = {}
    for _ in range(n_kv):
        k = read_str()
        f.seek(off); (t,) = struct.unpack("<I", f.read(4)); off += 4
        kv[k] = read_val(t)
    tensors = []
    total_elems = 0
    type_counter = Counter()
    type_elems = Counter()
    for _ in range(n_tensors):
        name = read_str()
        f.seek(off); (nd,) = struct.unpack("<I", f.read(4)); off += 4
        dims = []
        for _ in range(nd):
            f.seek(off); (d,) = struct.unpack("<Q", f.read(8)); off += 8
            dims.append(d)
        f.seek(off); (tt,) = struct.unpack("<I", f.read(4)); off += 4
        f.seek(off); (offset,) = struct.unpack("<Q", f.read(8)); off += 8
        elems = 1
        for d in dims: elems *= d
        tname = GGML[tt] if tt < len(GGML) else f"TYPE_{tt}"
        tensors.append({"name": name, "dims": dims, "type": tname, "type_id": tt, "elems": elems, "offset": offset})
        total_elems += elems
        type_counter[tname] += 1
        type_elems[tname] += elems

out = {
    "file": path, "version": version, "n_tensors_declared": n_tensors, "n_kv": n_kv,
    "metadata": {k: (v if not isinstance(v, list) or len(str(v)) < 500 else str(v)[:500]) for k, v in kv.items()},
    "total_tensor_elements": total_elems,
    "tensor_type_counts": dict(type_counter),
    "tensor_type_elements": dict(type_elems),
    "tensors": tensors,
}
with open(sys.argv[2], "w") as g:
    json.dump(out, g, ensure_ascii=False, indent=1, default=str)
print("tensors:", len(tensors), "total_elems:", total_elems)
print("types:", dict(type_counter))
for k in sorted(kv):
    v = kv[k]
    print(k, "=", str(v)[:200])
