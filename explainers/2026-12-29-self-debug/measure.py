#!/usr/bin/env python3
"""Self-Debugging (Chen et al. 2023) measurement, 2026-12-29.
Stages:
  build:    baseline prompts for 12 fixed Python tasks (fixed before generation).
  runeval:  extract code from outputs, run visible+hidden tests, save eval JSON.
            usage: runeval <stage>  (stage = base | ut1 | ut2 | expl)
  builddbg: build debug prompts from an eval JSON.
            usage: builddbg <mode> <src_eval.json> <out_stage>
              mode ut   : feedback includes visible-test execution result
              mode expl : no execution info, explanation only
  collect:  aggregate final results across stages into results.json + summary.md
"""
import json, os, re, subprocess, sys

OUT = os.path.dirname(os.path.abspath(__file__))

# (tid, function_name, description, signature, visible_test, hidden_tests)
TASKS = [
    ("t01", "count_vowels",
     "Return the number of vowels (a, e, i, o, u, either case) in the string s.",
     "def count_vowels(s):",
     "assert count_vowels('hello') == 2",
     ["assert count_vowels('AEIOU') == 5",
      "assert count_vowels('xyz') == 0",
      "assert count_vowels('Programming') == 3"]),
    ("t02", "is_palindrome",
     "Return True if the string s reads the same forwards and backwards, ignoring case and ignoring all non-alphanumeric characters. Otherwise return False.",
     "def is_palindrome(s):",
     "assert is_palindrome('Racecar') == True",
     ["assert is_palindrome('A man, a plan, a canal: Panama') == True",
      "assert is_palindrome('hello') == False",
      "assert is_palindrome('No lemon, no melon') == True"]),
    ("t03", "fizzbuzz_list",
     "Return a list for the integers from 1 to n inclusive: for each i, append 'FizzBuzz' if i is divisible by both 3 and 5, 'Fizz' if divisible by 3 only, 'Buzz' if divisible by 5 only, otherwise append i itself (as an integer).",
     "def fizzbuzz_list(n):",
     "assert fizzbuzz_list(5) == [1, 2, 'Fizz', 4, 'Buzz']",
     ["assert fizzbuzz_list(3) == [1, 2, 'Fizz']",
      "assert fizzbuzz_list(15)[14] == 'FizzBuzz'",
      "assert fizzbuzz_list(1) == [1]"]),
    ("t04", "second_largest",
     "Return the second largest distinct value in the list nums. At least two distinct values are guaranteed to exist.",
     "def second_largest(nums):",
     "assert second_largest([1, 3, 2]) == 2",
     ["assert second_largest([5, 5, 4]) == 4",
      "assert second_largest([-1, -5, -3]) == -3",
      "assert second_largest([10, 9, 10, 8]) == 9"]),
    ("t05", "roman_to_int",
     "Convert a valid Roman numeral string s (using I, V, X, L, C, D, M, with subtractive notation such as IV and CM) to its integer value.",
     "def roman_to_int(s):",
     "assert roman_to_int('IX') == 9",
     ["assert roman_to_int('LVIII') == 58",
      "assert roman_to_int('MCMXCIV') == 1994",
      "assert roman_to_int('III') == 3"]),
    ("t06", "merge_sorted",
     "Merge two sorted lists a and b into one sorted list and return it. Do not use the built-in sort or sorted function.",
     "def merge_sorted(a, b):",
     "assert merge_sorted([1, 3, 5], [2, 4]) == [1, 2, 3, 4, 5]",
     ["assert merge_sorted([], [1, 2]) == [1, 2]",
      "assert merge_sorted([5], []) == [5]",
      "assert merge_sorted([1, 2, 2], [2, 3]) == [1, 2, 2, 2, 3]"]),
    ("t07", "word_frequency",
     "Return a dictionary mapping each word in text to how many times it appears. Words are separated by whitespace; matching is case-insensitive (keys are lowercase) and the characters . , ! ? at the edges of a word are ignored.",
     "def word_frequency(text):",
     "assert word_frequency('Dog cat dog') == {'dog': 2, 'cat': 1}",
     ["assert word_frequency('Hello, hello! World.') == {'hello': 2, 'world': 1}",
      "assert word_frequency('one') == {'one': 1}",
      "assert word_frequency('a b a b a') == {'a': 3, 'b': 2}"]),
    ("t08", "flatten",
     "Flatten an arbitrarily nested list (its elements may be lists nested to any depth, or plain values) into a single flat list, preserving order.",
     "def flatten(nested):",
     "assert flatten([1, [2, 3]]) == [1, 2, 3]",
     ["assert flatten([1, [2, [3, [4]]]]) == [1, 2, 3, 4]",
      "assert flatten([]) == []",
      "assert flatten([[[]], 5]) == [5]"]),
    ("t09", "is_balanced",
     "Return True if all brackets in the string s are correctly balanced and nested, considering only the bracket characters ( ) [ ] { }. Other characters are ignored.",
     "def is_balanced(s):",
     "assert is_balanced('([])') == True",
     ["assert is_balanced('([)]') == False",
      "assert is_balanced('(((') == False",
      "assert is_balanced('a{b}c') == True"]),
    ("t10", "rotate_list",
     "Return a new list that is nums rotated to the right by k positions. k may be larger than the length of the list. If nums is empty, return an empty list.",
     "def rotate_list(nums, k):",
     "assert rotate_list([1, 2, 3, 4], 1) == [4, 1, 2, 3]",
     ["assert rotate_list([1, 2, 3], 4) == [3, 1, 2]",
      "assert rotate_list([], 3) == []",
      "assert rotate_list([1, 2], 0) == [1, 2]"]),
    ("t11", "gcd_list",
     "Return the greatest common divisor of all integers in the list nums. All values are positive and the list is non-empty. Do not use math.gcd.",
     "def gcd_list(nums):",
     "assert gcd_list([12, 18]) == 6",
     ["assert gcd_list([24, 36, 48]) == 12",
      "assert gcd_list([7]) == 7",
      "assert gcd_list([13, 17]) == 1"]),
    ("t12", "run_length_encode",
     "Encode the string s as run-length encoding: return a list of (character, count) tuples, one per maximal run of the same character. An empty string returns an empty list.",
     "def run_length_encode(s):",
     "assert run_length_encode('aaabbc') == [('a', 3), ('b', 2), ('c', 1)]",
     ["assert run_length_encode('') == []",
      "assert run_length_encode('aaaa') == [('a', 4)]",
      "assert run_length_encode('abc') == [('a', 1), ('b', 1), ('c', 1)]"]),
]

