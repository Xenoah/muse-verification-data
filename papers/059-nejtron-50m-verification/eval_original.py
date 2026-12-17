import math, json, sys
import torch, sentencepiece as spm
from transformers import LlamaForCausalLM

torch.set_num_threads(4)
sp = spm.SentencePieceProcessor(model_file='base-model/tokenizer.model')
model = LlamaForCausalLM.from_pretrained('base-model').eval()
print("params:", sum(p.numel() for p in model.parameters()))

def story_ids(path):
    txt = open(path).read()
    stories = txt.split('<|endoftext|>')
    stories = [s for s in stories if s.strip()]
    seqs = []
    for s in stories:
        ids = sp.encode(s) + [3]
        seqs.append(ids)
    return seqs

@torch.no_grad()
def loss_packed(seqs, block=512):
    stream = [i for s in seqs for i in s]
    tot_nll = 0.0; tot_tok = 0
    for i in range(0, len(stream)-block+1, block):
        chunk = torch.tensor([stream[i:i+block]])
        out = model(chunk, labels=chunk)
        tot_nll += out.loss.item() * (block-1); tot_tok += block-1
    return tot_nll/tot_tok, tot_tok

@torch.no_grad()
def loss_perstory(seqs):
    tot_nll=0.0; tot_tok=0
    for ids in seqs:
        if len(ids)<2: continue
        chunk = torch.tensor([ids])
        out = model(chunk, labels=chunk)
        tot_nll += out.loss.item()*(len(ids)-1); tot_tok += len(ids)-1
    return tot_nll/tot_tok, tot_tok

for name, path in [('validation','tinystories-validation-sample.txt'), ('train','tinystories-train-sample.txt')]:
    seqs = story_ids(path)
    lp, tp = loss_packed(seqs)
    ls, ts = loss_perstory(seqs)
    print(f"{name}: stories={len(seqs)} packed_loss={lp:.4f} ppl={math.exp(lp):.4f} tokens={tp} | perstory_loss={ls:.4f} ppl={math.exp(ls):.4f} tokens={ts}")
    # tokenization sanity: sp tokens for the packed stream
    print(f"{name}: sp total tokens (incl eos) = {sum(len(s) for s in seqs)}")
