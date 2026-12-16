import torch, sentencepiece as spm
from transformers import LlamaForCausalLM
torch.set_num_threads(4)
sp = spm.SentencePieceProcessor(model_file='base-model/tokenizer.model')
model = LlamaForCausalLM.from_pretrained('base-model').eval()
ids = torch.tensor([sp.encode("Once upon a time")])
print("prompt ids:", ids.tolist(), [sp.id_to_piece(i) for i in ids[0].tolist()])
with torch.no_grad():
    out = model.generate(ids, max_new_tokens=200, do_sample=False, eos_token_id=3, pad_token_id=3)
print("GREEDY ORIGINAL:")
print(sp.decode(out[0].tolist()))
# also first-token logits top5 for prompt
with torch.no_grad():
    logits = model(ids).logits[0,-1]
top = torch.topk(logits, 5)
for v,i in zip(top.values.tolist(), top.indices.tolist()):
    print("next-token cand:", i, sp.id_to_piece(i), round(v,3))
