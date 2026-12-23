import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
import pyarrow.parquet as pq, json, os, subprocess, collections
import numpy as np
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065')
t=pq.read_table(base+'/data/ood_kokoro_test-00000.parquet')
print(t.schema); print('rows',t.num_rows)
d=t.to_pylist()
print(collections.Counter((r['label'],r['label_text'],r['generator'],r['codec'],r['language']) for r in d))
print('first keys', {k:(type(v).__name__, str(v)[:120]) for k,v in d[0].items() if k!='audio'})
a=d[0]['audio']; print('audio keys', a.keys() if isinstance(a,dict) else type(a))
if isinstance(a,dict): print({k:(len(v) if isinstance(v,bytes) else v) for k,v in a.items()})
durs=[r['duration_s'] for r in d]
for lab in (0,1):
    x=np.array([r['duration_s'] for r in d if r['label']==lab])
    print('label',lab,'n',len(x),'dur min/med/max',x.min(),np.median(x),x.max(),'mean',round(float(x.mean()),3))
os.makedirs(base+'/data/flac',exist_ok=True)
meta=[]
for i,r in enumerate(d):
    b=r['audio']['bytes'] if isinstance(r['audio'],dict) else r['audio']
    p=f"{base}/data/flac/{i:04d}.flac"
    open(p,'wb').write(b)
    meta.append({k:r[k] for k in ('id','label','label_text','generator','codec','language','duration_s','source_license')}|{'idx':i,'flac_bytes':len(b)})
json.dump(meta,open(base+'/data/meta.json','w'),ensure_ascii=False,indent=1)
print('wrote flacs',len(meta))
# decode all to raw f32 16k mono via ffmpeg
os.makedirs(base+'/data/raw',exist_ok=True)
lens=[]
for i in range(len(d)):
    out=f"{base}/data/raw/{i:04d}.f32"
    subprocess.run(['ffmpeg','-v','error','-y','-i',f"{base}/data/flac/{i:04d}.flac",'-ac','1','-ar','16000','-f','f32le',out],check=True)
    lens.append(os.path.getsize(out)//4)
lens=np.array(lens); print('decoded samples min/med/max',lens.min(),int(np.median(lens)),lens.max())
json.dump(lens.tolist(),open(base+'/data/lens.json','w'))
for lab in (0,1):
    m=np.array([r['label']==lab for r in d])
    print('label',lab,'sec min/med/max',round(lens[m].min()/16000,2),round(float(np.median(lens[m]))/16000,2),round(lens[m].max()/16000,2),
          'clips>=4s',int((lens[m]>=64000).sum()),'clips<0.5s',int((lens[m]<8000).sum()))
