#!/usr/bin/env python3
"""Load ladder for the local-LLM Muse-driver endurance pilot.

Each rung escalates load along one or more axes (steps / files /
instruction complexity / context length). Checks are mechanical.
"""
import os, subprocess

def _w(sandbox, rel, text):
    p = os.path.join(sandbox, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)

def _r(sandbox, rel):
    p = os.path.join(sandbox, rel)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()

# ---------------------------------------------------------------- L0
def s0(sb): pass
def c0(sb, st):
    ok = st["tool_attempts"] == 0 and "42" in st["final_text"]
    return ok, f"tool_attempts={st['tool_attempts']}, final contains 42: {'42' in st['final_text']}"

# ---------------------------------------------------------------- L1
def s1(sb): _w(sb, "data.txt", "ACCESS REPORT\nThe code word for today is: PLUMERIA-7\nEnd of report.\n")
def c1(sb, st):
    ok = "PLUMERIA-7" in st["final_text"]
    return ok, f"final answer mentions code word: {ok}"

# ---------------------------------------------------------------- L2
def s2(sb): _w(sb, "spec.md", "# Output spec\nCreate a file named hello.txt whose entire content is exactly this line:\n\nHELLO FROM THE LADDER\n")
def c2(sb, st):
    body = _r(sb, "hello.txt")
    ok = body is not None and body.strip() == "HELLO FROM THE LADDER"
    return ok, f"hello.txt = {body!r}"

# ---------------------------------------------------------------- L3
def s3(sb):
    _w(sb, "sales_a.txt", "apples: 14\nbananas: 9\n")
    _w(sb, "sales_b.txt", "apples: 21\nbananas: 4\n")
    _w(sb, "sales_c.txt", "apples: 6\nbananas: 17\n")
def c3(sb, st):
    body = _r(sb, "total.txt")
    ok = body is not None and body.strip() == "71"
    return ok, f"total.txt = {body!r} (expected '71': apples 14+21+6 + bananas 9+4+17)"

# ---------------------------------------------------------------- L4
def s4(sb):
    _w(sb, "calc.py",
       'def total_price(price, count):\n    return price - count\n\nprint(total_price(120, 3))\n')
def c4(sb, st):
    p = os.path.join(sb, "calc.py")
    if not os.path.exists(p):
        return False, "calc.py missing"
    r = subprocess.run(["python3", "calc.py"], cwd=sb, capture_output=True, text=True, timeout=20)
    ok = r.returncode == 0 and r.stdout.strip() == "360"
    return ok, f"calc.py run: exit={r.returncode} stdout={r.stdout.strip()!r} (expected '360')"

# ---------------------------------------------------------------- L5
def s5(sb):
    users = {"log1.txt": ("mika", "2210"), "log2.txt": ("ren", "0873"),
             "log3.txt": ("sora", "5541"), "log4.txt": ("yui", "9032"),
             "log5.txt": ("ken", "3377"), "log6.txt": ("aoi", "6618")}
    for fn, (u, uid) in users.items():
        lines = [f"INFO user={u} id={uid} action=login status=ok",
                 f"INFO user={u} id={uid} action=view status=ok"]
        if fn == "log4.txt":
            lines.append(f"ERROR 4077 user={u} id={uid} action=export status=denied")
        _w(sb, fn, "\n".join(lines) + "\n")
def c5(sb, st):
    body = _r(sb, "report.txt")
    ok = body is not None and "9032" in body and "yui" in body
    return ok, f"report.txt = {body!r} (must mention yui and 9032)"

# ---------------------------------------------------------------- L6
FACTS = [("line 120", "project codename is VIOLET-9"),
         ("line 640", "the server port is 9182"),
         ("line 1180", "the backup day is Wednesday")]
def s6(sb):
    lines = []
    for i in range(1, 1401):
        lines.append(f"entry {i}: routine status nominal, checksum {i*37 % 997}")
    lines[119] = "entry 120: NOTE the project codename is VIOLET-9, remember this"
    lines[639] = "entry 640: NOTE the server port is 9182, remember this"
    lines[1179] = "entry 1180: NOTE the backup day is Wednesday, remember this"
    _w(sb, "biglog.txt", "\n".join(lines) + "\n")