BASE_TEMPLATE = """<|im_start|>user
Write a Python function for the following problem. Output only the code in a single ```python code block, with no explanation.

Problem: {desc}
The function signature must be exactly: {sig}
Example test that your code must pass: {visible}<|im_end|>
<|im_start|>assistant
"""

UT_TEMPLATE = """<|im_start|>user
Your code for the problem below failed a test when it was executed. Explain the bug in one or two sentences, then output the full corrected code in a single ```python code block.

Problem: {desc}
The function signature must be exactly: {sig}
Test that must pass: {visible}

Your previous code:
```python
{code}
```

Execution result of the test: {result}<|im_end|>
<|im_start|>assistant
"""

EXPL_TEMPLATE = """<|im_start|>user
Explain, in your own words and line by line, what the code below does, and compare it carefully with the problem statement. If the code is wrong, output the full corrected code in a single ```python code block after your explanation. If the code is already correct, output the same code again in a single ```python code block.

Problem: {desc}
The function signature must be exactly: {sig}
Example test: {visible}

Code to review:
```python
{code}
```<|im_end|>
<|im_start|>assistant
"""

def task_by_id(tid):
    for t in TASKS:
        if t[0] == tid:
            return t
    raise KeyError(tid)

def build():
    rows = []
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "outputs"), exist_ok=True)
    for tid, fname, desc, sig, visible, hidden in TASKS:
        name = f"base-{tid}"
        pf = os.path.join(OUT, "prompts", f"{name}.txt")
        of = os.path.join(OUT, "outputs", f"{name}.txt")
        open(pf, "w").write(BASE_TEMPLATE.format(desc=desc, sig=sig, visible=visible))
        rows.append(f"{name}\t0.0\t42\t512\t{pf}\t{of}")
    open(os.path.join(OUT, "manifest-base.tsv"), "w").write("\n".join(rows) + "\n")
    json.dump([{"tid": t[0], "function": t[1], "description": t[2], "signature": t[3],
                "visible": t[4], "hidden": t[5]} for t in TASKS],
              open(os.path.join(OUT, "jobs.json"), "w"), ensure_ascii=False, indent=1)
    print("built", len(rows), "jobs")

