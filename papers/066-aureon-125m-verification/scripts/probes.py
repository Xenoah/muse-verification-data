import json, time, resource, sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

torch.set_num_threads(2)
MDIR = "model"
tok = AutoTokenizer.from_pretrained(MDIR)
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(MDIR, dtype=torch.bfloat16)
model.eval()
load_s = time.time() - t0
print(f"load_s={load_s:.2f} params={sum(p.numel() for p in model.parameters())}")

SYS_TOOLS = """Ferramentas disponíveis:
- calculadora(expressao): faz contas exatas
- clima(cidade): tempo agora e previsão do dia na cidade
- buscar_web(consulta): pesquisa na internet
Para usar uma ferramenta, escreva <|chamada|>nome(argumento="valor")<|/chamada|>. Pode chamar mais de uma, uma por linha. Use só quando precisar."""

def run(messages, max_new=120, greedy=True, seed=None):
    x = tok.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    kw = dict(max_new_tokens=max_new)
    if greedy:
        kw.update(do_sample=False)
    else:
        kw.update(do_sample=True, temperature=0.6, top_p=0.9, repetition_penalty=1.1)
        torch.manual_seed(seed)
    t = time.time()
    with torch.no_grad():
        y = model.generate(**x, **kw)
    dt = time.time() - t
    n_in = x["input_ids"].shape[1]
    n_out = y.shape[1] - n_in
    txt = tok.decode(y[0][n_in:], skip_special_tokens=False)
    return {"text": txt, "n_in": n_in, "n_out": n_out, "sec": round(dt, 2), "tps": round(n_out / dt, 2) if dt else None}

results = []
def probe(name, messages, **kw):
    r = run(messages, **kw)
    r["probe"] = name
    results.append(r)
    print(f"\n### {name} in={r['n_in']} out={r['n_out']} {r['sec']}s {r['tps']}tok/s")
    print(r["text"][:600])

# Card examples (greedy)
probe("card_greeting_greedy", [{"role": "user", "content": "Oi, tudo bem? Quem é você?"}])
probe("card_studytip_greedy", [{"role": "user", "content": "Me dá uma dica para estudar melhor."}])
probe("card_weather_tool_greedy", [{"role": "system", "content": SYS_TOOLS}, {"role": "user", "content": "Como está o tempo em Recife?"}])
# Tool probes
probe("tool_calc_greedy", [{"role": "system", "content": SYS_TOOLS}, {"role": "user", "content": "Quanto é 347 vezes 29?"}])
probe("tool_web_greedy", [{"role": "system", "content": SYS_TOOLS}, {"role": "user", "content": "Quem ganhou a Copa do Mundo de 2022? Pesquise se precisar."}])
probe("notool_factual_greedy", [{"role": "system", "content": SYS_TOOLS}, {"role": "user", "content": "Qual é a capital do Brasil?"}])
probe("notool_chat_greedy", [{"role": "system", "content": SYS_TOOLS}, {"role": "user", "content": "Conte uma piada curta sobre gatos."}])
# Memory probe (multi-turn, greedy)
probe("memory_name_greedy", [
    {"role": "user", "content": "Meu nome é Rafael e eu moro em Curitiba."},
    {"role": "assistant", "content": "Prazer, Rafael!"},
    {"role": "user", "content": "Qual é o meu nome e onde eu moro?"}])
# Card examples with card sampling settings, 3 seeds for the greeting
for s in (1, 2, 3):
    probe(f"card_greeting_sample_seed{s}", [{"role": "user", "content": "Oi, tudo bem? Quem é você?"}], greedy=False, seed=s, max_new=80)
# Plain factual without tools
probe("factual_capital_greedy", [{"role": "user", "content": "Qual é a capital da França?"}])
probe("arith_direct_greedy", [{"role": "user", "content": "Quanto é 15 mais 27?"}])

print(f"\npeak_rss_MB={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:.1f}")
with open("data/probes.json", "w") as f:
    json.dump({"load_s": round(load_s, 2), "results": results,
               "peak_rss_MB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}, f, ensure_ascii=False, indent=1)
