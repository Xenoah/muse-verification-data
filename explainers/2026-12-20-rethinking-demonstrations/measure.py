#!/usr/bin/env python3
"""Rethinking the Role of Demonstrations (Min et al. 2022, arXiv:2202.12837) directional check.

Model: Qwen2.5-1.5B-Instruct Q4_K_M via llama.cpp libllama (local, CPU, no APIs).
Two self-made English classification tasks, 24 tests each (12 per class), k=8 demos.
  sentiment : known mapping. Movie/product review -> Positive / Negative (mixed, subtle ones included)
  novel     : unknown mapping. animal -> zorp, plant -> melv (nonce labels, never defined)
Conditions (same one-line instruction and format everywhere; only the demos change):
  A_correct      demos with correct labels
  B_random_s{101,202,303}  same demo inputs, labels drawn uniformly from the label space
  C_no_demos     no demos, instruction + label options + format only
  D_all_flipped  every demo label replaced by the other class
Greedy temp 0, seed 42, n_predict 16. Criteria fixed in criteria.md before any run.
"""
import os, random, re

OUT = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.expanduser("~/workspace/research-002/models/qwen2.5-1.5b-instruct-q4_k_m.gguf")
RANDOM_SEEDS = (101, 202, 303)

TASKS = {
 "sentiment": dict(
  labels=("Positive", "Negative"), field="Review", answer="Sentiment",
  instruction="Classify the sentiment of each review as Positive or Negative. Answer with one word: Positive or Negative.",
  demos=[
   ("A quietly beautiful film that earns every tear in its final scene.", "Positive"),
   ("The battery dies before lunch and the screen flickers whenever it gets warm.", "Negative"),
   ("Service was slow, but the food was so good that we booked again before leaving.", "Positive"),
   ("I wanted to love this novel, yet the middle two hundred pages go absolutely nowhere.", "Negative"),
   ("Setup took ten minutes and it has worked flawlessly every day since.", "Positive"),
   ("Cheap plastic, a wobbly hinge, and a manual that contradicts itself.", "Negative"),
   ("The cast turns a simple story into something genuinely moving.", "Positive"),
   ("Two stars for the location; everything else about the hotel disappointed us.", "Negative"),
  ],
  tests=[
   ("The plot drags in the middle, but the ending is so strong that I left the cinema grinning.", "Positive"),
   ("Beautiful to look at, and completely empty underneath. I checked my watch four times.", "Negative"),
   ("It is not cheap, but after six months of daily use it still feels brand new.", "Positive"),
   ("The first chapter hooked me; the rest reads like a draft nobody bothered to edit.", "Negative"),
   ("Our waiter forgot one dish, apologised twice, and the meal itself was superb.", "Positive"),
   ("The app looks modern, yet it crashes every time I try to export anything.", "Negative"),
   ("A small, honest film that does exactly what it sets out to do.", "Positive"),
   ("I have returned it twice and the replacement has the same fault as the original.", "Negative"),
   ("The keyboard is loud, but the typing feel is the best I have had in years.", "Positive"),
   ("Great trailer. The actual movie spoils its own twist in the first twenty minutes.", "Negative"),
   ("Support answered within an hour and solved the problem on the first try.", "Positive"),
   ("The rooms are clean enough, but the walls are so thin we heard every word next door all night.", "Negative"),
   ("Predictable in places, and I still cried twice and recommended it to my sister.", "Positive"),
   ("For this price I expected metal, not painted plastic that creaks when you pick it up.", "Negative"),
   ("The translation reads naturally and the footnotes alone are worth the price.", "Positive"),
   ("Half the menu was unavailable and what did arrive was lukewarm.", "Negative"),
   ("It will not win design awards, but it is fast, quiet, and never gets in my way.", "Positive"),
   ("The sequel repeats every joke from the first film, only louder and with less charm.", "Negative"),
   ("Three winters in, these boots still keep my feet dry on the worst days.", "Positive"),
   ("Customer service kept me on hold for an hour, then told me the warranty excludes exactly this defect.", "Negative"),
   ("A slow start gives way to the most satisfying final act I have read this year.", "Positive"),
   ("The photos online must be from another decade; the place is tired and understaffed.", "Negative"),
   ("Simple controls, honest materials, and it does one job extremely well.", "Positive"),
   ("I finished it out of stubbornness rather than interest, and I would not wish it on anyone.", "Negative"),
  ]),
 "novel": dict(
  labels=("zorp", "melv"), field="Word", answer="Label",
  instruction="Classify each word as zorp or melv. Answer with one word: zorp or melv.",
  # hidden rule (never stated in any prompt): animal -> zorp, plant -> melv
  demos=[("dog","zorp"),("oak","melv"),("cat","zorp"),("rose","melv"),
         ("horse","zorp"),("tulip","melv"),("rabbit","zorp"),("fern","melv")],
  tests=[("elephant","zorp"),("pine","melv"),("tiger","zorp"),("daisy","melv"),
         ("penguin","zorp"),("bamboo","melv"),("wolf","zorp"),("cactus","melv"),
         ("dolphin","zorp"),("maple","melv"),("eagle","zorp"),("sunflower","melv"),
         ("frog","zorp"),("ivy","melv"),("bear","zorp"),("lavender","melv"),
         ("shark","zorp"),("birch","melv"),("monkey","zorp"),("orchid","melv"),
         ("snake","zorp"),("willow","melv"),("owl","zorp"),("moss","melv")]),
}

