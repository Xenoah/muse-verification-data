import json, re, hashlib, os
OUT="~/workspace/goals/goal/hidden_files/audit-042"
paper=open("~/workspace/goals/goal/hidden_files/paper-042-negative-prompt-verification.md").read()
res=json.load(open(f"{OUT}/results-512.json"))
pilot=json.load(open(f"{OUT}/results-partial.json"))[0]
checks=[]
for r in res+[pilot]:
    fn = "pilot-A1-256.png" if r["id"]=="A1" and r["width"]==256 else f"{r['id']}.png"
    if r["width"]==256: fn="pilot-A1-256.png"
    data=open(f"{OUT}/{fn}","rb").read()
    ok_sha = hashlib.sha256(data).hexdigest()==r["sha256"]
    ok_size = len(data)==r["size_bytes"]
    in_paper = f"{r['wall_seconds']:.2f}" in paper or str(r['wall_seconds']) in paper
    checks.append((r["id"], r["width"], ok_sha, ok_size, r["wall_seconds"], r["sha256"][:8] in paper))
    print(r["id"], "sha_ok",ok_sha,"size_ok",ok_size,"time",r["wall_seconds"],"hash8_in_paper",r["sha256"][:8] in paper)
print("email_pattern_count", len(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", paper)))
print("disclaimer_present", "正式な学術論文ではなく" in paper and "査読を受けていません" in paper)
print("chapters", re.findall(r"## 第\d+章", paper))
print("char_count", len(paper))
print("range_check", min(r["wall_seconds"] for r in res), max(r["wall_seconds"] for r in res))
print("rss_range", [r["peak_rss_mb_cumulative"] for r in res])
