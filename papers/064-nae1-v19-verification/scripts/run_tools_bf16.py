import os,sys,json,time,re
os.environ['HF_HUB_OFFLINE']='1'; os.environ['TRANSFORMERS_OFFLINE']='1'
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064'); os.chdir(base)
sys.path.insert(0,base+'/model'); sys.path.insert(0,base+'/scripts')
import torch; torch.set_num_threads(1)
from tokenizers import Tokenizer
from nae1_model import Nae1ForCausalLM
from tool_tasks import TASKS
tok=Tokenizer.from_file('tokenizer.json'); model=Nae1ForCausalLM.from_pretrained(base,dtype=torch.bfloat16); model.eval()
CALL=re.compile(r'^\s*»\s*(?P<name>[a-z_]+)\(\s*"(?P<arg>[^"]*)"\s*\)\s*$',re.M)  # official tool_protocol.py regex
@torch.no_grad()
def gen(prompt,max_new=48):
    ids=tok.encode(prompt).ids; x=torch.tensor([ids]); past=None; out=[]; t=time.time()
    for i in range(max_new):
        r=model(x,past_key_values=past,use_cache=True); past=r['past_key_values']
        nxt=int(r['logits'][0,-1].argmax())
        if nxt==3: break
        out.append(nxt); x=torch.tensor([[nxt]])
    return {'prompt':prompt,'prompt_tokens':len(ids),'ids':out,'text':tok.decode(out),'n_new':len(out),'secs':round(time.time()-t,3)}
rows=[]
for i,(tool,q,arg,key,body,fact) in enumerate(TASKS):
    a=gen(f"User: {q}\nNeuralAI:",40)
    m=CALL.search(a['text'])
    any_call=bool(m and m.group('name') in ('search','fetch','read_file'))
    tool_ok=bool(m and m.group('name')==tool)
    arg_ok=bool(m and key in m.group('arg').lower())
    block=f'<<tool name="{tool}" query="{arg}">>{body}<</tool>>'
    # phase B canonical (official gen_sft_data layout: build_prompt + call + \n + block + \n)
    b=gen(f'User: {q}\nNeuralAI: » {tool}("{arg}")\n{block}\n',48)
    grounded=fact.lower() in b['text'].lower()
    # phase B' using model's own emitted call when valid
    b2=None; g2=None
    if any_call:
        call_line=a['text'].split('\n')[0].strip()
        b2=gen(f'User: {q}\nNeuralAI: {call_line}\n{block}\n',48); g2=fact.lower() in b2['text'].lower()
    row={'i':i,'tool':tool,'question':q,'canonical_arg':arg,'key':key,'body':body,'fact':fact,
         'out_a':a,'any_call':any_call,'tool_ok':tool_ok,'arg_ok':arg_ok,'call_ok_strict':tool_ok and arg_ok,
         'emitted':(m.group(0).strip() if m else None),'out_b_canonical':b,'grounded_canonical':grounded,
         'out_b_owncall':b2,'grounded_owncall':g2,
         'score_strict':0.5*(tool_ok and arg_ok)+0.5*grounded,'score_anycall':0.5*any_call+0.5*grounded}
    rows.append(row)
    print(i,tool,'call',any_call,tool_ok,arg_ok,'grounded',grounded,g2,'|',repr(a['text'][:90]),'||',repr(b['text'][:120]),flush=True)
    json.dump(rows,open('logs/tool_probe_bf16.json','w'),indent=1,ensure_ascii=False)
import collections
s={'n':len(rows),'any_call':sum(r['any_call'] for r in rows),'tool_ok':sum(r['tool_ok'] for r in rows),
   'strict':sum(r['call_ok_strict'] for r in rows),'grounded_canonical':sum(r['grounded_canonical'] for r in rows),
   'grounded_owncall':sum(bool(r['grounded_owncall']) for r in rows),
   'score_strict':sum(r['score_strict'] for r in rows),'score_anycall':sum(r['score_anycall'] for r in rows),
   'per_tool':{t:{'n':sum(r['tool']==t for r in rows),'strict':sum(r['call_ok_strict'] for r in rows if r['tool']==t),
                  'grounded':sum(r['grounded_canonical'] for r in rows if r['tool']==t)} for t in ('search','fetch','read_file')}}
print('SUMMARY',json.dumps(s)); json.dump(s,open('logs/tool_summary_bf16.json','w'),indent=1)
