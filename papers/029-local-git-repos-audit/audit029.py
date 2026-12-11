import os, subprocess, json, re, collections, datetime
ROOT=os.path.expanduser("~/workspace")
OUT=os.path.expanduser("~/workspace/goals/goal/hidden_files/audit-029/audit-029-results.json")
def git(repo,*args):
    try:
        r=subprocess.run(["git","-c","safe.directory=*","-C",repo]+list(args),capture_output=True,text=True,timeout=60)
        return r.stdout.strip(), r.returncode
    except Exception as e:
        return "", -1
repos=[]
seen=set()
for dirpath, dirnames, filenames in os.walk(ROOT):
    # prune .git internals
    if ".git" in dirpath.split(os.sep):
        dirnames[:]=[]
        continue
    is_repo=False
    if ".git" in dirnames:
        is_repo=True
        dirnames.remove(".git")  # don't walk into .git, but continue walking subdirs for nested repos? keep walking other dirs
    elif ".git" in filenames:
        is_repo=True
    if is_repo:
        rel=os.path.relpath(dirpath,ROOT)
        if rel not in seen:
            seen.add(rel); repos.append(dirpath)
repos.sort()
results=[]
email_re=re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
email_hits=[]
for repo in repos:
    rel=os.path.relpath(repo,ROOT)
    if email_re.search(rel): email_hits.append(rel)
    branch,_=git(repo,"rev-parse","--abbrev-ref","HEAD")
    head_count,_=git(repo,"rev-list","--count","HEAD")
    all_count,_=git(repo,"rev-list","--all","--count")
    branches,_=git(repo,"for-each-ref","--format=%(refname)","refs/heads/")
    branch_n=len([x for x in branches.splitlines() if x.strip()]) if branches else 0
    remotes,_=git(repo,"remote")
    remote_list=[x for x in remotes.splitlines() if x.strip()]
    hosts=[]
    for rn in remote_list:
        url,_=git(repo,"remote","get-url",rn)
        # sanitize: keep host only
        m=re.search(r"://([^/@]+@)?([^/:]+)", url)
        if m: hosts.append(m.group(2))
        elif ":" in url and "@" in url:
            hosts.append(url.split("@")[-1].split(":")[0])
        else: hosts.append("(local-path)")
    status,_=git(repo,"status","--porcelain")
    status_lines=[x for x in status.splitlines() if x] if status else []
    untracked=sum(1 for x in status_lines if x.startswith("??"))
    last,_=git(repo,"log","-1","--format=%cI")
    first,_=git(repo,"log","--reverse","--format=%cI")
    first_line=first.splitlines()[0] if first else ""
    # .git size
    gitdir=os.path.join(repo,".git")
    gsize=0; gfiles=0
    if os.path.isdir(gitdir):
        for dp,dn,fn in os.walk(gitdir):
            for f in fn:
                try:
                    gsize+=os.lstat(os.path.join(dp,f)).st_size; gfiles+=1
                except: pass
    elif os.path.isfile(gitdir):
        try: gsize=os.lstat(gitdir).st_size; gfiles=1
        except: pass
    # worktree files excluding .git
    wfiles=0
    for dp,dn,fn in os.walk(repo):
        if ".git" in dn: dn.remove(".git")
        wfiles+=len(fn)
    results.append({
        "path":rel,"branch":branch or None,"detached":branch=="HEAD",
        "head_commits":int(head_count) if head_count.isdigit() else 0,
        "all_commits":int(all_count) if all_count.isdigit() else 0,
        "empty":head_count=="" or head_count=="0",
        "branches":branch_n,"remotes":len(remote_list),"remote_hosts":sorted(set(hosts)),
        "dirty_entries":len(status_lines),"untracked":untracked,"clean":len(status_lines)==0,
        "last_commit":last or None,"first_commit":first_line or None,
        "git_size_bytes":gsize,"git_files":gfiles,"worktree_files":wfiles,
    })
agg={
 "measured_at":"2026-11-25",
 "repo_count":len(results),
 "total_head_commits":sum(r["head_commits"] for r in results),
 "total_all_commits":sum(r["all_commits"] for r in results),
 "total_branches":sum(r["branches"] for r in results),
 "total_git_bytes":sum(r["git_size_bytes"] for r in results),
 "clean":sum(1 for r in results if r["clean"]),
 "dirty":sum(1 for r in results if not r["clean"]),
 "empty":sum(1 for r in results if r["empty"]),
 "detached":sum(1 for r in results if r["detached"]),
 "no_remote":sum(1 for r in results if r["remotes"]==0),
 "with_remote":sum(1 for r in results if r["remotes"]>0),
 "remote_hosts":dict(collections.Counter(h for r in results for h in r["remote_hosts"])),
 "branch_names":dict(collections.Counter(r["branch"] for r in results if r["branch"])),
 "email_path_hits":email_hits,
 "repos":results,
}
with open(OUT,"w") as f: json.dump(agg,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in agg.items() if k!="repos"},ensure_ascii=False,indent=2))
for r in results: print(r["path"], r["head_commits"], r["branches"], r["remotes"], r["dirty_entries"], r["last_commit"])
