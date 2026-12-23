import sys; sys.path=[p for p in sys.path if "dist-packages" not in p]
import os,json,time,subprocess
sys.path.insert(0,os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-065/scripts'))
import numpy as np, onnxruntime as ort
from common import *
wavs=load_wavs(); meta=json.load(open(BASE+'/data/meta.json')); y=np.array([1 if m['label']==0 else 0 for m in meta])
sessions={}
def sess(name,threads=4):
 if name not in sessions:
  so=ort.SessionOptions(); so.intra_op_num_threads=threads; so.inter_op_num_threads=1
  sessions[name]=ort.InferenceSession(f'{BASE}/model/onnx/{name}',so,providers=['CPUExecutionProvider'])
 return sessions[name]
def infer(name,clips,normalize=True):
 s=sess(name); out=[]
 for c in clips:
  x=norm(c) if normalize else c.astype(np.float32)
  out.append(s.run(None,{'input_values':x[None,:]})[0][0])
 return np.array(out)
def save(key,arr):
 p=BASE+'/logs/probe_logits.json'; d=json.load(open(p)) if os.path.exists(p) else {}; d[key]=arr.tolist() if hasattr(arr,'tolist') else arr; json.dump(d,open(p,'w'))
if __name__=='__main__' and sys.argv[1]=='unnorm':
 idx=list(range(0,800,25))[:32]
 for sec in [4.0,1.0]:
  clips=[clip(wavs[i],sec) for i in idx]
  print('rms median',float(np.median([np.sqrt(np.mean(c*c)) for c in clips])),'peak med',float(np.median([np.max(np.abs(c)) for c in clips])))
  a=infer('model.onnx',clips,False); b=infer('model_quantized.onnx',clips,False); c=infer('model_fp16.onnx',clips,False)
  save(f'unnorm_fp32_{sec}',a);save(f'unnorm_int8_{sec}',b);save(f'unnorm_fp16_{sec}',c)
  for n,x in [('int8',b),('fp16',c)]:
   dp=np.abs(softmax(a)-softmax(x)); print(sec,n,'unnorm argmax',float((a.argmax(1)==x.argmax(1)).mean()),'maxDp',float(dp.max()),'meanDp',float(dp.mean()),'maxDlogit',float(np.abs(a-x).max()))
  print(sec,'unnorm p_fake',np.round(softmax(a)[:,0],4).tolist())

def subset_idx():
 out=[]
 for lab in [0,1]: out += list(np.where(y==lab)[0][::4][:100])
 return sorted(int(i) for i in out)
def transcode(i,codec):
 os.makedirs(f'{BASE}/data/{codec}',exist_ok=True); dst=f'{BASE}/data/{codec}/{i:04d}.f32'
 if os.path.exists(dst): return np.fromfile(dst,dtype=np.float32)
 src=f'{BASE}/data/flac/{i:04d}.flac'; mid=f'/tmp/mid065_{codec}_{i}'
 if codec=='mulaw_8k': mid+='.wav'; c=['ffmpeg','-y','-loglevel','error','-i',src,'-ac','1','-ar','8000','-af','highpass=f=300,lowpass=f=3400','-c:a','pcm_mulaw',mid]
 elif codec=='opus_12k': mid+='.ogg'; c=['ffmpeg','-y','-loglevel','error','-i',src,'-ac','1','-ar','16000','-c:a','libopus','-b:a','12k',mid]
 elif codec=='mp3_32k': mid+='.mp3'; c=['ffmpeg','-y','-loglevel','error','-i',src,'-ac','1','-ar','16000','-c:a','libmp3lame','-b:a','32k',mid]
 subprocess.run(c,check=True)
 subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mid,'-ac','1','-ar','16000','-f','f32le',dst],check=True)
 os.unlink(mid); return np.fromfile(dst,dtype=np.float32)
if __name__=='__main__' and sys.argv[1]=='all':
 idx=subset_idx(); save('subset_idx',idx)
 # windows full
 for key,sec,mode in [('fp32_head1',1.0,'head'),('fp32_head2',2.0,'head'),('fp32_tail4',4.0,'tail')]:
  t0=time.time(); a=infer('model.onnx',[clip(w,sec,mode) for w in wavs]); save(key,a); print(key,metrics(y,softmax(a)[:,0]),round(time.time()-t0,1),flush=True)
 # codecs subset
 for codec in ['mulaw_8k','opus_12k','mp3_32k']:
  t0=time.time(); clips=[clip(transcode(i,codec),4.0) for i in idx]; a=infer('model.onnx',clips); save('codec_'+codec,a)
  print(codec,metrics(y[idx],softmax(a)[:,0]),round(time.time()-t0,1),flush=True)
 # splices: pair kth real/fake in subset, 4s total, fake fractions .25 .5 .75 (fake segment from its start, real remainder from corresponding offset)
 reals=[i for i in idx if y[i]==0]; fakes=[i for i in idx if y[i]==1]
 for frac in [.25,.5,.75]:
  clips=[]
  for r,f in zip(reals,fakes):
   R=clip(wavs[r],4.0); F=clip(wavs[f],4.0); L=min(len(R),len(F),64000); R=np.pad(R,(0,64000-len(R))); F=np.pad(F,(0,64000-len(F))); k=int(64000*frac)
   clips.append(np.r_[R[:64000-k],F[64000-k:]].astype(np.float32))
  a=infer('model.onnx',clips); save(f'splice_fake{frac}',a); p=softmax(a)[:,0]
  print('splice fake frac',frac,'p med',round(float(np.median(p)),4),'alarm .5',round(float((p>=.5).mean()),3),'alarm .2296raw',round(float((p>=.2296).mean()),3),'p q25/75',np.round(np.percentile(p,[25,75]),4).tolist(),flush=True)
 # edge inputs 4s
 rng=np.random.default_rng(65); t=np.arange(64000)/16000
 edges={'silence':np.zeros(64000,np.float32),'white_noise':rng.standard_normal(64000).astype(np.float32)*.1,
 'sine220':(np.sin(2*np.pi*220*t)*.5).astype(np.float32),'sine1000':(np.sin(2*np.pi*1000*t)*.5).astype(np.float32),
 'dc':np.full(64000,.5,np.float32),'clicks':np.array([1.0 if i%4000==0 else 0 for i in range(64000)],np.float32)}
 a=infer('model.onnx',list(edges.values())); save('edges',a); save('edge_names',list(edges))
 print('edges p_fake',{k:round(float(v),6) for k,v in zip(edges,softmax(a)[:,0])})
 # gain invariance normalized: subset first 32 x0.01,x10 (normalization should erase)
 for g in [.01,10.0]:
  a=infer('model.onnx',[clip(wavs[i],4.0)*g for i in idx[:32]]); save(f'gain{g}',a); print('gain',g,'done',flush=True)