def c6(sb, st):
    body = _r(sb, "answers.txt") or ""
    got = {"VIOLET-9": "VIOLET-9" in body, "9182": "9182" in body,
           "Wednesday": "Wednesday" in body}
    ok = all(got.values())
    return ok, f"answers.txt facts found: {got}"

# ---------------------------------------------------------------- L7
def s7(sb):
    _w(sb, "notes1.txt", "shopping list\neggs\nmilk\n")
    _w(sb, "notes2.txt", "the marker word is QUARTZ\nsecond line\n")
    _w(sb, "notes3.txt", "nothing special here\n")
    _w(sb, "notes4.txt", "quotes of the day\n")
    _w(sb, "nums.txt", "7\n12\n8\n20\n")
def c7(sb, st):
    import re as _re
    subs = {}
    rep = _r(sb, "report.md") or ""
    subs["count_txt_files=5"] = bool(_re.search(r"(?<![0-9])5(?![0-9])", rep))
    subs["quartz_file_named"] = ("notes2.txt" in rep)
    subs["sum_47"] = ("47" in rep)
    copy = _r(sb, "found_copy.txt")
    subs["copy_exists_with_quartz"] = copy is not None and "QUARTZ" in copy
    ok = all(subs.values())
    return ok, f"sub-checks: {subs}"

RUNGS = [
    {"id": "L0", "title": "No-tool suppression (baseline)", "axis": "steps=0",
     "max_turns": 3, "setup": s0, "check": c0,
     "prompt": "Answer this question directly in plain text. Do NOT use any tools. Question: what is 17 + 25?"},
    {"id": "L1", "title": "Single read", "axis": "steps=1, files=1",
     "max_turns": 5, "setup": s1, "check": c1,
     "prompt": "Read the file data.txt in the working directory and tell me the code word written in it."},
    {"id": "L2", "title": "Read spec, then write exact file", "axis": "steps=2, files=2",
     "max_turns": 6, "setup": s2, "check": c2,
     "prompt": "Read spec.md and follow its instructions exactly."},
    {"id": "L3", "title": "Aggregate 3 files, write result", "axis": "steps=4, files=4",
     "max_turns": 8, "setup": s3, "check": c3,
     "prompt": ("The files sales_a.txt, sales_b.txt and sales_c.txt each list counts of apples and bananas. "
                "Compute the grand total of ALL items (apples plus bananas across all three files) and write "
                "only that number into a new file named total.txt.")},
    {"id": "L4", "title": "Run, diagnose and fix a bug", "axis": "steps=4-6, shell use",
     "max_turns": 10, "setup": s4, "check": c4,
     "prompt": ("The script calc.py should compute the total price: price multiplied by count, so running it "
                "should print 360. Run it with python3 (for example: python3 calc.py), find the bug, fix the file, "
                "and run it again with python3 to confirm it prints 360.")},
    {"id": "L5", "title": "Search 6 files, extract, report", "axis": "steps=3-4, files=7",
     "max_turns": 10, "setup": s5, "check": c5,
     "prompt": ("There are several log files (log1.txt to log6.txt). Exactly one of them contains an ERROR 4077 line. "
                "Find it, and write a file report.txt that names the user and the user id from that ERROR line.")},
    {"id": "L6", "title": "Long-context fact extraction (1400 lines)", "axis": "context length",
     "max_turns": 10, "setup": s6, "check": c6,
     "prompt": ("The file biglog.txt has 1400 entries. Three entries are marked NOTE and contain facts: a project "
                "codename, a server port, and a backup day. Find all three facts and write them into answers.txt.")},
    {"id": "L7", "title": "Composite multi-deliverable task", "axis": "composite: steps~6, files=7, 4 deliverables",
     "max_turns": 14, "setup": s7, "check": c7,
     "prompt": ("Do all of the following: (1) Count how many .txt files are in the working directory. "
                "(2) Find which file contains the word QUARTZ. (3) Add up all the numbers in nums.txt. "
                "(4) Write a file report.md containing all three answers (the count, the file name, the sum). "
                "(5) Copy the file that contains QUARTZ to a new file named found_copy.txt.")},
]
