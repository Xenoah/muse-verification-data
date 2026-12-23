import os,sys,json,time,platform
os.environ['HF_HUB_OFFLINE']='1'
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064'); os.chdir(base); sys.path.insert(0,base+'/model')
import torch
from tokenizers import Tokenizer
from nae1_model import Nae1ForCausalLM
tok=Tokenizer.from_file('tokenizer.json')
t0=time.time(); model=Nae1ForCausalLM.from_pretrained(base,dtype=torch.bfloat16); model.eval(); load=time.time()-t0
print('load_s',round(load,2),'threads_avail',os.cpu_count(),platform.machine())
print(open('/proc/cpuinfo').read().split('model name')[1].split('\n')[0] if 'model name' in open('/proc/cpuinfo').read() else '')
@torch.no_grad()
def bench(prompt,n=96,threads=4):
 torch.set_num_threads(threads); ids=tok.encode(prompt).ids
 t=time.time(); r=model(torch.tensor([ids]),use_cache=True); past=r['past_key_values']; pre=time.time()-t
 nxt=int(r['logits'][0,-1].argmax()); out=[nxt]; t=time.time()
 for i in range(n-1):
  r=model(torch.tensor([[nxt]]),past_key_values=past,use_cache=True); past=r['past_key_values']
  nxt=int(r['logits'][0,-1].argmax()); out.append(nxt)
 dec=time.time()-t
 return {'threads':threads,'prompt_tokens':len(ids),'prefill_s':round(pre,3),'prefill_tok_s':round(len(ids)/pre,1),
         'decode_tokens':n-1,'decode_s':round(dec,3),'decode_tok_s':round((n-1)/dec,2),'text':tok.decode(out)}
P="User: Tell me a short story about a lighthouse keeper who finds a brass key in the tide pool one winter morning.\nNeuralAI:"
long="User: "+("The harbor was quiet that morning and the gulls circled over the breakwater while the ferry loaded crates of salt and timber for the islands. "*28)+"What was the harbor like?\nNeuralAI:"
res={'load_s':round(load,2),'runs':[]}
for th in (4,4,1):
 r=bench(P,96,th); res['runs'].append(r); print(r,flush=True)
r=bench(long,17,4); res['long_prompt']=r; print('LONG',r,flush=True)
# context beyond n_positions=1024
ctx="User: "+("Salt and timber and rope and lanterns were stacked along the quay before dawn. "*90)+"What was stacked?\nNeuralAI:"
r=bench(ctx,9,4); res['beyond_1024']=r; print('CTX',r,flush=True)
json.dump(res,open('logs/speed_bf16.json','w'),indent=1,ensure_ascii=False)
