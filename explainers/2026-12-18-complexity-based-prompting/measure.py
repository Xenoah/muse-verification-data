#!/usr/bin/env python3
"""Complexity-Based Prompting (Fu et al. 2023, arXiv:2210.00720) directional check.

Model: Qwen2.5-1.5B-Instruct Q4_K_M via llama.cpp llama-cli (local, CPU, no APIs).
Conditions differ ONLY in the few-shot examples; test questions and format identical.
  A simple : 4 examples x 2 reasoning steps   (total 8 steps)
  B complex: 4 examples x 8/8/7/9 steps       (total 32 steps)
  C many-simple (confounder control): 16 examples x 2 steps (total 32 steps = B)
Greedy (temp 0, seed 42) on 18 self-made multi-step word problems, plus a voting
check on condition B (temp 0.7, 6 samples x 8 problems): all vs top-half-steps
vs bottom-half-steps majority vote.
All example arithmetic and gold answers are assert-checked below before any run.
"""
import json, re, subprocess, sys, time, os
from collections import Counter

BIN = os.path.expanduser("~/workspace/research-002/llama.cpp/build/bin/llama-cli")
MODEL = os.path.expanduser("~/workspace/research-002/models/qwen2.5-1.5b-instruct-q4_k_m.gguf")
OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- examples
# Each example: (question, [step texts], answer, [arithmetic checks as (expr, value)])
SIMPLE = [
 ("Liam has 47 stickers. He buys 4 packs with 6 stickers in each pack. How many stickers does he have now?",
  ["The 4 packs contain 4 * 6 = 24 stickers.", "Liam now has 47 + 24 = 71 stickers."], 71,
  [(4*6,24),(47+24,71)]),
 ("Nora reads 18 pages of a 150-page book every day. How many pages are left after 6 days?",
  ["In 6 days Nora reads 18 * 6 = 108 pages.", "The book has 150 - 108 = 42 pages left."], 42,
  [(18*6,108),(150-108,42)]),
 ("A farmer packs 5 crates with 24 apples in each crate, then removes 17 bruised apples. How many apples remain?",
  ["The crates hold 5 * 24 = 120 apples at first.", "After removing the bruised ones, 120 - 17 = 103 apples remain."], 103,
  [(5*24,120),(120-17,103)]),
 ("A shirt costs 60 dollars and is on sale for 20 percent off. How much does the shirt cost on sale?",
  ["The discount is 20 percent of 60, which is 12 dollars.", "The sale price is 60 - 12 = 48 dollars."], 48,
  [(60*20//100,12),(60-12,48)]),
 ("A bus carries 36 passengers. At a stop, 9 people get off and 14 people get on. How many passengers are on the bus now?",
  ["After 9 people get off, 36 - 9 = 27 passengers remain.", "After 14 people get on, there are 27 + 14 = 41 passengers."], 41,
  [(36-9,27),(27+14,41)]),
 ("A teacher shares 144 pencils equally among 8 classes, and then gives each class 5 extra pencils. How many pencils does each class have?",
  ["Each class first receives 144 / 8 = 18 pencils.", "With the extra pencils, each class has 18 + 5 = 23 pencils."], 23,
  [(144//8,18),(18+5,23)]),
 ("Sam runs 7 kilometers every morning and 4 kilometers every evening. How many kilometers does he run in 5 days?",
  ["Sam runs 7 + 4 = 11 kilometers each day.", "In 5 days he runs 11 * 5 = 55 kilometers."], 55,
  [(7+4,11),(11*5,55)]),
 ("A water tank holds 95 liters. A family uses 8 liters per day for 7 days. How many liters are left in the tank?",
  ["The family uses 8 * 7 = 56 liters in total.", "The tank has 95 - 56 = 39 liters left."], 39,
  [(8*7,56),(95-56,39)]),
 ("A hall has 13 rows with 15 chairs in each row. Workers remove 25 chairs for an event. How many chairs remain?",
  ["The hall starts with 13 * 15 = 195 chairs.", "After the removal, 195 - 25 = 170 chairs remain."], 170,
  [(13*15,195),(195-25,170)]),
 ("Four friends split an 84-dollar dinner bill equally, and each friend also pays 6 dollars for parking. How much does each friend pay in total?",
  ["Each friend's share of the dinner is 84 / 4 = 21 dollars.", "Adding parking, each friend pays 21 + 6 = 27 dollars."], 27,
  [(84//4,21),(21+6,27)]),
 ("A train travels at 90 kilometers per hour for 3 hours on a 350-kilometer route. How many kilometers of the route remain?",
  ["The train covers 90 * 3 = 270 kilometers.", "The route has 350 - 270 = 80 kilometers remaining."], 80,
  [(90*3,270),(350-270,80)]),
 ("A baker has 240 grams of sugar and uses 35 grams for each of 4 cakes. How many grams of sugar are left?",
  ["The cakes use 35 * 4 = 140 grams of sugar.", "The baker has 240 - 140 = 100 grams left."], 100,
  [(35*4,140),(240-140,100)]),
 ("Mia has 56 trading cards and gives one quarter of them to Ben. How many cards does Mia keep?",
  ["One quarter of 56 is 56 / 4 = 14 cards.", "Mia keeps 56 - 14 = 42 cards."], 42,
  [(56//4,14),(56-14,42)]),
 ("A shop stores 9 boxes with 16 cans in each box, plus 13 loose cans. How many cans does the shop have in total?",
  ["The boxes contain 9 * 16 = 144 cans.", "Together with the loose cans, the shop has 144 + 13 = 157 cans."], 157,
  [(9*16,144),(144+13,157)]),
 ("Eva earns 15 dollars per hour and works 8 hours. She then spends 35 dollars on groceries. How much money does she have left from her pay?",
  ["Eva earns 15 * 8 = 120 dollars.", "After groceries she has 120 - 35 = 85 dollars left."], 85,
  [(15*8,120),(120-35,85)]),
 ("A school needs buses for 180 students, and each bus holds 30 students. If each bus costs 120 dollars to rent, how much does renting the buses cost?",
  ["The school needs 180 / 30 = 6 buses.", "Renting them costs 6 * 120 = 720 dollars."], 720,
  [(180//30,6),(6*120,720)]),
]

COMPLEX = [
 ("A school fair sells 140 adult tickets at 12 dollars each and 220 child tickets at 7 dollars each. The fair pays 650 dollars for the venue, 380 dollars for prizes, and 170 dollars for printing. The remaining money is divided equally among 4 school clubs, and each club then spends 95 dollars on supplies. How much money does each club have left?",
  ["The adult tickets bring in 140 * 12 = 1680 dollars.",
   "The child tickets bring in 220 * 7 = 1540 dollars.",
   "Total ticket revenue is 1680 + 1540 = 3220 dollars.",
   "The venue and prizes together cost 650 + 380 = 1030 dollars.",
   "Adding printing, total costs are 1030 + 170 = 1200 dollars.",
   "The remaining money is 3220 - 1200 = 2020 dollars.",
   "Each of the 4 clubs receives 2020 / 4 = 505 dollars.",
   "After spending 95 dollars on supplies, each club has 505 - 95 = 410 dollars left."], 410,
  [(140*12,1680),(220*7,1540),(1680+1540,3220),(650+380,1030),(1030+170,1200),(3220-1200,2020),(2020//4,505),(505-95,410)]),
 ("A delivery van drives 145 kilometers on Monday, 210 kilometers on Tuesday, and 165 kilometers on Wednesday. The van uses 1 liter of fuel for every 13 kilometers, and its tank started full with 65 liters on Monday morning. After Wednesday the driver refills the tank to full at 2 dollars per liter. Tolls cost 18 dollars on each of the 3 days. How much does the driver pay in total for fuel and tolls?",
  ["Monday and Tuesday together cover 145 + 210 = 355 kilometers.",
   "Adding Wednesday, the van drives 355 + 165 = 520 kilometers in total.",
   "At 1 liter per 13 kilometers, the van uses 520 / 13 = 40 liters of fuel.",
   "The tank therefore has 65 - 40 = 25 liters left after Wednesday.",
   "Refilling to full takes 65 - 25 = 40 liters.",
   "The fuel costs 40 * 2 = 80 dollars.",
   "The tolls for 3 days cost 18 * 3 = 54 dollars.",
   "In total the driver pays 80 + 54 = 134 dollars."], 134,
  [(145+210,355),(355+165,520),(520//13,40),(65-40,25),(65-25,40),(40*2,80),(18*3,54),(80+54,134)]),
 ("A rectangular garden is 24 meters long and 15 meters wide. One third of the garden is used for vegetables, 90 square meters are lawn, and the rest is split into flower beds of 15 square meters each. Each flower bed needs 24 seedlings. Seedlings are sold in packs of 8, and each pack costs 6 dollars. How much do the seedlings for all the flower beds cost?",
  ["The garden's area is 24 * 15 = 360 square meters.",
   "Vegetables take one third of 360, which is 120 square meters.",
   "The flower beds cover 360 - 120 - 90 = 150 square meters.",
   "At 15 square meters each, there are 150 / 15 = 10 flower beds.",
   "The beds need 10 * 24 = 240 seedlings in total.",
   "That is 240 / 8 = 30 packs of seedlings.",
   "The packs cost 30 * 6 = 180 dollars."], 180,
  [(24*15,360),(360//3,120),(360-120-90,150),(150//15,10),(10*24,240),(240//8,30),(30*6,180)]),
 ("A summer camp has 96 children split into groups of 12, and each group has 2 counselors. For lunch, each child gets 2 sandwiches and each counselor gets 1 sandwich. Each sandwich uses 2 slices of bread, and a loaf of bread has 20 slices. A loaf costs 3 dollars, and delivery costs a flat 7 dollars. How much does the camp pay in total for the bread, including delivery?",
  ["The children form 96 / 12 = 8 groups.",
   "There are 8 * 2 = 16 counselors.",
   "The children eat 96 * 2 = 192 sandwiches.",
   "The counselors eat 16 * 1 = 16 sandwiches.",
   "Lunch needs 192 + 16 = 208 sandwiches in total.",
   "Those sandwiches use 208 * 2 = 416 slices of bread.",
   "At 20 slices per loaf, 416 / 20 = 20.8, so the camp must buy 21 whole loaves.",
   "The bread itself costs 21 * 3 = 63 dollars.",
   "Including delivery, the camp pays 63 + 7 = 70 dollars."], 70,
  [(96//12,8),(8*2,16),(96*2,192),(16*1,16),(192+16,208),(208*2,416),(-(-416//20),21),(21*3,63),(63+7,70)]),
]

for ex in SIMPLE + COMPLEX:
    q, steps, ans, checks = ex
    for got, want in checks:
        assert got == want, (q, got, want)
    assert checks[-1][1] == ans, q
assert [len(s[1]) for s in SIMPLE] == [2]*16
assert [len(c[1]) for c in COMPLEX] == [8,8,7,9]
assert sum(len(c[1]) for c in COMPLEX) == 32 == sum(len(s[1]) for s in SIMPLE)

# ---------------------------------------------------------------- test problems
# (id, question, gold, gold derivation in code, approx steps needed)
TESTS = [
 (1,"A library has 9 shelves with 36 books on each shelf. One sixth of the books are taken away for repair, and the rest are split equally among 5 reading rooms. Each room then receives 12 brand-new books. How many books does each room have in the end?",
   66, (9*36 - 9*36//6)//5 + 12, 4),
 (2,"A train travels at 68 kilometers per hour for 2.5 hours, then at 84 kilometers per hour for 1.5 hours. The whole route is 400 kilometers long. How many kilometers of the route are still left?",
   104, int(400 - (68*2.5 + 84*1.5)), 4),
 (3,"A jacket originally costs 160 dollars. The store takes 25 percent off, then applies a 10-dollar coupon, and finally adds 10 percent tax on the remaining price. How many dollars does the customer pay?",
   121, int((160*0.75 - 10) * 1.10), 4),
 (4,"A farm tank holds 480 liters of water. On Monday the farm uses three eighths of the water, on Tuesday it uses 70 more liters, and on Wednesday morning 40 liters are pumped back in. From then on the farm uses 25 liters per day. For how many full days will the water in the tank last?",
   10, (480 - 480*3//8 - 70 + 40)//25, 5),
 (5,"Six workers can paint 12 rooms in 4 days, with every worker painting at the same speed. How many rooms can 8 workers paint in 6 days?",
   24, int(12/(6*4) * 8*6), 3),
 (6,"A school trip has 247 students and 18 teachers. Each bus can carry 42 people, and the school rents the smallest number of buses that fits everyone. How many empty seats are there in total?",
   29, (-(-(247+18)//42))*42 - (247+18), 4),
 (7,"A recipe for 4 servings needs 300 grams of flour. A cook wants to make 14 servings and starts with 2 kilograms of flour. How many grams of flour will be left over?",
   950, 2000 - 300//4*14, 3),
 (8,"Sara is three times as old as Ben. In 8 years, the sum of their ages will be 72. How old is Sara now?",
   42, (72-16)//4*3, 4),
 (9,"A shop buys 120 mugs for 6 dollars each. It sells 85 of them for 11 dollars each and the remaining mugs for 8 dollars each. How many dollars of profit does the shop make?",
   495, 85*11 + (120-85)*8 - 120*6, 5),
 (10,"A running track is 400 meters per lap. Dana runs 12 laps on Monday, one and a half times as far on Tuesday, and 3 kilometers on Wednesday. How many kilometers does Dana run in the three days together?",
   15, int(12*0.4 + 12*0.4*1.5 + 3), 4),
 (11,"A rectangular yard is 18 meters long and 12 meters wide. A fence will go around the whole yard except for a 4-meter gate. Fence panels are 2 meters long and cost 35 dollars each. How much do the fence panels cost in total?",
   980, (2*(18+12)-4)//2*35, 5),
 (12,"A school has 240 students, and 45 percent of them are girls. One third of the girls play soccer, and 38 boys also play soccer. How many students play soccer in total?",
   74, 240*45//100//3 + 38, 4),
 (13,"Printer A prints 18 pages per minute and printer B prints 12 pages per minute. A job has 630 pages. Printer A starts alone, and printer B joins 10 minutes later, after which both print together until the job is done. How many minutes does the whole job take?",
   25, 10 + (630-18*10)//(18+12), 5),
 (14,"A farmer collects 15 dozen eggs. Twelve eggs break, and the farmer uses 24 eggs for baking. The rest are packed into cartons of 6 eggs. The farmer keeps 4 cartons and sells the others for 3 dollars per carton. How many dollars does the farmer earn?",
   60, ((15*12-12-24)//6 - 4)*3, 5),
 (15,"Emma earns 22 dollars per hour for her regular 36 hours of work. She also works 4 overtime hours paid at one and a half times her regular rate. After 80 dollars are deducted for taxes, how many dollars does Emma take home?",
   844, int(22*36 + 4*22*1.5 - 80), 4),
 (16,"A box contains red and blue marbles in the ratio 3 to 5, and there are 96 marbles in total. Then 12 more red marbles are added to the box. How many red marbles are in the box now?",
   48, 96*3//8 + 12, 4),
 (17,"Two cyclists start 150 kilometers apart and ride toward each other, one at 18 kilometers per hour and the other at 12 kilometers per hour. After how many hours will they be 30 kilometers apart?",
   4, (150-30)//(18+12), 3),
 (18,"A warehouse has 26 boxes with 18 bottles in each box. Workers find that 30 bottles are cracked and throw them away, then they ship out 126 bottles. The remaining bottles are repacked into crates of 24 bottles each. How many full crates do they pack?",
   13, (26*18-30-126)//24, 4),
]
for pid,q,gold,deriv,nsteps in TESTS:
    assert gold == deriv, (pid,gold,deriv)

VOTING_IDS = [1,3,4,6,9,11,13,15]

def render(examples, question):
    parts = []
    for q,steps,ans,_ in examples:
        body = "\n".join(f"{i+1}. {s}" for i,s in enumerate(steps))
        parts.append(f"Question: {q}\nLet's think step by step.\n{body}\nThe answer is {ans}")
    parts.append(f"Question: {question}\nLet's think step by step.")
    return "\n\n".join(parts)

CONDITIONS = {
 "A_simple": SIMPLE[:4],
 "B_complex": COMPLEX,
 "C_many_simple": SIMPLE,
}

def gen(user_prompt, n_tokens=380, temp="0", seed="42"):
    full = f"<|im_start|>user\n{user_prompt}<|im_end|>\n<|im_start|>assistant\n"
    t0 = time.time()
    r = subprocess.run([BIN,"-m",MODEL,"-p",full,"-n",str(n_tokens),
                        "--temp",temp,"--seed",seed,"-t","4","-c","4096",
                        "--no-display-prompt","--log-disable"],
                       capture_output=True, text=True, errors="replace", timeout=600,
                       stdin=subprocess.DEVNULL)
    dt = time.time()-t0
    body = r.stdout
    cut = body.find("\n[ Prompt:")
    if cut < 0: cut = body.find("[ Prompt:")
    if cut >= 0: body = body[:cut]
    starts = [0]
    i = body.rfind(full)
    if i >= 0: starts.append(i+len(full))
    j = body.rfind("... (truncated)")
    if j >= 0: starts.append(j+len("... (truncated)"))
    k = body.rfind("<|im_start|>assistant\n")
    if k >= 0: starts.append(k+len("<|im_start|>assistant\n"))
    body = body[max(starts):]
    body = re.sub(r"[\x00-\x08\x0b-\x1f]","",body)
    body = body.replace("<|im_end|>","").strip()
    # completion may continue with a fresh invented question; cut there
    m = re.search(r"\nQuestion:", body)
    if m: body = body[:m.start()].strip()
    return body, round(dt,1)

def extract(text):
    ms = list(re.finditer(r"[Tt]he answer is[:\s]*\$?\s*(-?[\d,]+(?:\.\d+)?)", text))
    if not ms: return None
    v = ms[-1].group(1).replace(",","")
    f = float(v)
    return int(f) if f == int(f) else f

def count_steps(text):
    # definition: numbered lines ("1." / "2)" at line start) before the final answer line.
    # fallback if none: non-empty lines excluding "Let's think" and the answer line.
    lines = text.split("\n")
    numbered = [l for l in lines if re.match(r"\s*\d+\s*[.)]\s+\S", l)]
    if numbered: return len(numbered), "numbered"
    rest = [l for l in lines if l.strip() and "answer is" not in l.lower()
            and "let's think" not in l.lower() and "let’s think" not in l.lower()]
    return len(rest), "lines_fallback"

def score(pred, gold):
    if pred is None: return False, "format_no_answer"
    if pred == gold: return True, None
    return False, "content_provisional"   # contradiction check done manually afterwards

if __name__ == "__main__" and "--probe" in sys.argv:
    q = ("A club orders 7 boxes of 30 pens, gives 25 pens to new members, and splits "
         "the rest equally among 5 classrooms. How many pens does each classroom get?")
    for name in ("A_simple","B_complex","C_many_simple"):
        p = render(CONDITIONS[name], q)
        raw, dt = gen(p)
        print(f"=== {name} prompt_chars={len(p)} time={dt}s pred={extract(raw)} steps={count_steps(raw)}")
        print(raw[:900]); print()
    sys.exit()

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv)>1 else "greedy"
    path = os.path.join(OUT, "results.json")
    if os.path.exists(path):
        results = json.load(open(path))
    else:
        results = {"greedy": [], "voting_samples": []}
    if mode == "greedy":
        done = {(r["condition"], r["id"]) for r in results["greedy"]}
        for name, examples in CONDITIONS.items():
            for pid,q,gold,_,nsteps in TESTS:
                if (name,pid) in done: continue
                prompt = render(examples, q)
                raw, dt = gen(prompt, temp="0", seed="42")
                pred = extract(raw); ns, how = count_steps(raw)
                ok, err = score(pred, gold)
                results["greedy"].append({
                    "condition":name,"id":pid,"question":q,"gold":gold,
                    "steps_needed_approx":nsteps,"raw_output":raw,"pred":pred,
                    "correct":ok,"error_type":err,"output_steps":ns,
                    "steps_counted_by":how,"seconds":dt,
                    "prompt_chars":len(prompt)})
                print(f"{name:14s} #{pid:2d} gold={gold} pred={pred} ok={ok} steps={ns} {dt}s", flush=True)
                json.dump(results, open(path,"w"), ensure_ascii=False, indent=1)
    elif mode == "voting":
        done = {(r["id"], r["sample"]) for r in results["voting_samples"]}
        for pid,q,gold,_,nsteps in TESTS:
            if pid not in VOTING_IDS: continue
            prompt = render(COMPLEX, q)
            for s in range(6):
                if (pid,s) in done: continue
                raw, dt = gen(prompt, temp="0.7", seed=str(1000+pid*10+s))
                pred = extract(raw); ns, how = count_steps(raw)
                ok, err = score(pred, gold)
                results["voting_samples"].append({
                    "condition":"B_complex","id":pid,"sample":s,"seed":1000+pid*10+s,
                    "question":q,"gold":gold,"raw_output":raw,"pred":pred,
                    "correct":ok,"error_type":err,"output_steps":ns,
                    "steps_counted_by":how,"seconds":dt})
                print(f"vote #{pid:2d} s{s} gold={gold} pred={pred} ok={ok} steps={ns} {dt}s", flush=True)
                json.dump(results, open(path,"w"), ensure_ascii=False, indent=1)
    print("done", mode)
