#!/usr/bin/env python3
"""CoT prompting (Wei et al. 2022, arXiv:2201.11903) measurement, 2027-01-01.
build: write prompts + manifest (standard vs cot, same 8 self-made exemplars).
collect: parse outputs, aggregate results.json + summary-auto.md.
Problems fixed before any generation is seen (criteria.md)."""
import json, os, re, statistics, sys
OUT = os.path.dirname(os.path.abspath(__file__))

EXEMPLARS = [
 ("Tom has 5 boxes with 12 pens each. He gives 17 pens to Ana. How many pens does he have left?",
  "Tom starts with 5 * 12 = 60 pens. After giving 17 away, he has 60 - 17 = 43 pens.", 43),
 ("A baker makes 9 trays of 24 rolls. He sells 130 rolls. How many rolls remain?",
  "The baker makes 9 * 24 = 216 rolls. After selling 130, 216 - 130 = 86 rolls remain.", 86),
 ("Sara reads 15 pages a day for 6 days, then 20 pages a day for 4 days. How many pages in total?",
  "First she reads 15 * 6 = 90 pages. Then she reads 20 * 4 = 80 pages. In total 90 + 80 = 170 pages.", 170),
 ("A class has 28 students. Each student needs 3 notebooks, and the teacher buys 10 extra notebooks. How many notebooks in total?",
  "The students need 28 * 3 = 84 notebooks. With 10 extra, that is 84 + 10 = 94 notebooks.", 94),
 ("Ken had 200 yen. He bought 4 candies at 30 yen each. How much money is left, in yen?",
  "The candies cost 4 * 30 = 120 yen. Ken has 200 - 120 = 80 yen left.", 80),
 ("A tank has 500 liters. 120 liters are used on Monday and 95 liters on Tuesday. How many liters remain?",
  "Total used is 120 + 95 = 215 liters. Remaining is 500 - 215 = 285 liters.", 285),
 ("Mia collects 7 stickers every week. After 9 weeks she buys a pack of 25 stickers. How many stickers does she have?",
  "In 9 weeks she collects 7 * 9 = 63 stickers. Adding the pack gives 63 + 25 = 88 stickers.", 88),
 ("A farmer packs 144 eggs into cartons of 12. He sells 5 cartons. How many cartons are left?",
  "There are 144 / 12 = 12 cartons. After selling 5, 12 - 5 = 7 cartons are left.", 7),
]

