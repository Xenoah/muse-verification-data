import json, sys
sys.path.insert(0, "ifeval_official")
from instructions_registry import INSTRUCTION_DICT

rows = [json.loads(l) for l in open("ifeval-responses.jsonl")]
strict_prompt = strict_inst = loose_prompt = loose_inst = 0
total_inst = 0
per_type = {}
details = []
for r in rows:
    res_strict, res_loose = [], []
    for iid, kw in zip(r["instruction_id_list"], r["kwargs"]):
        cls = INSTRUCTION_DICT[iid]
        inst = cls(iid)
        inst.build_description(**{k: v for k, v in kw.items() if v is not None})
        s = bool(inst.check_following(r["response"]))
        # loose: official loose variants (strip markdown emphasis / first-line etc.)
        variants = [r["response"]]
        txt = r["response"]
        variants.append(txt.replace("*", ""))
        lines = txt.split("\n")
        if lines:
            variants.append("\n".join(lines[1:]) if len(lines) > 1 else txt)
        l = any(bool(inst.check_following(v)) for v in variants)
        res_strict.append(s); res_loose.append(l)
        total_inst += 1
        d = per_type.setdefault(iid, {"n": 0, "strict": 0, "loose": 0})
        d["n"] += 1; d["strict"] += int(s); d["loose"] += int(l)
    strict_prompt += int(all(res_strict)); loose_prompt += int(all(res_loose))
    strict_inst += sum(res_strict); loose_inst += sum(res_loose)
    details.append({"key": r["key"], "strict": res_strict, "loose": res_loose,
                    "instruction_id_list": r["instruction_id_list"]})
n = len(rows)
out = {"n_prompts": n, "n_instructions": total_inst,
       "strict_prompt_acc": round(strict_prompt / n * 100, 2),
       "strict_inst_acc": round(strict_inst / total_inst * 100, 2),
       "loose_prompt_acc": round(loose_prompt / n * 100, 2),
       "loose_inst_acc": round(loose_inst / total_inst * 100, 2),
       "per_type": per_type, "details": details}
json.dump(out, open("ifeval-results.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ("details", "per_type")}, indent=1))
for k, v in sorted(per_type.items()):
    print(k, v)
