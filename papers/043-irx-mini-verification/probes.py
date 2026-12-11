import subprocess, json, re, os, resource
LC=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-034/llama-b12818/llama-cli")
M="irx-mini-Q8_0.gguf"
def run(name, prompt, extra, n=256):
    cmd=[LC,"-m",M,"--jinja","-c","8192","-p",prompt,"-n",str(n),
         "--no-display-prompt","--temp","0.7","--top-p","0.95","--min-p","0.05",
         "--single-turn"]+extra
    p=subprocess.run(cmd, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
    out=p.stdout
    # strip banner: generated text comes after the model info block; keep raw too
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024
    rec={"name":name,"prompt":prompt,"extra":extra,"n":n,"stdout_tail":out[-3000:],"stderr_tail":p.stderr[-1500:],"peak_rss_bytes_cumulative_max":rss}
    open(f"probe-{name}.json","w").write(json.dumps(rec, ensure_ascii=False, indent=1))
    print("===",name)
    print(out[-1200:])
    return rec
run("identity","Who are you, and who created you?",["--repeat-penalty","1.1"],128)
run("maths","A shopkeeper buys 24 notebooks for 15 rupees each and sells them for 19 rupees each. How much profit does he make in total? Show your working.",["--repeat-penalty","1.1"],256)
run("loop","Write a day-by-day itinerary for a 3-day trip to Kerala, with morning, afternoon and evening plans for each day.",["--repeat-penalty","1.0"],512)
run("cutoff","What is the most recent date of the news and events you know about?",["--repeat-penalty","1.1"],128)
