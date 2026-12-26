#!/usr/bin/env python3
"""IRCoT (Trivedi et al. 2022) measurement, 2026-12-26.
Stages:
  stage1: BM25 OneR retrieval + build step-generation jobs for IRCoT, run externally via runner.
  stage2: after step outputs exist, build IRCoT/Oracle retrieval + final-answer jobs for OneR and IRCoT.
  collect: aggregate retrieval recall and QA accuracy from all outputs.
Corpus/questions/gold are fixed in this file before any generation is seen.
"""
import json, math, os, re, sys, time
from collections import Counter

OUT = os.path.dirname(os.path.abspath(__file__))

# (qid, question, docA, docB, bridge, answer, gold_step_sentence)
CHAINS = [
 ("q01", "In what country was the Kestrel-9 rocket manufactured?",
  "The Kestrel-9 is a small orbital rocket developed for satellite launches. The Kestrel-9 rocket was manufactured by Vostan Aerospace, which handled its airframe, engines and final assembly.",
  "Vostan Aerospace is an aerospace manufacturer founded in 1987. Vostan Aerospace is headquartered in Tarnovia, and all of its factories and test sites are located in Tarnovia.",
  "Vostan Aerospace", "Tarnovia",
  "The Kestrel-9 rocket was manufactured by Vostan Aerospace."),
 ("q02", "In what city was the author of the novel The Glass Orchard born?",
  "The Glass Orchard is a 2011 novel about a family of orchard keepers. The Glass Orchard was written by the novelist Mirela Chen, whose later works include The Salt Road.",
  "Mirela Chen is a novelist known for quiet rural fiction. Mirela Chen was born in the city of Velora and spent her childhood there before moving abroad to study literature.",
  "Mirela Chen", "Velora",
  "The author of The Glass Orchard is Mirela Chen."),
 ("q03", "What language is spoken in the country where the Brindle River begins?",
  "The Brindle River is a 900 kilometer river famous for its red clay banks. The Brindle River begins in the highlands of Ostravia, from where it flows south across two borders.",
  "Ostravia is a landlocked country in the northern mountains. The official language of Ostravia is Ostravian, spoken by nearly all of its residents, and its capital is Bregan.",
  "Ostravia", "Ostravian",
  "The Brindle River begins in Ostravia."),
 ("q04", "Who founded the company that built the Halden Bridge?",
  "The Halden Bridge is a suspension bridge completed in 1974 and still the longest in its region. The Halden Bridge was built by Corvath Engineering, a firm specializing in large steel structures.",
  "Corvath Engineering is a construction company that builds bridges and tunnels. Corvath Engineering was founded by Elias Corvath in 1931 and remains family owned.",
  "Corvath Engineering", "Elias Corvath",
  "The Halden Bridge was built by Corvath Engineering."),
 ("q05", "What is the capital of the kingdom where the board game Zenthara was invented?",
  "Zenthara is a strategy board game played on a hexagonal board with glass pieces. Zenthara was invented in the kingdom of Pellund, where it is still played at winter festivals.",
  "Pellund is a small northern kingdom ruled from its old royal seat. The capital of Pellund is Dravik, a port city known for its fish markets and stone warehouses.",
  "Pellund", "Dravik",
  "Zenthara was invented in the kingdom of Pellund."),
 ("q06", "In what year was the university that employs Professor Aldana Ruiz founded?",
  "Aldana Ruiz is a professor of marine biology who studies deep sea corals. Professor Aldana Ruiz is employed by the University of Santerra, where she leads the oceanography institute.",
  "The University of Santerra is a public university with a large marine research station. The University of Santerra was founded in 1889 and is one of the oldest universities in its province.",
  "University of Santerra", "1889",
  "Professor Aldana Ruiz is employed by the University of Santerra."),
 ("q07", "What currency is used in the country where the singer Luma Ferreira was born?",
  "Luma Ferreira is a singer known for ballads accompanied by a twelve string guitar. Luma Ferreira was born in Quandara and began singing in its harbor taverns as a teenager.",
  "Quandara is a coastal country exporting coffee and copper. The currency of Quandara is the quandar, issued by its central bank in six denominations.",
  "Quandara", "quandar",
  "Luma Ferreira was born in Quandara."),
 ("q08", "Who painted the portrait that hangs in the lobby of the Merrit Hotel?",
  "The Merrit Hotel is a grand hotel opened in 1920, famous for its marble staircase. A large portrait hangs in the lobby of the Merrit Hotel, commissioned for the hotel opening.",
  "The lobby portrait of the Merrit Hotel depicts the hotel founder. The portrait was painted by the artist Sofia Lindqvist, who signed it in the lower right corner in 1920.",
  "Sofia Lindqvist", "Sofia Lindqvist",
  "The portrait in the lobby of the Merrit Hotel was painted by Sofia Lindqvist."),
 ("q09", "What is the population of the city where the Tallow Festival is held?",
  "The Tallow Festival is an autumn festival where candles are floated down a river at dusk. The Tallow Festival is held every year in the city of Braskem, drawing visitors from the whole valley.",
  "Braskem is a river city known for its candle workshops and old mills. The population of Braskem is 84,000 according to the most recent census, making it a mid sized city.",
  "Braskem", "84,000",
  "The Tallow Festival is held in the city of Braskem."),
 ("q10", "In what ocean is the island that belongs to the nation of Kelvarra located?",
  "Kelvarra is a small island nation whose flag shows a silver anchor. Kelvarra owns the island of Thespia, its only overseas territory, administered from the capital.",
  "Thespia is a volcanic island with a single harbor town and an old lighthouse. Thespia is located in the Meridian Ocean, far from the mainland shipping routes.",
  "Thespia", "Meridian Ocean",
  "The island that belongs to Kelvarra is Thespia."),
 ("q11", "What instrument does the leader of the orchestra that performed the opera Selene play?",
  "Selene is an opera in three acts first staged in 1905. The opera Selene was performed by the Orchestra of Valmont during its celebrated revival season.",
  "The Orchestra of Valmont is a symphony orchestra based in a converted railway hall. The Orchestra of Valmont is led by conductor Mara Ilves, who also plays the cello in chamber concerts.",
  "Orchestra of Valmont", "cello",
  "The opera Selene was performed by the Orchestra of Valmont."),
 ("q12", "How tall is the mountain that overlooks the town of Pindle Ford?",
  "Pindle Ford is a small town built around a shallow river crossing. The town of Pindle Ford is overlooked by Mount Calloway, whose snow line is visible from the main street.",
  "Mount Calloway is a granite mountain popular with climbers in summer. Mount Calloway is 2,914 meters tall, measured from its base camp plateau to the summit cross.",
  "Mount Calloway", "2,914 meters",
  "The town of Pindle Ford is overlooked by Mount Calloway."),
 ("q13", "What is the name of the spouse of the director of the film Winter Harbor?",
  "Winter Harbor is a 1998 film about a lighthouse keeper and his daughter. The film Winter Harbor was directed by Tomas Riedel, his third feature film.",
  "Tomas Riedel is a film director known for slow coastal dramas. Tomas Riedel is married to the actress Ingrid Halvorsen, who appeared in two of his films.",
  "Tomas Riedel", "Ingrid Halvorsen",
  "The film Winter Harbor was directed by Tomas Riedel."),
 ("q14", "In what year did the railway that serves the village of Ostenmere open?",
  "Ostenmere is a village of stone cottages around a green. The village of Ostenmere is served by the Calder Valley Railway, its only public transport link.",
  "The Calder Valley Railway is a single track railway running through farmland and woods. The Calder Valley Railway opened in 1876, originally to carry coal to the river port.",
  "Calder Valley Railway", "1876",
  "The village of Ostenmere is served by the Calder Valley Railway."),
 ("q15", "What color is the roof of the headquarters of the company that makes Brindle soap?",
  "Brindle soap is a handmade soap sold in paper wrappers at craft markets. Brindle soap is made by the Halloway Soap Company, a small family business.",
  "The Halloway Soap Company makes soaps and candles in a converted barn. The headquarters of the Halloway Soap Company has a distinctive green roof, visible from the main road.",
  "Halloway Soap Company", "green",
  "Brindle soap is made by the Halloway Soap Company."),
 ("q16", "Who wrote the anthem of the republic where the Corvath Desert lies?",
  "The Corvath Desert is a cold desert known for its striped rock formations. The Corvath Desert lies in the republic of Sandovia, covering most of its northern province.",
  "Sandovia is a republic whose anthem is sung at school assemblies. The national anthem of Sandovia was written by the composer Pavel Durek in the year of independence.",
  "Sandovia", "Pavel Durek",
  "The Corvath Desert lies in the republic of Sandovia."),
 ("q17", "What is the main export of the province where Lake Tamsin is located?",
  "Lake Tamsin is a deep lake famous for its floating reed islands. Lake Tamsin is located in the province of Grelland, near its border with the mountains.",
  "Grelland is an agricultural province of orchards and grain fields. The main export of Grelland is wheat, shipped from its river ports to buyers overseas.",
  "Grelland", "wheat",
  "Lake Tamsin is located in the province of Grelland."),
 ("q18", "How many students attend the school that won the Regional Chess Cup in 2019?",
  "The Regional Chess Cup is a school tournament held every spring. The Regional Chess Cup in 2019 was won by Brindlewood School, beating forty other schools.",
  "Brindlewood School is a secondary school with a strong chess tradition. Brindlewood School has 640 students enrolled across six year groups.",
  "Brindlewood School", "640",
  "The Regional Chess Cup in 2019 was won by Brindlewood School."),
 ("q19", "What animal is the mascot of the football club based in the city of Norwick?",
  "Norwick is a port city with a large fish market and a ferry terminal. The football club based in Norwick is Norwick United, founded by dock workers.",
  "Norwick United is a football club playing in red and white stripes. The mascot of Norwick United is a fox, shown on the club crest holding a football.",
  "Norwick United", "fox",
  "The football club based in the city of Norwick is Norwick United."),
 ("q20", "In what month does the harvest festival of the village of Eldermere take place?",
  "Eldermere is a village surrounded by apple orchards and cider presses. The harvest festival of Eldermere is organized by the farming cooperative of the village.",
  "The harvest festival of Eldermere closes the apple season each year. The Eldermere harvest festival takes place in October, when the last orchards are picked.",
  "Eldermere", "October",
  "The harvest festival takes place in the village of Eldermere."),
]

