---
license: cc-by-nc-4.0
language:
- pt
library_name: transformers
pipeline_tag: text-generation
tags:
- portuguese
- pt-br
- ptbr
- from-scratch
- small-language-model
- 125M
- gguf
- aureon
- conversational
- tool-calling
datasets:
- Polygl0t/gigaverbo-v2
- Polygl0t/gigaverbo-v2-synth
- Polygl0t/gigaverbo-v3-synth
- HuggingFaceFW/finepdfs-edu
base_model: plvictor/Aureon-125M-PTBR-Base
base_model_relation: finetune
---

![Aureon-125M-PTBR-Instruct](banner.png)

# Aureon-125M-PTBR-Instruct

**Assistente de conversa em português do Brasil, com 125 milhões de parâmetros, treinado do zero e capaz de usar ferramentas.**

*English: a 125M-parameter Brazilian Portuguese chat model with tool use, pretrained from scratch.*

O Aureon foi construído do começo: primeiro aprendeu português lendo 30 bilhões de tokens, depois aprendeu a conversar, a lembrar o que foi dito, a seguir pedidos e a **pedir ajuda a ferramentas** quando precisa de uma conta, do clima ou de uma pesquisa. É pequeno o bastante para rodar em um notebook ou em uma placa de baixo custo, sem internet e sem enviar a conversa para ninguém.

## Exemplos

**Você:** Oi, tudo bem? Quem é você?

**Aureon:**

> Olá! Eu sou o Aureon, um amigo de conversa com quem você pode bater um papo sobre qualquer assunto.

**Você:** Me dá uma dica para estudar melhor.

**Aureon:**

> Uma técnica que costuma ajudar muito é a de estudar em blocos de tempo, como o método Pomodoro. Você foca totalmente por 25 minutos e depois descansa 5, o que ajuda o cérebro a não fritar. ⏳

**Você:** Como está o tempo em Recife?

**Aureon:**

> Deixa eu dar uma olhadinha para você.
> `<|chamada|>clima(cidade="Recife")<|/chamada|>`

*Respostas reais do modelo, escolhidas entre alguns testes.*

## Como usar

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

nome = "plvictor/Aureon-125M-PTBR-Instruct"
tok = AutoTokenizer.from_pretrained(nome)
modelo = AutoModelForCausalLM.from_pretrained(nome, dtype=torch.bfloat16)

mensagens = [{"role": "user", "content": "Me dá uma dica para estudar melhor."}]
x = tok.apply_chat_template(mensagens, add_generation_prompt=True,
                            return_tensors="pt", return_dict=True)
y = modelo.generate(**x, max_new_tokens=300, do_sample=True, temperature=0.6,
                    top_p=0.9, repetition_penalty=1.1)
print(tok.decode(y[0][x["input_ids"].shape[1]:], skip_special_tokens=True))
```

Com `llama.cpp` (abre um servidor com página de conversa):

```bash
llama-server -hf plvictor/Aureon-125M-PTBR-Instruct:Q8_0
```

## Ferramentas: um formato próprio

**Atenção:** o Aureon **não usa o formato de ferramentas da OpenAI**. Não há JSON Schema, o parâmetro `tools` não funciona e a resposta não vem em `tool_calls`. O modelo trabalha com **texto simples**:

1. **Você lista as ferramentas** na mensagem de sistema, uma por linha.
2. **O modelo chama** escrevendo `<|chamada|>nome(argumento="valor")<|/chamada|>`.
3. **O seu código executa** a ferramenta.
4. **Você devolve o resultado** em uma mensagem com o papel `ferramenta`, em texto comum.
5. O modelo lê o resultado e responde. Ele pode encadear mais chamadas.

Mensagem de sistema:

```text
Ferramentas disponíveis:
- calculadora(expressao): faz contas exatas
- clima(cidade): tempo agora e previsão do dia na cidade
- buscar_web(consulta): pesquisa na internet
Para usar uma ferramenta, escreva <|chamada|>nome(argumento="valor")<|/chamada|>. Pode chamar mais de uma, uma por linha. Use só quando precisar.
```

`<|chamada|>` e `<|/chamada|>` são tokens especiais: decodifique com `skip_special_tokens=False` para enxergá-los.

```python
import re

CHAMADA = re.compile(r"<\|chamada\|>(\w+)\((.*?)\)<\|/chamada\|>")
ARG = re.compile(r'(\w+)="([^"]*)"')

def responder(mensagens, ferramentas, passos=3):
    for _ in range(passos):
        x = tok.apply_chat_template(mensagens, add_generation_prompt=True,
                                    return_tensors="pt", return_dict=True)
        y = modelo.generate(**x, max_new_tokens=300, do_sample=False)
        texto = tok.decode(y[0][x["input_ids"].shape[1]:], skip_special_tokens=False)
        texto = texto.replace("<|im_end|>", "").strip()
        mensagens.append({"role": "assistant", "content": texto})
        chamadas = CHAMADA.findall(texto)
        if not chamadas:
            return texto
        for nome_f, args in chamadas:
            if nome_f in ferramentas:
                resultado = ferramentas[nome_f](**dict(ARG.findall(args)))
            else:
                resultado = "erro: ferramenta inexistente"
            mensagens.append({"role": "ferramenta", "content": f"{nome_f}: {resultado}"})
    return texto