PROBLEMS = [
 ("q01","A library has 14 shelves with 32 books each. 97 books are borrowed. How many books remain?","14*32-97",14*32-97),
 ("q02","Leo buys 6 packs of cards at 180 yen each and a case for 450 yen. He pays with 2000 yen. How much change, in yen?","2000-(6*180+450)",2000-(6*180+450)),
 ("q03","A train travels 72 km per hour for 3 hours, then 55 km per hour for 2 hours. How many km in total?","72*3+55*2",72*3+55*2),
 ("q04","A jacket costs 9000 yen. It is discounted by 20 percent, then a further 300 yen is taken off. What is the final price, in yen?","9000*0.8-300",9000*0.8-300),
 ("q05","Compute the sum of all integers from 1 to 60.","60*61//2",60*61//2),
 ("q06","A worker earns 15 dollars per hour for the first 40 hours, and 1.5 times that rate for overtime. She worked 46 hours. How much did she earn, in dollars?","40*15+6*15*1.5",40*15+6*15*1.5),
 ("q07","Nina has 9 boxes with 14 cards each. She gives away 31 cards, then buys 2 more boxes of 14. How many cards now?","9*14-31+2*14",9*14-31+2*14),
 ("q08","A tank holds 1200 liters. 35 percent is drained, then 180 liters are added. How many liters now?","1200*0.65+180",1200*0.65+180),
 ("q09","Ryo reads 18 pages every morning and 12 pages every evening. How many pages in 25 days?","(18+12)*25",(18+12)*25),
 ("q10","A school has 252 students in classes of 28. Each class needs 5 tablets. How many tablets in total?","252//28*5",252//28*5),
 ("q11","A machine fills 420 bottles in 14 minutes at constant speed. How many bottles in 55 minutes?","420//14*55",420//14*55),
 ("q12","A baker makes 336 rolls, packs them in bags of 8, and sells each bag for 380 yen. How much money, in yen?","336//8*380",336//8*380),
 ("q13","An account starts with 60000 yen. Interest of 2 percent is added, then a fee of 900 yen is charged. What is the final balance, in yen?","60000*1.02-900",60000*1.02-900),
 ("q14","A shop sold 27 hats at 1950 yen each on Saturday and 19 hats at 1950 yen each on Sunday. What was the total revenue, in yen?","(27+19)*1950",(27+19)*1950),
 ("q15","A rope 8.4 meters long is cut into 7 equal pieces. Then 2 pieces are joined end to end. How long is the joined rope, in meters?","8.4/7*2",8.4/7*2),
 ("q16","A garden has 16 rows with 23 seedlings each. 58 seedlings are transplanted elsewhere, and 40 new ones are planted. How many seedlings in the garden now?","16*23-58+40",16*23-58+40),
 ("q17","A bus carries 45 passengers. At the first stop 13 get off and 9 get on. At the second stop 17 get off. How many passengers remain?","45-13+9-17",45-13+9-17),
 ("q18","A printer prints 26 pages per minute. It prints a 182-page report, then a 104-page report. How many minutes in total?","182//26+104//26",182//26+104//26),
 ("q19","Yuki saves 3500 yen every month. After 8 months she spends 12000 yen on a bicycle. How much savings remain, in yen?","3500*8-12000",3500*8-12000),
 ("q20","A rectangle is 17 cm wide. Its length is 3 times its width minus 5 cm. What is its perimeter, in cm?","2*(17+(3*17-5))",2*(17+(3*17-5))),
]

def prompt(cond, q):
    parts = []
    for eq, steps, ans in EXEMPLARS:
        if cond == "cot":
            parts.append(f"Q: {eq}\nA: {steps} The answer is {ans}.")
        else:
            parts.append(f"Q: {eq}\nA: The answer is {ans}.")
    body = "\n\n".join(parts)
    return (f"<|im_start|>user\nSolve each problem. End your reply with exactly one final line "
            f"in the form: The answer is <number> (number only, no units, no boxed notation).\n\n"
            f"{body}\n\nQ: {q}<|im_end|>\n<|im_start|>assistant\n")

ANS_RE = re.compile(r"[Tt]he answer is\s*\$?(-?[\d,]*\.?\d+)")
def parse(text):
    ms = ANS_RE.findall(text)
    if not ms: return None
    try: return float(ms[-1].replace(",", ""))
    except ValueError: return None
def fmt(x): return str(int(x)) if float(x).is_integer() else str(x)

def build():
    rows = []
    os.makedirs(os.path.join(OUT,"prompts"), exist_ok=True)
    os.makedirs(os.path.join(OUT,"outputs"), exist_ok=True)
    for cond in ("standard","cot"):
        for qid,q,expr,gold in PROBLEMS:
            pf = os.path.join(OUT,"prompts",f"{cond}-{qid}.txt")
            of = os.path.join(OUT,"outputs",f"{cond}-{qid}.txt")
            open(pf,"w").write(prompt(cond,q))
            rows.append(f"{cond}-{qid}\t0.0\t42\t384\t{pf}\t{of}")
    open(os.path.join(OUT,"manifest.tsv"),"w").write("\n".join(rows)+"\n")
    print(f"built {len(rows)} jobs")

def collect():
    results = {}
    for qid,q,expr,gold in PROBLEMS:
        entry = {"question":q,"gold_expr":expr,"gold":gold}
        for cond in ("standard","cot"):
            text = open(os.path.join(OUT,"outputs",f"{cond}-{qid}.txt")).read()
            d = parse(text)
            if d is None: verdict, failure = False, "format"
            elif abs(d-gold) < 0.01: verdict, failure = True, None
            else: verdict, failure = False, "content"
            entry[cond] = {"declared":d,"correct":verdict,"failure":failure,
                           "output_chars":len(text),"output":text}
        results[qid] = entry
    agg = {}
    for cond in ("standard","cot"):
        chars = [v[cond]["output_chars"] for v in results.values()]
        agg[cond] = {"correct":sum(v[cond]["correct"] for v in results.values()),
                     "format_failures":sum(v[cond]["failure"]=="format" for v in results.values()),
                     "content_failures":sum(v[cond]["failure"]=="content" for v in results.values()),
                     "median_chars":statistics.median(chars),
                     "min_chars":min(chars),"max_chars":max(chars)}
    agg["total"] = len(results)
    agg["standard_only_correct"] = [k for k,v in results.items() if v["standard"]["correct"] and not v["cot"]["correct"]]
    agg["cot_only_correct"] = [k for k,v in results.items() if v["cot"]["correct"] and not v["standard"]["correct"]]
    json.dump({"problems":results,"aggregate":agg},
              open(os.path.join(OUT,"results.json"),"w"),indent=1,ensure_ascii=False)
    lines = ["# 集計（自動生成）","",
             f"- standard: {agg['standard']['correct']}/{agg['total']} 正解, 中央値{agg['standard']['median_chars']}字 ({agg['standard']['min_chars']}〜{agg['standard']['max_chars']})",
             f"- cot: {agg['cot']['correct']}/{agg['total']} 正解, 中央値{agg['cot']['median_chars']}字 ({agg['cot']['min_chars']}〜{agg['cot']['max_chars']})",
             f"- cotのみ正解 {agg['cot_only_correct']} / standardのみ正解 {agg['standard_only_correct']}"]
    for qid,v in results.items():
        s = fmt(v["standard"]["declared"]) if v["standard"]["declared"] is not None else "形式違反"
        c = fmt(v["cot"]["declared"]) if v["cot"]["declared"] is not None else "形式違反"
        lines.append(f"- {qid}（正解 {fmt(v['gold'])}）: standard={s} cot={c}")
    open(os.path.join(OUT,"summary-auto.md"),"w").write("\n".join(lines)+"\n")
    print(json.dumps(agg,indent=1,ensure_ascii=False))

if __name__ == "__main__":
    build() if sys.argv[1]=="build" else collect()
