import json,os
os.chdir(os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064'))
from tokenizers import Tokenizer
t=Tokenizer.from_file('tokenizer.json')
out={}
def show(s):
 e=t.encode(s)
 rows=[{'id':i,'tok':tk,'offset':o,'text':s[o[0]:o[1]]} for i,tk,o in zip(e.ids,e.tokens,e.offsets)]
 print(repr(s)); [print(' ',r) for r in rows]; return rows
out['vocab_size']=t.get_vocab_size(); print('vocab',out['vocab_size'])
print('id4776 token=',repr(t.id_to_token(4776)),'decode=',repr(t.decode([4776])))
for i in range(6): print(i,repr(t.id_to_token(i)),repr(t.decode([i])))
cases={}
for s in [' »','»',' » search("x")','NeuralAI:','NeuralAI: ','NeuralAI: » search("Zorvath Lantern Festival date")',
          'User: hello\nNeuralAI:','User: hello\nNeuralAI: ','User: hello\nNeuralAI: » search("x")\n',
          "User: hello\nNeuralAI: Hey, I'm NeuralAI — how can I help you today?\n"]:
 cases[s]=show(s)
a=t.encode('User: hello\nNeuralAI:').ids; b=t.encode('User: hello\nNeuralAI: » search("x")\n').ids
c=t.encode('User: hello\nNeuralAI: ').ids
print('prompt_no_space is true prefix of training:',b[:len(a)]==a,'next id',b[len(a)])
print('prompt_trailing_space ids',c,'is prefix:',b[:len(c)]==c)
# mask bug demo with public build_sft_notebook logic
import re
text='User: What do the sources say?\nNeuralAI: » search("x")\n<<tool name="search" query="x">>body fact<</tool>>\nAnswer.\n'
e=t.encode(text); hdr=re.search(r'(?m)^NeuralAI: ',text)
print('header span',hdr.span(),'assistant span starts',hdr.end())
for i,tk,o in zip(e.ids,e.tokens,e.offsets):
 sup = hdr.end()<=o[0]
 print(i,repr(tk),o,'SUP' if sup else 'masked-by-span',repr(text[o[0]:o[1]]))
json.dump({'vocab':out['vocab_size'],'id4776':t.id_to_token(4776),'cases':cases,
 'prefix_no_space':b[:len(a)]==a,'prefix_trailing_space':b[:len(c)]==c,
 'prompt_ids':a,'training_ids':b},open('logs/tokenizer_check.json','w'),indent=1,ensure_ascii=False)