DISTRACTORS = [
 ("d01", "The city council approved a new budget for road repairs, allocating funds to resurface the main street and replace old street lamps across the old town district this winter."),
 ("d02", "A local bakery won a regional prize for its rye bread, which is baked in a wood fired oven and sold at the Saturday market together with honey and cheese."),
 ("d03", "The weather service forecast heavy rain for the weekend, warning ferry operators and farmers to secure equipment before the storm arrives from the west."),
 ("d04", "Engineers inspected the old dam and reported that its concrete spillway needs reinforcement before the spring thaw raises the water level in the reservoir."),
 ("d05", "The museum extended its opening hours for the summer exhibition of maritime paintings, which includes ship models, charts and sailors diaries from the last century."),
 ("d06", "A new ferry route connects the harbor with the nearby islands twice a day, carrying passengers, bicycles and small cargo in both directions."),
 ("d07", "The orchestra announced its winter program, featuring symphonies, chamber concerts in the town hall and a charity performance for local schools."),
 ("d08", "Farmers in the valley reported a good wheat harvest this year, helped by steady rain in spring and a warm, dry August for drying the grain."),
 ("d09", "The railway company published a new timetable with later evening trains and extra carriages during the festival season for visitors."),
 ("d10", "A documentary crew filmed the lighthouse keepers during the autumn storms, recording their daily routines of lamp maintenance and weather logs."),
 ("d11", "The university library digitized its collection of old maps, making thousands of charts available to students and researchers through its website."),
 ("d12", "Soap makers at the craft fair demonstrated traditional methods, stirring olive oil and lye in copper pots and cutting the finished bars by hand."),
 ("d13", "The chess club held its annual open tournament in the community hall, with sixty players competing over five rounds during the weekend."),
 ("d14", "Mountain guides warned hikers that snow remains on the high passes and advised carrying crampons, maps and extra food for the crossing."),
 ("d15", "The film festival screened restored classics in the old cinema, including silent movies accompanied by a pianist in the evening shows."),
 ("d16", "Island farmers grow potatoes and keep sheep on small fields enclosed by stone walls, selling wool and cheese at the weekly market."),
 ("d17", "The hotel association reported record bookings for the summer, with guests arriving for the music festival and the sailing regatta."),
 ("d18", "A new bridge over the canal opened to cyclists and pedestrians, shortening the route between the station and the university campus."),
 ("d19", "The national bank kept its interest rate unchanged, citing stable prices and steady employment in its quarterly statement to the press."),
 ("d20", "School children planted an orchard behind the gymnasium, with apple, pear and plum trees that the classes will tend through the year."),
]

