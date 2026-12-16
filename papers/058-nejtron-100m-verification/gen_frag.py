import torch, sentencepiece as spm
from transformers import LlamaForCausalLM
torch.set_num_threads(4)
sp = spm.SentencePieceProcessor(model_file='base-model/tokenizer.model')
model = LlamaForCausalLM.from_pretrained('base-model').eval()
s=open('one-story.txt').read()
ids=torch.tensor([sp.encode(s)])
with torch.no_grad():
    out=model.generate(ids, max_new_tokens=40, do_sample=False, eos_token_id=3, pad_token_id=3)
print(sp.decode(out[0].tolist()[ids.shape[1]:]))