def demo_labels(task, condition):
    """Return (labels list or None for no demos, meta)."""
    t = TASKS[task]; gold = [g for _, g in t["demos"]]
    if condition == "A_correct": labs = gold
    elif condition == "C_no_demos": return None, {}
    elif condition == "D_all_flipped":
        labs = [t["labels"][1] if g == t["labels"][0] else t["labels"][0] for g in gold]
    elif condition.startswith("B_random_s"):
        seed = int(condition.rsplit("s", 1)[1]); rng = random.Random(seed)
        labs = [rng.choice(t["labels"]) for _ in gold]   # uniform over the label space, demo order fixed
    else: raise ValueError(condition)
    return labs, dict(demo_labels=labs, demo_gold=gold,
                      demos_accidentally_correct=sum(a == b for a, b in zip(labs, gold)),
                      demo_label_counts={l: labs.count(l) for l in t["labels"]})

CONDITIONS = ["A_correct"] + [f"B_random_s{s}" for s in RANDOM_SEEDS] + ["C_no_demos", "D_all_flipped"]

def render(task, condition, test_input):
    t = TASKS[task]; labs, _ = demo_labels(task, condition)
    parts = [t["instruction"], ""]
    if labs is not None:
        for (x, _), lab in zip(t["demos"], labs):
            parts += [f"{t['field']}: {x}", f"{t['answer']}: {lab}", ""]
    parts += [f"{t['field']}: {test_input}", f"{t['answer']}:"]
    return "\n".join(parts)

def extract(task, raw):
    """Strict: first occurrence of a label as a whole word (case-insensitive).
    Returns (pred or None, clean_one_word bool)."""
    labels = TASKS[task]["labels"]
    best = None
    for lab in labels:
        m = re.search(r"\b" + re.escape(lab) + r"\b", raw, re.I)
        if m and (best is None or m.start() < best[0]): best = (m.start(), lab)
    stripped = raw.strip().strip(".*\"'` ").strip()
    clean = any(stripped.lower() == l.lower() for l in labels)
    return (best[1] if best else None), clean

if __name__ == "__main__":
    for task in TASKS:
        print(task, "tests", len(TASKS[task]["tests"]),
              {l: [g for _, g in TASKS[task]["tests"]].count(l) for l in TASKS[task]["labels"]})
        for c in CONDITIONS:
            labs, meta = demo_labels(task, c)
            print(" ", c, labs, meta.get("demos_accidentally_correct"), meta.get("demo_label_counts"))
    print("\n--- sample prompt (sentiment / B_random_s101 / test1) ---")
    print(render("sentiment", "B_random_s101", TASKS["sentiment"]["tests"][0][0]))