FAKE_BRIDGES = ["Zorath Industries", "Helena Voss", "Namarra", "Dunmore Works", "Kingdom of Seltia", "University of Corvina", "Tavira", "Anders Beck", "Millbrook", "Sargasso Island", "Orchestra of Fenwick", "Mount Brantholme", "Erik Sandoval", "Ravenna Line", "Pellmore Company", "Vostria", "Hallow Province", "Kingsway School", "Eastvale Rovers", "Thornbury"]
FAKE_ANSWERS = ["Seltovia", "Corvina City", "Seltian", "Marcus Dunmore", "Alderport", "1742", "selt", "Anders Beck", "12,400", "Azurian Sea", "violin", "1,203 meters", "Clara Sandoval", "1901", "red", "Ivan Sorel", "timber", "215", "badger", "March"]
DOCS = []
for qid, q, da, db, bridge, ans, step in CHAINS:
    DOCS.append((qid + "a", da)); DOCS.append((qid + "b", db))
DOCS += DISTRACTORS
# Hard decoys (added after criteria were fixed, before any generation was seen; recorded in desk-check):
# for each chain, two copies of docB with bridge and answer replaced by fake names.
# They share every generic word with the gold docB, so a question-only query cannot
# distinguish them; only a query containing the true bridge name can.
for i, (qid, q, da, db, bridge, ans, step) in enumerate(CHAINS):
    for k in range(2):
        fb = FAKE_BRIDGES[(i + k * 7) % len(FAKE_BRIDGES)]
        fa = FAKE_ANSWERS[(i + k * 5) % len(FAKE_ANSWERS)]
        decoy = db.replace(bridge, fb).replace(ans, fa)
        DOCS.append((f"{qid}x{k+1}", decoy))