```

## Avaliação

Em uma bateria própria de 3.172 casos conferidos por código, em 63 categorias (conversa, memória, instruções, ferramentas e segurança), o modelo acertou **80,6%**. É um teste feito para este projeto, não comparável com benchmarks públicos.

## Arquitetura

| | |
|---|---|
| Parâmetros | 125.081.664 |
| Camadas | 30 |
| Dimensão oculta | 576 |
| Cabeças de atenção | 9 (3 de chave/valor) |
| Rede feed-forward | 1.536 |
| Vocabulário | 32.768 (tokenizador próprio) |
| Janela de contexto | 16.384 tokens |
| Formato | compatível com Qwen3 (`Qwen3ForCausalLM`), sem código personalizado |
| Tamanho | 250 MB em safetensors (bf16); cerca de 134 MB em GGUF Q8_0 |

A arquitetura segue o formato do Qwen3 para rodar direto em `transformers`, `llama.cpp` e outras ferramentas. **Os pesos não vêm do Qwen nem de nenhum outro modelo**: começaram aleatórios.

## Pré-treino

- **30 bilhões de tokens** em português, do zero.
- Fontes: texto educacional do [GigaVerbo-v2](https://huggingface.co/datasets/Polygl0t/gigaverbo-v2), PDFs educativos do [FinePDFs-Edu](https://huggingface.co/datasets/HuggingFaceFW/finepdfs-edu) (parte em português, sem duplicatas) e textos sintéticos do [GigaVerbo-v2 Synth](https://huggingface.co/datasets/Polygl0t/gigaverbo-v2-synth) e [v3 Synth](https://huggingface.co/datasets/Polygl0t/gigaverbo-v3-synth). Na fase final entrou uma pequena parte de diálogos.
- Otimizador Muon (matrizes) com AdamW (embeddings e normas), taxa de aprendizado com aquecimento, fase estável e decaimento.
- Precisão bf16, contexto de 2.048 tokens na fase principal e maior na fase final.
- Hardware: 2 GPUs H100.

## Ajuste para conversa (SFT)

Partindo do modelo base, cerca de 305 milhões de tokens, em 3 épocas. As conversas foram criadas especialmente para o projeto, em parte com o apoio do [Gemma 4](https://huggingface.co/google/gemma-4-26B-A4B-it) como professor e em parte geradas por código. Esses dados não são públicos.

## Limitações

Este é um modelo **pequeno**. Vale saber antes de usar:

- **Inventa fatos** com segurança, inclusive sobre pessoas e coisas que não existem.
- É **fraco em contas e raciocínio** de mais de um passo.
- Pode repetir ideias ou se perder em respostas longas.
- Não sabe o que aconteceu depois dos dados de treino.
- **Não use para decisões de saúde, dinheiro ou lei.**
- Se o seu aplicativo atende o público, trate situações de crise **fora do modelo** (no Brasil, o CVV atende no 188).
- Confira no código o nome e os argumentos de cada ferramenta antes de executar.

## A família Aureon

| Modelo | Parâmetros | Para quê |
|---|---|---|
| [Aureon-125M-PTBR-Base](https://huggingface.co/plvictor/Aureon-125M-PTBR-Base) | 125 milhões | completar texto, pesquisa e ajuste fino |
| [Aureon-125M-PTBR-Instruct](https://huggingface.co/plvictor/Aureon-125M-PTBR-Instruct) | 125 milhões | conversa e ferramentas em hardware modesto |
| [Aureon-519M-PTBR-Base](https://huggingface.co/plvictor/Aureon-519M-PTBR-Base) | 519 milhões | completar texto, pesquisa e ajuste fino |
| [Aureon-519M-PTBR-Instruct](https://huggingface.co/plvictor/Aureon-519M-PTBR-Instruct) | 519 milhões | conversa e ferramentas |

## Créditos e licença

Licença **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br)**: você pode usar, estudar e adaptar, **dando crédito**, para fins **não comerciais**.

Este trabalho só foi possível graças aos conjuntos de dados abertos do grupo [Polygl0t](https://huggingface.co/Polygl0t) (GigaVerbo) e da [Hugging Face FW](https://huggingface.co/HuggingFaceFW) (FinePDFs). As licenças e os termos das fontes originais continuam valendo para os dados delas.

**Autor:** Paulo Victor ([plvictor](https://huggingface.co/plvictor))

```bibtex
@misc{aureon2026,
  author = {Paulo Victor},
  title  = {Aureon: modelos de linguagem em português do Brasil treinados do zero},
  year   = {2026},
  url    = {https://huggingface.co/plvictor}
}
```