def extract_code(text):
    m = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.S)
    if m:
        return m.group(1).strip(), True
    return text.strip(), False

def run_tests(code, task):
    """Run visible + hidden tests in a subprocess. Returns dict."""
    tid, fname, desc, sig, visible, hidden = task
    tests = [("visible", visible)] + [(f"hidden{i+1}", h) for i, h in enumerate(hidden)]
    prog = code + "\n\n" + "\n".join(f"print('RUN::{name}')" + f"\ntry:\n    {t}\n    print('PASS::{name}')\nexcept Exception as e:\n    print('FAIL::{name}::' + type(e).__name__ + ': ' + str(e))" for name, t in tests) + "\n"
    try:
        r = subprocess.run([sys.executable, "-c", prog], capture_output=True, text=True, timeout=10)
        out = r.stdout
        results = {}
        for name, _ in tests:
            results[name] = ("PASS::" + name) in out
        fail_detail = ""
        for line in out.splitlines():
            if line.startswith("FAIL::"):
                fail_detail = line
                break
        if not out and r.returncode != 0:
            fail_detail = "PROCESS_ERROR: " + (r.stderr.strip().splitlines() or [""])[-1][:300]
            return {"all_pass": False, "results": {n: False for n, _ in tests},
                    "kind": "exec_fail", "detail": fail_detail}
        if all(results.values()):
            kind = "ok"
        elif "AssertionError" in fail_detail:
            kind = "wrong_output"
        elif fail_detail:
            kind = "exec_fail"
        else:
            kind = "wrong_output"
        return {"all_pass": all(results.values()), "results": results, "kind": kind, "detail": fail_detail}
    except subprocess.TimeoutExpired:
        return {"all_pass": False, "results": {n: False for n, _ in tests},
                "kind": "exec_fail", "detail": "TIMEOUT after 10s"}

def runeval(stage):
    ev = {}
    for tid, fname, desc, sig, visible, hidden in TASKS:
        of = os.path.join(OUT, "outputs", f"{stage}-{tid}.txt")
        if not os.path.exists(of):
            ev[tid] = {"stage": stage, "missing": True}
            continue
        raw = open(of).read()
        code, fenced = extract_code(raw)
        if not code:
            ev[tid] = {"stage": stage, "code": "", "fenced": fenced,
                       "eval": {"all_pass": False, "results": {}, "kind": "format_fail", "detail": "empty output"}}
            continue
        res = run_tests(code, (tid, fname, desc, sig, visible, hidden))
        ev[tid] = {"stage": stage, "code": code, "fenced": fenced, "eval": res}
    path = os.path.join(OUT, f"eval-{stage}.json")
    json.dump(ev, open(path, "w"), ensure_ascii=False, indent=1)
    npass = sum(1 for v in ev.values() if v.get("eval", {}).get("all_pass"))
    print(stage, "pass", npass, "/", len(TASKS), "->", path)

