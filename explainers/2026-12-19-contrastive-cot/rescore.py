#!/usr/bin/env python3
"""Manual content rescoring, done by reading every failure in full.

Two things needed fixing, and both are recorded rather than hidden:
1. Problem 5's gold was my own bug. The derivation used integer division
   ((50-29)//2 = 10) for "half of 21 dollars", so the assert passed while the
   real answer is 10.5. All three conditions answered 10.5.
2. Strict extraction misreads answers stated in another unit or reached
   without an Answer line. A-06 answered "3 hours and 25 minutes" (205
   minutes, correct). C-08 derived 21 in the text and then hit the token cap
   before writing an Answer line. C-06 answered 12:45, the arrival time
   rather than the duration asked for, so it stays wrong as a format
   violation (it declared a different quantity).
"""
import json, os, re
D=os.path.dirname(os.path.abspath(__file__))
r=json.load(open(os.path.join(D,"results.json")))
notes={
 "A_cot-05":(10.5,True,"gold bug: 21/2=10.5, not 10"),
 "B_contrastive-05":(10.5,True,"gold bug: 21/2=10.5, not 10"),
 "C_eight_correct-05":(10.5,True,"gold bug: 21/2=10.5, not 10"),
 "A_cot-06":(205,True,"answered 3h25m = 205 minutes; strict extraction took the 3"),
 "C_eight_correct-06":(None,False,"format violation: declared 12:45 (arrival time), not the duration asked"),
 "C_eight_correct-08":(21,True,"derived B=21 in text, token cap before Answer line"),
 "A_cot-08":(None,False,"format violation: token cap at A=17, no answer reached"),
 "B_contrastive-08":(None,False,"format violation: token cap at A=17, no answer reached"),
 "B_contrastive-10":(128,False,"content error, and the gold 180 was written as its own Wrong Answer"),
}
for x in r["greedy"]:
    if x["id"]==5: x["gold"]=10.5; x["gold_corrected"]="was 10; integer-division bug in the derivation"
    if x["name"] in notes:
        p,ok,note=notes[x["name"]]
        x["pred_content"]=p; x["correct_content"]=ok; x["scoring_note"]=note
    else:
        x["pred_content"]=x["pred_strict"]; x["correct_content"]=x["correct_strict"]
    if not x["correct_content"] and "scoring_note" not in x:
        x["scoring_note"]="content error"
    # did the model copy its own explanation into the Wrong explanation slot?
    m=re.split(r"[Ww]rong explanation:",x["raw_output"])
    if len(m)>1:
        head=re.sub(r"\s+"," ",m[0]).strip()
        tail=re.sub(r"\s+"," ",m[1]).strip()
        x["wrong_slot_copies_explanation"]= tail[:120] in head if len(tail)>=120 else tail[:60] in head
r["rescoring"]="see rescore.py; problem 5 gold corrected 10 -> 10.5 (my integer-division bug), unit/truncation cases read manually"
json.dump(r,open(os.path.join(D,"results.json"),"w"),ensure_ascii=False,indent=1)
b=[x for x in r["greedy"] if x["condition"]=="B_contrastive"]
print("B wrong-explanation slot present",sum(x["wrote_wrong_explanation"] for x in b),
      "copies its own explanation",sum(1 for x in b if x.get("wrong_slot_copies_explanation")))