GOLD_DOCS = {qid: [qid + "a", qid + "b"] for qid, *_ in CHAINS}

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

class BM25:
    def __init__(self, docs):
        self.ids = [i for i, _ in docs]
        self.toks = {i: tokens(t) for i, t in docs}
        self.len = {i: len(v) for i, v in self.toks.items()}
        self.avgdl = sum(self.len.values()) / max(1, len(self.len))
        self.df = Counter()
        for v in self.toks.values():
            for w in set(v): self.df[w] += 1
        self.N = len(docs)
    def rank(self, query_text, k1=1.5, b=0.75):
        q = Counter(tokens(query_text)); scores = {}
        for doc_id in self.ids:
            tf = Counter(self.toks[doc_id]); s = 0.0
            for w, qw in q.items():
                if w not in tf: continue
                idf = math.log(1 + (self.N - self.df[w] + 0.5) / (self.df[w] + 0.5))
                denom = tf[w] + k1 * (1 - b + b * self.len[doc_id] / self.avgdl)
                s += qw * idf * (tf[w] * (k1 + 1) / denom)
            scores[doc_id] = s
        return sorted(self.ids, key=lambda i: -scores[i]), scores

BM = BM25(DOCS)
DOCTEXT = dict(DOCS)

def wrap(p):
    return f"<|im_start|>user\n{p}<|im_end|>\n<|im_start|>assistant\n"

