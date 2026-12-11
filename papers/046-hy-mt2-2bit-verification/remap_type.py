#!/usr/bin/env python3
"""Copy a GGUF and remap tensor type_id 43 -> 40 in the tensor-info entries only.
Data section is copied byte-for-byte. Used to test whether the Arm file's type-43
tensors follow the PR #19357 Q2_0C block layout (130 bytes / 512 elems)."""
import struct, sys, shutil

src, dst = sys.argv[1], sys.argv[2]
shutil.copyfile(src, dst)
f = open(dst, "r+b")
magic, version, n_tensors, n_kv = struct.unpack("<4sIQQ", f.read(24))
assert magic == b"GGUF"
off = 24

def read_str():
    global off
    f.seek(off); (n,) = struct.unpack("<Q", f.read(8)); off += 8
    s = f.read(n); off += n
    return s

def skip_val(t):
    global off
    sizes = {0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
    if t == 8:
        read_str(); return
    if t == 9:
        f.seek(off); et, = struct.unpack("<I", f.read(4)); off += 4
        f.seek(off); cnt, = struct.unpack("<Q", f.read(8)); off += 8
        for _ in range(cnt): skip_val(et)
        return
    f.seek(off + sizes[t]); off += sizes[t]

for _ in range(n_kv):
    read_str()
    f.seek(off); (t,) = struct.unpack("<I", f.read(4)); off += 4
    skip_val(t)

patched = 0
for _ in range(n_tensors):
    read_str()
    f.seek(off); (nd,) = struct.unpack("<I", f.read(4)); off += 4 + 8*nd
    f.seek(off); (tt,) = struct.unpack("<I", f.read(4))
    if tt == 43:
        f.seek(off); f.write(struct.pack("<I", 40)); patched += 1
    off += 4 + 8  # type + offset fields
f.close()
print("patched tensors:", patched)
