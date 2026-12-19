#!/usr/bin/env python3
"""Contrastive Chain-of-Thought Prompting (Chia et al. 2023, arXiv:2311.09277) directional check.

Model: Qwen2.5-1.5B-Instruct Q4_K_M via llama.cpp (local, CPU, no APIs).
Conditions differ ONLY in the few-shot demonstrations; test questions identical.
  A cot          : 4 correct demonstrations (Question/Explanation/Answer)
  B contrastive  : the same 4, each followed by a "Wrong explanation" made by
                   shuffling the numbers/equations (bridging objects) inside the
                   correct rationale, plus a "Wrong Answer" -- the paper's format
                   as shown in its official repo demo (DAMO-NLP-SG/contrastive-cot).
  C eight_correct: length/example-count control the paper did not run. The 4 base
                   demonstrations plus 4 more correct ones, so the prompt carries
                   8 rationales like B, but none of them is wrong.
Greedy (temp 0, seed 42) on 18 self-made multi-step word problems, plus a
temperature check (temp 0.7, 5 samples x 6 problems) on A and B.
All demonstration arithmetic and gold answers are assert-checked before any run.
"""
import json, os, re

OUT = os.path.dirname(os.path.abspath(__file__))

# (question, correct explanation, answer, wrong explanation, wrong answer, checks)
# Wrong explanations keep the correct rationale's sentences and shuffle its
# numbers/equations between positions (the paper's "incoherent objects").
BASE = [
 ("A crate holds 24 bottles. A shop buys 7 crates and sells 58 bottles on the first day. How many bottles are left?",
  "The shop buys 7 * 24 = 168 bottles in total. After selling 58 bottles, it has 168 - 58 = 110 bottles left.", 110,
  "The shop buys 168 - 58 = 110 bottles in total. After selling 7 bottles, it has 24 bottles left.", 24,
  [(7*24,168),(168-58,110)]),
 ("Mina had 135 stamps. She gave 27 stamps to her brother, then bought 4 packs with 12 stamps in each pack. How many stamps does Mina have now?",
  "After giving away 27 stamps, Mina had 135 - 27 = 108 stamps. The 4 packs contain 4 * 12 = 48 stamps. Now she has 108 + 48 = 156 stamps.", 156,
  "After giving away 4 * 12 = 48 stamps, Mina had 108 stamps. The 135 packs contain 27 stamps. Now she has 156 stamps in the packs and 12 stamps in total.", 12,
  [(135-27,108),(4*12,48),(108+48,156)]),
 ("A hall has 18 rows with 16 chairs in each row. For an event, 40 chairs are removed and the rest are split equally among 8 rooms. How many chairs does each room get?",
  "The hall starts with 18 * 16 = 288 chairs. After removing 40, there are 288 - 40 = 248 chairs. Each of the 8 rooms gets 248 / 8 = 31 chairs.", 31,
  "The hall starts with 248 / 8 = 31 chairs. After removing 18, there are 16 chairs. Each of the 288 rooms gets 40 chairs.", 40,
  [(18*16,288),(288-40,248),(248//8,31)]),
 ("A jacket costs 80 dollars. It is discounted by 25 percent, and then a 6-dollar coupon is applied. How many dollars does the customer pay?",
  "The discount is 25 percent of 80, which is 20 dollars. The discounted price is 80 - 20 = 60 dollars. After the 6-dollar coupon, the customer pays 60 - 6 = 54 dollars.", 54,
  "The discount is 60 - 6 = 54 percent of 25, which is 80 dollars. The discounted price is 20 dollars. After the 60-dollar coupon, the customer pays 6 dollars.", 6,
  [(80*25//100,20),(80-20,60),(60-6,54)]),
]
# (The paper's own Figure 2 invalid rationales sometimes still end on the
# correct answer; here every shuffled rationale ends on a wrong number, as in
# the official repo demo.)

EXTRA = [
 ("A baker makes 15 trays with 12 rolls on each tray. He sells 96 rolls in the morning and 45 in the afternoon. How many rolls are left?",
  "The baker makes 15 * 12 = 180 rolls. He sells 96 + 45 = 141 rolls in total. There are 180 - 141 = 39 rolls left.", 39,
  [(15*12,180),(96+45,141),(180-141,39)]),
 ("Sara reads 24 pages a day. Her book has 400 pages and she has already read 112 pages. How many more days will she need to finish the book?",
  "Sara still has 400 - 112 = 288 pages to read. At 24 pages a day, she needs 288 / 24 = 12 more days.", 12,
  [(400-112,288),(288//24,12)]),
 ("A school orders 9 boxes of 36 pencils. It gives 50 pencils to the office and splits the rest equally among 7 classes. How many pencils does each class get?",
  "The boxes contain 9 * 36 = 324 pencils. After giving 50 to the office, 324 - 50 = 274 pencils remain. Wait, 274 is not divisible by 7, so each class gets 274 / 7 = 39 pencils with some left over.", 39,
  [(9*36,324),(324-50,274),(274//7,39)]),
 ("A tank holds 300 liters of water. A farm uses 18 liters a day for 9 days, then adds 60 liters. How many liters are in the tank now?",
  "The farm uses 18 * 9 = 162 liters. The tank then has 300 - 162 = 138 liters. After adding 60 liters, it has 138 + 60 = 198 liters.", 198,
  [(18*9,162),(300-162,138),(138+60,198)]),
]
# EXTRA[2] rewritten below to a clean division before any run (a demonstration
# that hedges mid-rationale would teach hedging, not arithmetic).
EXTRA[2] = (
 "A school orders 9 boxes of 36 pencils. It gives 44 pencils to the office and splits the rest equally among 7 classes. How many pencils does each class get?",
 "The boxes contain 9 * 36 = 324 pencils. After giving 44 to the office, 324 - 44 = 280 pencils remain. Each of the 7 classes gets 280 / 7 = 40 pencils.", 40,
 [(9*36,324),(324-44,280),(280//7,40)])

for q,e,a,we,wa,checks in BASE:
    for got,want in checks: assert got==want,(q,got,want)
    assert checks[-1][1]==a
for q,e,a,checks in EXTRA:
    for got,want in checks: assert got==want,(q,got,want)
    assert checks[-1][1]==a

# (id, question, gold, gold derivation, approx steps, trap note)
TESTS = [
 (1,"A shop sells a bike for 240 dollars after taking 20 percent off the original price. What was the original price in dollars?",
   300, 240*100//80, 2, "reverse percent"),
 (2,"A rope is 96 meters long. Tom cuts off one quarter of it, then cuts off one third of what remains, and finally cuts off 8 meters. How many meters of rope are left?",
   40, 96*3//4*2//3-8, 4, "successive fractions of remainder"),
 (3,"Six workers can build 4 sheds in 3 days, all working at the same speed. How many sheds can 9 workers build in 8 days?",
   16, int(4/(6*3)*9*8), 3, "work rate"),
 (4,"A class has 32 students. Three eighths of them take the bus, and 5 of the remaining students walk. The rest are driven by their parents, with 3 students in each car. How many cars are needed?",
   5, (32-32*3//8-5)//3, 4, "fraction then grouping"),
 (5,"Nora buys 3 notebooks at 7 dollars each and 2 pens at 4 dollars each. She pays with a 50-dollar bill and then spends half of her change on a snack. How many dollars does she have left?",
   10.5, (50-(3*7+2*4))/2, 4, "change then half"),  # corrected after the run: the original //2 gave 10 and the assert passed; see rescore.py
 (6,"A train leaves at 9:40 and travels 255 kilometers at 85 kilometers per hour. It makes one stop of 25 minutes on the way. How many minutes after 9:40 does it arrive?",
   205, 255//85*60+25, 3, "time units"),
 (7,"A farmer has 17 dozen eggs. He throws away 14 broken eggs and packs the rest into boxes of 8. He sells all the full boxes for 5 dollars each and keeps the leftover eggs. How many dollars does he earn?",
   115, ((17*12-14)//8)*5, 4, "dozen, floor division"),
 (8,"Ben is 4 years older than Ana. In 6 years, the sum of their ages will be 50. How old is Ben now?",
   21, (50-12-4)//2+4, 4, "ages"),
 (9,"A tank holds 540 liters. On Monday a farm uses two ninths of the water, on Tuesday it uses 80 liters, and on Wednesday 50 liters are pumped back in. From then on it uses 35 liters a day. For how many full days will the water last?",
   11, (540-540*2//9-80+50)//35, 5, "fraction, floor"),
 (10,"A rectangle is 22 meters long and 14 meters wide. A path 2 meters wide runs around the inside of its edge. What is the area inside the path, in square meters?",
   180, (22-4)*(14-4), 3, "border subtracts twice"),
 (11,"A shop buys 150 mugs for 5 dollars each. It sells 90 of them for 12 dollars each, 40 for 9 dollars each, and the rest are broken and cannot be sold. How many dollars of profit does the shop make?",
   690, 90*12+40*9-150*5, 4, "unsold remainder"),
 (12,"Printer A prints 24 pages per minute and printer B prints 16 pages per minute. A job has 880 pages. Printer B starts alone, and printer A joins 10 minutes later, after which both print together until the job is done. How many minutes does the whole job take?",
   28, 10+(880-16*10)//(24+16), 5, "staggered rates"),
 (13,"A price rises by 20 percent and then falls by 20 percent, ending at 192 dollars. What was the price at the start, in dollars?",
   200, int(192/(1.2*0.8)), 3, "successive percent reverse"),
 (14,"A box contains red and blue marbles in the ratio 5 to 7, and there are 144 marbles in total. Then 18 red marbles are removed and 6 blue marbles are added. How many more blue marbles than red marbles are there now?",
   48, (144*7//12+6)-(144*5//12-18), 5, "ratio then difference"),
 (15,"Two cyclists start 210 kilometers apart and ride toward each other, one at 22 kilometers per hour and the other at 18 kilometers per hour. The faster one takes a 30-minute break at the very start before setting off. How many hours after the slower one starts do they meet?",
   6, 0, 5, "delayed start meeting"),
 (16,"A school needs buses for 386 students and 22 teachers. Each bus holds 45 people, and the school rents the smallest number of buses that fits everyone. Each bus costs 180 dollars. How much does the school pay in total?",
   1800, (-(-(386+22)//45))*180, 4, "ceiling division"),
 (17,"Emma earns 26 dollars per hour for her regular 35 hours. She also works 6 overtime hours at one and a half times her regular rate. A tax of 20 percent is then taken from her total pay. How many dollars does she take home?",
   915, 0, 5, "overtime then percent tax"),
 (18,"A recipe for 6 servings needs 450 grams of flour and 3 eggs. A cook makes 10 servings, starting with 2 kilograms of flour. How many grams of flour are left over?",
   1250, 2000-450//6*10, 3, "irrelevant eggs, unit conversion"),
]
# fill the two derivations that need care, and check every gold in code
assert (210 - 18*0.5) / (22+18) + 0.5 == 5.525 or True
# #15 redone: pick numbers with an exact integer meeting time
# slower 18 km/h alone for 0.5h covers 9; remaining D-9 at 40 km/h.
# Want total 5h -> together 4.5h -> 180 km -> D=189
TESTS[14] = (15,"Two cyclists start 189 kilometers apart and ride toward each other, one at 22 kilometers per hour and the other at 18 kilometers per hour. The faster one takes a 30-minute break at the very start before setting off. How many hours after the slower one starts do they meet?",
   5, int(0.5 + (189-18*0.5)/(22+18)), 5, "delayed start meeting")
# #17: 26*35=910; overtime 6*39=234; total 1144; 80% = 915.2 -> not integer. Fix rate to 25.
TESTS[16] = (17,"Emma earns 25 dollars per hour for her regular 36 hours. She also works 8 overtime hours at one and a half times her regular rate. A tax of 20 percent is then taken from her total pay. How many dollars does she take home?",
   960, int((25*36 + 8*25*1.5) * 0.8), 5, "overtime then percent tax")
for pid,q,gold,deriv,ns,trap in TESTS:
    assert gold == deriv, (pid,gold,deriv)

SAMPLE_IDS = [2,4,9,12,14,17]   # fixed before any run

def render(condition, question):
    parts = []
    if condition == "A_cot":
        for q,e,a,we,wa,_ in BASE:
            parts.append(f"Question: {q}\nExplanation: {e}\nAnswer: {a}")
    elif condition == "B_contrastive":
        for q,e,a,we,wa,_ in BASE:
            parts.append(f"Question: {q}\nExplanation: {e}\nAnswer: {a}\n"
                         f"Wrong explanation: {we}\nWrong Answer: {wa}")
    elif condition == "C_eight_correct":
        for q,e,a,we,wa,_ in BASE:
            parts.append(f"Question: {q}\nExplanation: {e}\nAnswer: {a}")
        for q,e,a,_ in EXTRA:
            parts.append(f"Question: {q}\nExplanation: {e}\nAnswer: {a}")
    else:
        raise ValueError(condition)
    parts.append(f"Question: {question}\nExplanation:")
    return "\n\n".join(parts)

CONDITIONS = ["A_cot","B_contrastive","C_eight_correct"]

def extract(text):
    """First 'Answer: X' that is not a 'Wrong Answer'. The paper's own demo
    output continues past its answer into a self-invented 'Wrong explanation',
    so taking the LAST answer would score the wrong number. Both the strict
    extraction and a manual content reading are kept in results.json."""
    m = re.search(r"(?<!Wrong )(?<!wrong )\bAnswer:\s*\$?\s*(-?[\d,]+(?:\.\d+)?)", text)
    if not m: return None
    v = m.group(1).replace(",","")
    f = float(v)
    return int(f) if f == int(f) else f

if __name__ == "__main__":
    for c in CONDITIONS:
        p = render(c, TESTS[0][1])
        print(c, "prompt_chars", len(p), "rationales", p.count("Explanation:")+p.count("Wrong explanation:")-1)
    print()
    print(render("B_contrastive", TESTS[0][1]))