def write_jobs(jobs, manifest_name):
    P = os.path.join(OUT, "prompts"); O = os.path.join(OUT, "outputs")
    os.makedirs(P, exist_ok=True); os.makedirs(O, exist_ok=True)
    with open(os.path.join(OUT, manifest_name), "w") as f:
        for j in jobs:
            pf = os.path.join(P, j["name"] + ".txt")
            open(pf, "w").write(wrap(j["prompt"]))
            f.write("\t".join([j["name"], str(j["temp"]), str(j["seed"]), str(j["npred"]), pf, os.path.join(O, j["name"] + ".txt")]) + "\n")
    return jobs

if sys.argv[1] == "stage1":
    retr = {}
    jobs = []
    for qid, q, da, db, bridge, ans, step in CHAINS:
        oner, _ = BM.rank(q); oner = oner[:4]
        first2, _ = BM.rank(q); first2 = first2[:2]
        retr[qid] = dict(question=q, oner=oner, ircot_first=first2, gold=GOLD_DOCS[qid], answer=ans, bridge=bridge)
        ctx = "\n".join(f"Passage: {DOCTEXT[d]}" for d in first2)
        p = (f"Read the passages and write exactly one short reasoning sentence that states the intermediate fact needed to answer the question. "
             f"Do not give the final answer yet.\n\n{ctx}\n\nQuestion: {q}\nReasoning sentence:")
        jobs.append(dict(name=f"step-{qid}", cond="step", qids=[qid], temp=0.0, seed=42, npred=64, prompt=p))
    json.dump(retr, open(os.path.join(OUT, "retrieval_stage1.json"), "w"), indent=1, ensure_ascii=False)
    write_jobs(jobs, "manifest_step.tsv")
    json.dump(dict(jobs=jobs), open(os.path.join(OUT, "jobs_step.json"), "w"), indent=1)
    print("stage1 retrieval done; step jobs:", len(jobs))
    for qid, r in retr.items():
        print(qid, "oner", r["oner"], "first2", r["ircot_first"], "gold", r["gold"])

elif sys.argv[1] == "stage2":
    retr = json.load(open(os.path.join(OUT, "retrieval_stage1.json")))
    jobs = []
    full = {}
    for qid, q, da, db, bridge, ans, step_gold in CHAINS:
        step_out_path = os.path.join(OUT, "outputs", f"step-{qid}.txt")
        step_text = open(step_out_path).read().strip() if os.path.exists(step_out_path) else ""
        step_first_line = step_text.split("\n")[0].strip() if step_text else ""
        add, _ = BM.rank(step_first_line); add = [d for d in add if d not in retr[qid]["ircot_first"]][:2]
        ircot = retr[qid]["ircot_first"] + add
        oadd, _ = BM.rank(step_gold); oadd = [d for d in oadd if d not in retr[qid]["ircot_first"]][:2]
        oracle = retr[qid]["ircot_first"] + oadd
        full[qid] = dict(**retr[qid], step_generated=step_text, ircot=ircot, oracle=oracle)
        for cond, docs in (("oner", retr[qid]["oner"]), ("ircot", ircot)):
            ctx = "\n".join(f"Passage: {DOCTEXT[d]}" for d in docs)
            p = (f"Answer the question using only the passages. Give a brief reason, then finish with the line 'The answer is <answer>'.\n\n{ctx}\n\nQuestion: {q}\nAnswer:")
            jobs.append(dict(name=f"ans-{cond}-{qid}", cond=cond, qids=[qid], temp=0.0, seed=42, npred=48, prompt=p))
    json.dump(full, open(os.path.join(OUT, "retrieval_full.json"), "w"), indent=1, ensure_ascii=False)
    write_jobs(jobs, "manifest_ans.tsv")
    print("stage2 jobs:", len(jobs))
    for qid, r in full.items():
        print(qid, "ircot", r["ircot"], "oracle", r["oracle"], "step:", r["step_generated"][:100])

