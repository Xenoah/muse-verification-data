import os,sys,traceback
os.environ['HF_HUB_OFFLINE']='1'; os.environ['TRANSFORMERS_OFFLINE']='1'
base=os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064')
import transformers, torch
print('transformers',transformers.__version__,'torch',torch.__version__,'python',sys.version)
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
for name,fn in [
 ('AutoConfig',lambda: AutoConfig.from_pretrained(base)),
 ('AutoConfig trust_remote_code',lambda: AutoConfig.from_pretrained(base,trust_remote_code=True)),
 ('AutoModelForCausalLM',lambda: AutoModelForCausalLM.from_pretrained(base)),
 ('AutoModelForCausalLM trust_remote_code',lambda: AutoModelForCausalLM.from_pretrained(base,trust_remote_code=True)),
 ('AutoTokenizer',lambda: AutoTokenizer.from_pretrained(base)),
]:
 print('\n=====',name)
 try:
  r=fn(); print('OK',type(r),r if 'Tokenizer' in name else '')
  if 'Tokenizer' in name:
   print('chat_template=',repr(r.chat_template))
   print('render user:',repr(r.apply_chat_template([{'role':'user','content':'hello'}],tokenize=False,add_generation_prompt=True)))
   print('render system+user:',repr(r.apply_chat_template([{'role':'system','content':'You are Pip.'},{'role':'user','content':'Who are you?'}],tokenize=False,add_generation_prompt=True)))
   print('encode hello',r('hello')['input_ids'],'model_max_length',r.model_max_length,'eos',r.eos_token,r.eos_token_id,'bos',r.bos_token,r.bos_token_id,'pad',r.pad_token,r.pad_token_id)
 except Exception:
  traceback.print_exc()
