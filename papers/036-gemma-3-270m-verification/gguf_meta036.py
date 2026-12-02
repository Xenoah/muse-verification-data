import struct, json, sys, os
# Pure-python GGUF header/metadata reader: parses key-value metadata and tensor
# descriptors only. Does not execute or load any code from the file.
path = sys.argv[1]
f = open(path, 'rb')
magic = f.read(4); assert magic == b'GGUF', magic
version, n_tensors, n_kv = struct.unpack('<IQQ', f.read(20))
def read_str():
    n = struct.unpack('<Q', f.read(8))[0]
    return f.read(n).decode('utf-8', 'replace')
TYPES = {0:'u8',1:'i8',2:'u16',3:'i16',4:'u32',5:'i32',6:'f32',7:'bool',8:'str',9:'arr',10:'u64',11:'i64',12:'f64'}
def read_val(t):
    if t==0: return struct.unpack('<B', f.read(1))[0]
    if t==1: return struct.unpack('<b', f.read(1))[0]
    if t==2: return struct.unpack('<H', f.read(2))[0]
    if t==3: return struct.unpack('<h', f.read(2))[0]
    if t==4: return struct.unpack('<I', f.read(4))[0]
    if t==5: return struct.unpack('<i', f.read(4))[0]
    if t==6: return struct.unpack('<f', f.read(4))[0]
    if t==7: return struct.unpack('<B', f.read(1))[0] != 0
    if t==8: return read_str()
    if t==9:
        et = struct.unpack('<I', f.read(4))[0]; n = struct.unpack('<Q', f.read(8))[0]
        return [read_val(et) for _ in range(n)]
    if t==10: return struct.unpack('<Q', f.read(8))[0]
    if t==11: return struct.unpack('<q', f.read(8))[0]
    if t==12: return struct.unpack('<d', f.read(8))[0]
meta = {}
for _ in range(n_kv):
    k = read_str(); t = struct.unpack('<I', f.read(4))[0]
    v = read_val(t)
    if isinstance(v, list) and len(v) > 24: v = v[:24] + ['...truncated', len(v)]
    meta[k] = v
# tensor descriptors
GGML = {0:'F32',1:'F16',2:'Q4_0',3:'Q4_1',6:'Q5_0',7:'Q5_1',8:'Q8_0',9:'Q8_1',10:'Q2_K',11:'Q3_K',12:'Q4_K',13:'Q5_K',14:'Q6_K',15:'Q8_K',16:'IQ2_XXS',17:'IQ2_XS',18:'IQ3_XXS',19:'IQ1_S',20:'IQ4_NL',21:'IQ3_S',22:'IQ2_S',23:'IQ4_XS',24:'I8',25:'I16',26:'I32',27:'I64',28:'F64',29:'IQ1_M',30:'BF16',31:'Q4_0_4_4',34:'IQ4_NL_4_4'}
BLOCK = {'F32':(1,4),'F16':(1,2),'BF16':(1,2),'Q4_0':(32,18),'Q4_1':(32,20),'Q5_0':(32,22),'Q5_1':(32,24),'Q8_0':(32,34),'Q8_1':(32,36),'Q2_K':(256,84),'Q3_K':(256,110),'Q4_K':(256,144),'Q5_K':(256,176),'Q6_K':(256,210),'Q8_K':(256,292),'I8':(1,1),'I16':(1,2),'I32':(1,4),'I64':(1,8),'F64':(1,8)}
total_elems = 0; total_tbytes = 0; type_counts = {}
for _ in range(n_tensors):
    name = read_str(); nd = struct.unpack('<I', f.read(4))[0]
    dims = struct.unpack('<'+'Q'*nd, f.read(8*nd))
    tt = struct.unpack('<I', f.read(4))[0]; off = struct.unpack('<Q', f.read(8))[0]
    tname = GGML.get(tt, f'type{tt}')
    elems = 1
    for d in dims: elems *= d
    total_elems += elems
    if tname in BLOCK:
        bs, ts = BLOCK[tname]; total_tbytes += (elems//bs)*ts
    type_counts[tname] = type_counts.get(tname, 0) + 1
out = {'file': os.path.basename(path), 'file_size': os.path.getsize(path),
       'gguf_version': version, 'n_tensors': n_tensors, 'total_elements': total_elems,
       'tensor_payload_bytes_est': total_tbytes, 'tensor_type_counts': type_counts, 'metadata': meta}
print(json.dumps(out, indent=1, ensure_ascii=False))