elif sys.argv[1] == "collect":
    full = json.load(open(os.path.join(OUT, "retrieval_full.json")))
    stats = {}
    for logname in ("run_step.log", "run_ans.log"):
        lp = os.path.join(OUT, logname)
        if not os.path.exists(lp): continue
        for line in open(lp):
            m = re.match(r"(\S+) prompt_tokens=(\d+) reused=(\d+) prompt_s=([\d.]+) gen_tokens=(\d+) total_s=([\d.]+)", line)
            if m: stats[m.group(1)] = dict(prompt_tokens=int(m.group(2)), gen_tokens=int(m.group(5)), total_s=float(m.group(6)))
    def load(name):
        p = os.path.join(OUT, "outputs", name + ".txt")
        return open(p).read().strip() if os.path.exists(p) else ""
    records = []
    for qid, q, da, db, bridge, ans, step_gold in CHAINS:
        r = full[qid]
        rec = dict(qid=qid, question=q, gold_answer=ans, bridge=bridge, gold_docs=r["gold"],
                   oner_docs=r["oner"], ircot_docs=r["ircot"], oracle_docs=r["oracle"],
                   step_generated=r["step_generated"])
        for cond in ("oner", "ircot", "oracle"):
            docs = r[cond] if cond != "oner" else r["oner"]
            hits = [d for d in r["gold"] if d in docs]
            rec[cond + "_pair"] = len(hits) == 2
            rec[cond + "_doc_recall"] = len(hits) / 2
            rec[cond + "_docB"] = r["gold"][1] in docs
        for cond in ("oner", "ircot"):
            text = load(f"ans-{cond}-{qid}"); rec[cond + "_raw"] = text
            m = re.findall(r"The answer is\s+(.+?)(?:\.|$)", text, flags=re.M)
            declared = m[-1].strip().strip(".") if m else None
            rec[cond + "_declared"] = declared
            rec[cond + "_format"] = "answer_form" if m else "no_answer_form"
            rec[cond + "_correct"] = bool(declared and declared.lower() == ans.lower())
        records.append(rec)
    def agg(cond):
        n = len(records)
        return dict(pair_recall=round(sum(r[cond + "_pair"] for r in records) / n, 4),
                    doc_recall=round(sum(r[cond + "_doc_recall"] for r in records) / n, 4),
                    docB_recall=round(sum(r[cond + "_docB"] for r in records) / n, 4))
    qa = {}
    for cond in ("oner", "ircot"):
        qa[cond] = dict(correct=sum(r[cond + "_correct"] for r in records), total=len(records),
                        accuracy=round(sum(r[cond + "_correct"] for r in records) / len(records), 4),
                        format_violations=sum(1 for r in records if r[cond + "_format"] != "answer_form"))
    results = dict(
        paper="Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions (Trivedi et al., arXiv:2212.10509)",
        model="Qwen2.5-1.5B-Instruct Q4_K_M (GGUF)",
        engine="llama.cpp libllama custom runner.c (same binary as 2026-12-20..25 runs), 1 thread, n_ctx 4096",
        environment="no GPU, shared CPU, ~8 GiB RAM, local only, zero cost",
        generation="temp 0 (greedy), step n_predict 64, answer n_predict 48, 20 self-made fictional multi-hop questions, corpus 60 docs (40 gold + 20 distractors), BM25 k1=1.5 b=0.75, budget 4 docs per condition",
        collected_at=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        retrieval={c: agg(c) for c in ("oner", "ircot", "oracle")}, qa=qa,
        job_stats=stats, records=records)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(dict(retrieval=results["retrieval"], qa=qa), indent=1))
    for r in records:
        print(r["qid"], "pair oner/ircot/oracle", r["oner_pair"], r["ircot_pair"], r["oracle_pair"],
              "| ans oner", r["oner_declared"], r["oner_correct"], "| ircot", r["ircot_declared"], r["ircot_correct"], "| step:", r["step_generated"][:80])
