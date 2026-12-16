import struct, json, os, csv
TYPES={0:'F32',1:'F16',2:'Q4_0',3:'Q4_1',4:'Q4_2',5:'Q4_3',6:'Q5_0',7:'Q5_1',8:'Q8_0',9:'Q8_1',10:'Q2_K',11:'Q3_K',12:'Q4_K',13:'Q5_K',14:'Q6_K',15:'Q8_K',16:'I8',17:'I16',18:'I32',19:'I64',20:'F64',21:'IQ2_XXS',22:'IQ2_XS',23:'IQ3_XXS',24:'IQ1_S',25:'IQ4_NL',26:'IQ3_S',27:'IQ2_S',28:'IQ1_M',29:'BF16',30:'Q4_0_4_4',31:'Q4_0_4_8',32:'Q4_0_8_8',33:'TQ1_0',34:'TQ2_0',35:'MXFP4'}
class R:
    def __init__(self,b): self.b=b; self.p=0
    def u32(self): v=struct.unpack_from('<I',self.b,self.p)[0]; self.p+=4; return v
    def u64(self): v=struct.unpack_from('<Q',self.b,self.p)[0]; self.p+=8; return v
    def i32(self): v=struct.unpack_from('<i',self.b,self.p)[0]; self.p+=4; return v
    def f32(self): v=struct.unpack_from('<f',self.b,self.p)[0]; self.p+=4; return v
    def f64(self): v=struct.unpack_from('<d',self.b,self.p)[0]; self.p+=8; return v
    def u8(self): v=self.b[self.p]; self.p+=1; return v
    def u16(self): v=struct.unpack_from('<H',self.b,self.p)[0]; self.p+=2; return v
    def i64(self): v=struct.unpack_from('<q',self.b,self.p)[0]; self.p+=8; return v
    def i16(self): v=struct.unpack_from('<h',self.b,self.p)[0]; self.p+=2; return v
    def s(self):
        n=self.u64(); v=self.b[self.p:self.p+n].decode('utf-8','replace'); self.p+=n; return v
    def val(self,t):
        if t==0: return self.u8()
        if t==1: return self.i8() if hasattr(self,'i8') else self.u8()
        if t==2: return self.u16()
        if t==3: return self.i16()
        if t==4: return self.u32()
        if t==5: return self.i32()
        if t==6: return self.f32()
        if t==7: return bool(self.u8())
        if t==8: return self.s()
        if t==9:
            et=self.u32(); n=self.u64()
            return [self.val(et) for _ in range(n)]
        if t==10: return self.u64()
        if t==11: return self.i64()
        if t==12: return self.f64()
        raise ValueError(t)
def parse(path):
    r=R(open(path,'rb').read())
    assert r.b[:4]==b'GGUF'
    r.p=4; ver=r.u32(); nt=r.u64(); nkv=r.u64()
    meta={}
    for _ in range(nkv):
        k=r.s(); t=r.u32(); meta[k]=r.val(t)
    tensors=[]
    for _ in range(nt):
        name=r.s(); nd=r.u32(); dims=[r.u64() for _ in range(nd)]; tt=r.u32(); off=r.u64()
        n=1
        for d in dims: n*=d
        tensors.append({'name':name,'type':TYPES.get(tt,str(tt)),'n':n,'offset':off,'shape':dims})
    align=meta.get('general.alignment',32)
    data_start=(r.p + align-1)//align*align
    return {'version':ver,'meta_alignment':align,'data_start':data_start,'tensors':tensors,'total':sum(t['n'] for t in tensors)}
if __name__=='__main__':
    out={}
    for folder in ['models','headers']:
        for fn in sorted(os.listdir(folder)):
            if fn.endswith('.gguf'):
                info=parse(f'{folder}/{fn}')
                emb=[t for t in info['tensors'] if 'token_embd' in t['name']][0]
                out[fn]={'emb_type':emb['type'],'data_start':info['data_start'],'total':info['total'],'n_tensors':len(info['tensors'])}
                print(fn, out[fn])
    json.dump(out, open('allfiles-census.json','w'), indent=1)
    # bpw with data_start subtracted
    rows=list(csv.DictReader(open('bpw-table.csv')))
    match=0
    for row in rows:
        fn=row['file']; ds=out[fn]['data_start']; total=out[fn]['total']
        recalc=round((int(row['lfs_bytes'])-ds)*8/total,1)
        ok = recalc==float(row['card_bpw'])
        match+=ok
        print(fn, 'ds',ds,'bpw-dataonly',recalc,'card',row['card_bpw'],'OK' if ok else 'MISMATCH')
    print('data-only bpw matches:', match, '/30')
