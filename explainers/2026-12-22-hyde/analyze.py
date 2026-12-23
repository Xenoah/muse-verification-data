#!/usr/bin/env python3
"""Produce analysis.txt + summary.md from results.json with manual hypo error annotations."""
import json, os, re
OUT = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(OUT, "results.json")))

# Manual visual check of greedy hypothetical documents (2026-12-22, by Muse, content-based)
ERRORS = {
 "sky": "一部誤り: 夕方に「長波長がより散乱する」と書いており、散乱の向きが逆（実際は青が散乱で抜ける）",
 "chlorophyll": "誤りなし（吸収・反射の説明は正しい）",
 "tides": "不正確: 第2の膨らみを太陽の引力で説明しており、月による慣性の説明が無い",
 "thunder": "一部誤り: 雷鳴の原因を「地表の加熱による空気の膨張」としており、落雷経路の加熱という機構がずれている",
 "seasons": "誤り: 7月に北半球が太陽から遠ざかる側に傾く、と傾きの向きが逆",
 "rust": "誤りなし",
 "vaccine": "誤りなし（memory細胞への明示は無いが内容は正しい）",
 "richter": "誤りなし",
 "gps": "用語の誤り: triangulation と呼んでいる（正しくは trilateration）。高度12,000マイルは概ね正しい",
 "blackhole": "誤りなし",
 "antibiotics": "誤りなし",
 "rainbow": "概ね正しい（屈折・分散の説明に大きな誤りなし）",
 "lift": "概ね正しい（揚力の説明は簡略化されているが誤りとは言えない）",
 "greenhouse": "誤りなし",
 "superconductor": "誤り: 超伝導体の存在自体を否定する書き出しで、質問の前提と矛盾する内容",
 "dna": "誤りなし",
 "mri": "脱線: CT（X線を使う）に半分寄っており、質問の「X線なし」という条件と混線している",
 "fiber": "誤り: 全反射の例として「空気からガラスへ」と屈折率の向きが逆の例を挙げている",
 "penicillin": "誤りなし",
 "bat": "誤りなし",
}

stops = {}
for log in ["run.log", "run2.log"]:
    p = os.path.join(OUT, log)
    if os.path.exists(p):
        for line in open(p):
            m = re.match(r"(\S+) prompt_tokens=\d+ .* stop=(\S+)", line)
            if m:
                stops[m.group(1)] = m.group(2)
n_trunc = sum(1 for v in stops.values() if v == "n_predict")

lines = []
lines.append("条件別集計（20クエリ、自作コーパス20文書、BM25）")
for c, a in R["aggregate"].items():
    lines.append(f"{c}: Recall@1={a['recall1']:.2f} Recall@5={a['recall5']:.2f} MRR={a['mrr']:.4f} ranks={a['ranks']}")
lines.append("")
lines.append("クエリ別ランク（A=クエリのみ / B=+greedy仮説 / C=+サンプル4件 / D=仮説のみ）と仮説文書greedyの目視事実チェック")
for r in R["records"]:
    c = r["conditions"]
    lines.append(f"{r['qid']}: A={c['A_query_only']['rank']} B={c['B_query_plus_greedy']['rank']} "
                 f"C={c['C_query_plus_4samples']['rank']} D={c['D_greedy_only']['rank']} | {ERRORS[r['qid']]}")
lines.append("")
lines.append(f"生成の停止理由: 全{len(stops)}ジョブ中、n_predict(140トークン上限)到達={n_trunc}件、eog={len(stops)-n_trunc}件")
open(os.path.join(OUT, "analysis.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