def builddbg(mode, src_eval, out_stage):
    ev = json.load(open(os.path.join(OUT, src_eval)))
    rows = []
    made = []
    for tid, fname, desc, sig, visible, hidden in TASKS:
        e = ev.get(tid, {})
        if e.get("missing") or "eval" not in e:
            continue
        if e.get("eval", {}).get("all_pass"):
            continue
        code = e.get("code", "")
        if mode == "ut":
            res = e.get("eval", {})
            if res.get("kind") in ("exec_fail", "format_fail"):
                result = "The code could not be executed successfully. Detail: " + res.get("detail", "")
            elif not res.get("results", {}).get("visible", False):
                result = f"The test failed: {visible} did not hold (wrong result or error: {res.get('detail','') or 'assertion failed'})."
            else:
                result = "The visible test passed, but the code is still considered incorrect on other checks."
            prompt = UT_TEMPLATE.format(desc=desc, sig=sig, visible=visible, code=code, result=result)
        else:
            prompt = EXPL_TEMPLATE.format(desc=desc, sig=sig, visible=visible, code=code)
        name = f"{out_stage}-{tid}"
        pf = os.path.join(OUT, "prompts", f"{name}.txt")
        of = os.path.join(OUT, "outputs", f"{name}.txt")
        open(pf, "w").write(prompt)
        rows.append(f"{name}\t0.0\t42\t512\t{pf}\t{of}")
        made.append(tid)
    if rows:
        open(os.path.join(OUT, f"manifest-{out_stage}.tsv"), "w").write("\n".join(rows) + "\n")
    print("built", mode, out_stage, len(rows), "jobs for", made)

def load_eval(name):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        return json.load(open(p))
    return {}

def collect():
    base = load_eval("eval-base.json")
    ut1 = load_eval("eval-ut1.json")
    ut2 = load_eval("eval-ut2.json")
    expl = load_eval("eval-expl.json")
    rows = []
    for tid, fname, desc, sig, visible, hidden in TASKS:
        b = base.get(tid, {}).get("eval", {})
        # UT final: ut2 if present else ut1 if present else base
        if tid in ut2 and "eval" in ut2[tid]:
            u = ut2[tid].get("eval", {})
            u_stage = "ut2"
        elif tid in ut1 and "eval" in ut1[tid]:
            u = ut1[tid].get("eval", {})
            u_stage = "ut1"
        else:
            u = b
            u_stage = "base(no debug needed or not run)"
        if tid in expl and "eval" in expl[tid]:
            x = expl[tid].get("eval", {})
            x_stage = "expl"
        else:
            x = b
            x_stage = "base(no debug needed or not run)"
        rows.append({"tid": tid, "function": fname,
                     "base_pass": bool(b.get("all_pass")), "base_kind": b.get("kind", ""),
                     "base_detail": b.get("detail", ""),
                     "ut_final_stage": u_stage, "ut_pass": bool(u.get("all_pass")),
                     "ut_kind": u.get("kind", ""), "ut_detail": u.get("detail", ""),
                     "expl_final_stage": x_stage, "expl_pass": bool(x.get("all_pass")),
                     "expl_kind": x.get("kind", ""), "expl_detail": x.get("detail", "")})
    def cnt(key):
        return sum(1 for r in rows if r[key])
    summary = {"n_tasks": len(rows), "base_pass": cnt("base_pass"),
               "ut_pass": cnt("ut_pass"), "expl_pass": cnt("expl_pass"), "rows": rows}
    json.dump(summary, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
    lines = ["# 集計", "",
             f"- 課題数: {len(rows)}",
             f"- A ベースライン: {cnt('base_pass')}/{len(rows)}",
             f"- B Self-Debugging UT（最大2ターン）: {cnt('ut_pass')}/{len(rows)}",
             f"- C Self-Debugging 説明のみ（1ターン）: {cnt('expl_pass')}/{len(rows)}",
             "", "| 課題 | 関数 | A | B(UT) | C(Expl) | Aの失敗種別 |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['tid']} | {r['function']} | {'PASS' if r['base_pass'] else 'FAIL'} | {'PASS' if r['ut_pass'] else 'FAIL'} ({r['ut_final_stage']}) | {'PASS' if r['expl_pass'] else 'FAIL'} ({r['expl_final_stage']}) | {r['base_kind']} {r['base_detail']} |")
    open(os.path.join(OUT, "summary.md"), "w").write("\n".join(lines) + "\n")
    print(json.dumps({k: summary[k] for k in ("n_tasks", "base_pass", "ut_pass", "expl_pass")}))

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build()
    elif cmd == "runeval":
        runeval(sys.argv[2])
    elif cmd == "builddbg":
        builddbg(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "collect":
        collect()
    else:
        print("unknown", cmd); sys.exit(1)
