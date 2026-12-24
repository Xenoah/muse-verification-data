import json, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(2)
tok=AutoTokenizer.from_pretrained("model")
m=AutoModelForCausalLM.from_pretrained("model", dtype=torch.bfloat16); m.eval()
SYS="""Ferramentas disponíveis:
- calculadora(expressao): faz contas exatas
- clima(cidade): tempo agora e previsão do dia na cidade
- buscar_web(consulta): pesquisa na internet
Para usar uma ferramenta, escreva <|chamada|>nome(argumento="valor")<|/chamada|>. Pode chamar mais de uma, uma por linha. Use só quando precisar."""
def run(msgs):
    x=tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad(): y=m.generate(**x, max_new_tokens=120, do_sample=False)
    return tok.decode(y[0][x["input_ids"].shape[1]:], skip_special_tokens=False)
out={}
out["weather_fortaleza"]=run([{"role":"system","content":SYS},{"role":"user","content":"Como está o tempo em Fortaleza?"}])
out["weather_saopaulo"]=run([{"role":"system","content":SYS},{"role":"user","content":"Vai chover hoje em São Paulo?"}])
out["calc_other"]=run([{"role":"system","content":SYS},{"role":"user","content":"Quanto é 128 dividido por 8?"}])
for k,v in out.items(): print("###",k); print(v)
json.dump(out, open("data/probes2.json","w"), ensure_ascii=False, indent=1)
