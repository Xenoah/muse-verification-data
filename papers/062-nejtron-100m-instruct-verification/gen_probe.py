import subprocess, os, json, sys
BIN="~/workspace/goals/goal/hidden_files/audit-046/llama-b12934/llama-cli"
MODELS_DIR="~/workspace/goals/goal/hidden_files/audit-062/models"
PROMPTS={
 "hello":"Hello.",
 "identity":"Who are you?",
 "size":"How big are you?",
 "sky":"Why is the sky blue?",
 "bigsum":"What is 3,847 times 29?",
 "owl":"Can you tell me a short story about owls?",
 "arith_small":"What is 84 * 3 / 2?",
}
def run(model, key, prompt, temp):
    full=f"<|user|>{prompt}<|end|><|assistant|>"
    args=[BIN,"-m",os.path.join(MODELS_DIR,model),"-p",full,"-n","120","--no-display-prompt","-t","4","--seed","42","--single-turn"]
    if temp==0: args+=["--temp","0"]
    else: args+=["--temp","0.7","--top-k","50"]
    p=subprocess.run(args, capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL)
    out=p.stdout
    if full in out: out=out.split(full,1)[1]
    out=out.split("[ Prompt:")[0].strip()
    return out
results={}
for model in sys.argv[1:]:
    tag=model.replace("Nejtron-100M-Instruct-","").replace(".gguf","")
    for mode,temp in [("greedy",0),("sample",0.7)]:
        for key,prompt in PROMPTS.items():
            out=run(model,key,prompt,temp)
            results[f"{tag}/{mode}/{key}"]=out
            print(f"=== {tag} {mode} {key}: {out[:300]}")
json.dump(results, open('~/workspace/goals/goal/hidden_files/audit-062/gen-results.json','w'), indent=1, ensure_ascii=False)
