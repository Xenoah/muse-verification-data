import math, torch, sentencepiece as spm
from transformers import LlamaForCausalLM
torch.set_num_threads(4)
sp = spm.SentencePieceProcessor(model_file='base-model/tokenizer.model')
model = LlamaForCausalLM.from_pretrained('base-model').eval()
def loss_on_text(path, block=512):
    txt=open(path).read()
    ids=sp.encode(txt)
    tot=0.0; n=0
    with torch.no_grad():
        for i in range(0, len(ids)-block+1, block):
            chunk=torch.tensor([ids[i:i+block]])
            out=model(chunk, labels=chunk)
            tot+=out.loss.item()*(block-1); n+=block-1
    return tot/n, n, len(ids)
for p in ['stories3.txt','valid-nosep.txt']:
    l,n,total=loss_on_text(p)
    print(f"{p}: hf_loss={l:.4f} ppl={math.exp(l):.4f} scored_tokens={n} total_tokens={total}")
# per-story loss for first 3 stories of validation sample
txt=open('tinystories-validation-sample.txt').read()
stories=[s for s in txt.split('<|endoftext|>') if s.strip()][:3]
tot=0.0; n=0
with torch.no_grad():
    for s in stories:
        ids=sp.encode(s)+[3]
        chunk=torch.tensor([ids])
        out=model(chunk, labels=chunk)
        tot+=out.loss.item()*(len(ids)-1); n+=len(ids)-1
print(f"stories3 perstory+EOS: loss={tot/n:.4f} ppl={math.exp(tot/n):.4f} tokens={n}")
