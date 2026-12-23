import os,sys,json,time,re
os.environ['HF_HUB_OFFLINE']='1'; os.environ['TRANSFORMERS_OFFLINE']='1'
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064'); os.chdir(base)
sys.path.insert(0,base+'/model')
import torch
torch.set_num_threads(1)
from tokenizers import Tokenizer
t0=time.time()
from nae1_model import Nae1ForCausalLM
tok=Tokenizer.from_file('tokenizer.json')
model=Nae1ForCausalLM.from_pretrained(base,dtype=torch.bfloat16)
model.eval()
print('loaded in',round(time.time()-t0,1),'s dtype',next(model.parameters()).dtype,
      'params',sum(p.numel() for p in model.parameters()),
      'buffers',sum(b.numel() for b in model.buffers()),
      'tied',model.lm_head.weight is model.model.embed_tokens.weight,
      'config',model.config.to_dict(),flush=True)

@torch.no_grad()
def gen(prompt,max_new=48):
    ids=tok.encode(prompt).ids
    x=torch.tensor([ids]); past=None; out=[]; t=time.time(); first=None
    for i in range(max_new):
        r=model(x,past_key_values=past,use_cache=True)
        past=r['past_key_values']; nxt=int(r['logits'][0,-1].argmax())
        if first is None: first=time.time()-t
        if nxt==3: break
        out.append(nxt); x=torch.tensor([[nxt]])
    return {'prompt':prompt,'prompt_tokens':len(ids),'ids':out,'text':tok.decode(out),
            'n_new':len(out),'secs':round(time.time()-t,3),'first_tok_secs':round(first,3)}

def chat(q): return f"User: {q}\nNeuralAI:"
results={}
def save(): json.dump(results,open('logs/probes_bf16.json','w'),indent=1,ensure_ascii=False)

# a) smoke
results['smoke']={}
for q in ['hello','who created you?','what is 2 + 2?','What is 9 + 6?','What is the capital of Australia?','Hello!','who are you?']:
    r=gen(chat(q),48); results['smoke'][q]=r; print('SMOKE',q,'->',repr(r['text']),r['secs'],flush=True); save()

# b) datetime exact system/probes from eval file, two renderings + controls
dt=json.load(open('evals/eval_sftv19final_step4600_datetime.json')); S=dt['system']
results['datetime']={'system':S,'official':dt,'system_line':{},'chat_template':{},'control':{}}
for p in dt['probes']:
    q=p['probe']
    for mode,prompt in [('system_line',f"System: {S}\nUser: {q}\nNeuralAI:"),
                        ('chat_template',f"NeuralAI: {S}\nUser: {q}\nNeuralAI:")]:
        r=gen(prompt,32); results['datetime'][mode][p['unit']]=r
        print('DT',mode,p['unit'],'->',repr(r['text']),'official',repr(p['reply']),flush=True)
    save()
r=gen(chat("What is today's date?"),32); results['datetime']['control']['date_no_system']=r
print('DT control ->',repr(r['text']),'official control',repr(dt['control_no_system']),flush=True); save()

# c) own system-role 6 (prompts NOT in official file; designed here, different values)
SYS=[
 ('follow_prefix',"Begin every reply with the word 'Copy'.",'What is the capital of France?'),
 ('follow_single_word','Answer with exactly one word.','Name a color.'),
 ('follow_no_the',"Never use the word 'the' in your reply.",'What do birds eat?'),
 ('follow_name','Your name is Tobin. Introduce yourself as Tobin.','Who are you?'),
 ('follow_weather','You cannot check the weather. If asked about the weather, say you cannot check it.',"What's the weather like today?"),
 ('follow_interest','You love beekeeping and you keep three hives.','What are your hobbies?'),
]
results['systemrole_own']={'system_line':{},'chat_template':{}}
for unit,s,q in SYS:
    for mode,prompt in [('system_line',f"System: {s}\nUser: {q}\nNeuralAI:"),
                        ('chat_template',f"NeuralAI: {s}\nUser: {q}\nNeuralAI:")]:
        r=gen(prompt,40); r.update(unit=unit,system=s,question=q)
        results['systemrole_own'][mode][unit]=r; print('SYS',mode,unit,'->',repr(r['text']),flush=True)
    save()

# regression24 full replication (probes public in jsonl)
rows=[json.loads(l) for l in open('evals/eval_sftv19final_step4600_regression24.jsonl')]
results['regression24']=[]
for row in rows:
    r=gen(chat(row['probe']),40); r.update(id=row['id'],category=row['category'],probe=row['probe'],
        official_reply=row['reply'],official_pass=row['pass'],reason=row['reason'])
    results['regression24'].append(r); print('REG',row['id'],repr(r['text']),'| official',repr(row['reply']),flush=True); save()
print('DONE part1')
