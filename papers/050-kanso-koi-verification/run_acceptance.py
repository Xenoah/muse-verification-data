#!/usr/bin/env python3
"""Run the card's 6 acceptance examples + the Python-example case with the
card's exact system prompt and prompt format (ChatML, empty think block),
greedy decoding, via llama-cli b12934. Records raw outputs."""
import subprocess, json, pathlib
LL = "../audit-046/llama-b12934/llama-completion"
MODEL = "Kanso-Koi-1.0-Q4_K_M.gguf"
SYSTEM = ("You clean up raw speech-to-text dictation. Fix punctuation and capitalization, "
          "remove filler words and false restarts, and restore the written forms of numbers, "
          "dates, times, money, URLs, and email addresses. Keep the speaker's meaning and "
          "wording. If an 'app:' line is given, match capitalization and tone to that context. "
          "Output only the cleaned text, with no commentary.")
CASES = [
    ("ex1_filler", "well um please check the second paragraph",
     "Please check the second paragraph."),
    ("ex2_money", "the receipt totals eighteen dollars and sixty cents",
     "The receipt totals $18.60."),
    ("ex3_correction", "send it on monday sorry i meant tuesday",
     "Send it on Tuesday."),
    ("ex4_runon", "the draft is ready i will send it this afternoon please check the figures first",
     "The draft is ready. I will send it this afternoon. Please check the figures first."),
    ("ex5_path", "the path is /tmp/zenvoice-test/output.txt",
     "The path is /tmp/zenvoice-test/output.txt."),
    ("ex6_app", "app: Slack\nhey team the draft is ready",
     "Hey team, the draft is ready."),
    ("ex7_python_money", "the budget is two thousand five hundred dollars and fifty cents",
     "The budget is $2,500.50."),
    ("ex8_limitation_email", "anna at example dot com",
     None),  # card Limitations: becomes "Anna at example.com" (imperfect restoration, stated by card)
    ("ex9_empty", "   ", None),  # card: skip empty input in client code; model itself invents text
]
results = []
for cid, inp, expected in CASES:
    prompt = (f"<|im_start|>system\n{SYSTEM}<|im_end|>\n"
              f"<|im_start|>user\n{inp}<|im_end|>\n"
              f"<|im_start|>assistant\n<think>\n\n</think>\n\n")
    pathlib.Path(f"prompt-{cid}.txt").write_text(prompt)
    r = subprocess.run([LL, "-m", MODEL, "-p", prompt, "-n", "200", "--temp", "0",
                        "--seed", "42", "-t", "4", "-c", "1024", "--no-display-prompt",
                        "--no-warmup"],
                       capture_output=True, text=True, timeout=600)
    out = r.stdout.strip()
    pathlib.Path(f"gen-{cid}.out").write_text(r.stdout)
    pathlib.Path(f"gen-{cid}.err").write_text(r.stderr)
    results.append({"case": cid, "input": inp, "expected_card": expected,
                    "output": out, "exact_match": (expected is not None and out == expected),
                    "returncode": r.returncode})
    print(cid, "| out:", repr(out), "| match:", results[-1]["exact_match"])
json.dump(results, open("acceptance-results.json", "w"), ensure_ascii=False, indent=1)
print("done")
