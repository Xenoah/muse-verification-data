import subprocess, json, resource, os, sys
LL=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818/llama-completion")
MODEL="Qwen3-0.6B-v4-Q4_K_M.gguf"
SYS1="""You are an AI agent. Use only tools listed below.
Available tools:
search(query: str) -> list — search the web.

When a tool is needed, output:
<tool>
{"name":"search","arguments":{"query":"..."}}
</tool>
Do not invent tool results. Answer in the user's language."""
SYS3="""You are an AI agent. Use only tools listed below.
Available tools:
search(query: str) -> list — search the web.
get_weather(city: str) -> str — get current weather for a city.
send_email(to: str, subject: str, body: str) -> str — send an email.

When a tool is needed, output:
<tool>
{"name":"tool_name","arguments":{"key":"value"}}
</tool>
Do not invent tool results. Answer in the user's language."""
def run(sysprompt, user, n=96):
    prompt=f"<|im_start|>system\n{sysprompt}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    p=subprocess.run([LL,"-m",MODEL,"-p",prompt,"-n",str(n),"--temp","0","-t","2","-c","2048","--no-display-prompt"],
                     capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return {"system":sysprompt,"user":user,"stdout":p.stdout,"stderr_tail":p.stderr[-500:],"rc":p.returncode}
cases=[
 ("card-example-ar-search", SYS1, "ابحث لي عن أخبار الذكاء الاصطناعي في السعودية"),
 ("en-search", SYS1, "Search for the latest news about electric vehicles in Japan."),
 ("ar-weather-multitool", SYS3, "ما هو الطقس اليوم في الرياض؟"),
 ("en-email-multitool", SYS3, "Please send an email to sara@example.com with subject 'Meeting moved' and body 'The meeting is moved to 3pm.'"),
 ("ar-search-multitool", SYS3, "ابحث عن أفضل المطاعم في دبي"),
 ("no-tool-plain-question", SYS3, "What is the capital of France?"),
 ("unlisted-tool-request", SYS3, "Please book a flight from Riyadh to Dubai tomorrow."),
 ("ar-no-tool-question", SYS3, "ما هي عاصمة اليابان؟"),
]
out=[]
for name, s, u in cases:
    r=run(s,u)
    r["case"]=name
    out.append(r)
    print("===",name,"rc",r["rc"])
    print(r["stdout"][:600])
json.dump(out, open("probes.json","w"), ensure_ascii=False, indent=2)
