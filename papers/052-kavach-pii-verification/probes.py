#!/usr/bin/env python3
"""Probe Kavach Q4_K_M via llama-server using the repo's own kavach_extract.py.
All PII in the probe documents is synthetic/fictional (test card number, 555 phone, example names).
generate() is implemented with urllib only (no openai package needed).
"""
import json, sys, time, urllib.request
sys.path.insert(0, ".")
from kavach_extract import extract_pii, redact, build_prompt

BASE = "http://127.0.0.1:18080/v1/chat/completions"

def generate(prompts):
    outs = []
    for p in prompts:
        body = json.dumps({"messages": [{"role": "user", "content": p}],
                           "temperature": 0, "max_tokens": 768}).encode()
        req = urllib.request.Request(BASE, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            d = json.load(r)
        outs.append(d["choices"][0]["message"]["content"] or "")
    return outs

DOCS = {
 "card_example": {
   "text": "Patient Ananya Ramirez, DOB 03/07/1998, MRN 4829-1137, +1-617-555-0142.",
   "expected": ["PERSON", "DOB", "PHONE"]},
 "business_en": {
   "text": "Hi, this is Derek Okafor from Northwind Traders. Reach me at derek.okafor@example.com or on +44 20 7946 0958. My card on file is 4111 1111 1111 1111, expiring 09/28, and the office IP is 192.168.4.21.",
   "expected": ["PERSON", "ORGANIZATION", "EMAIL", "PHONE", "CREDIT_DEBIT_CARD", "CARD_EXPIRY", "IP_ADDRESS"]},
 "clean_doc": {
   "text": "The quarterly report discusses photosynthesis in alpine plants, river sediment transport, and the history of the steam engine. No people, accounts, or contact details are mentioned anywhere in this document.",
   "expected": []},
 "japanese": {
   "text": "連絡先は山田花子です。電話番号は090-1234-5678、メールはhanako.yamada@example.jpです。住所は東京都千代田区千代田1-1です。",
   "expected": ["PERSON", "PHONE", "EMAIL", "ADDRESS"]},
 "transcript": {
   "text": "[00:01:02] Speaker 1: My name is Derek Okafor, please call me on 555-0142 after the meeting.\n[00:01:20] Speaker 2: Thanks, I will note that down.",
   "expected": ["PERSON", "PHONE"]},
}

results = {}
for name, doc in DOCS.items():
    t0 = time.time()
    try:
        res = extract_pii(doc["text"], generate)
        spans = res["spans"]
        results[name] = {"spans": spans, "warnings": res.get("warnings"),
                         "chunks": res.get("chunks"), "seconds": round(time.time()-t0, 1),
                         "redacted": redact(doc["text"], spans),
                         "expected": doc["expected"],
                         "labels_found": sorted(set(s["label"] for s in spans))}
    except Exception as e:
        results[name] = {"error": repr(e), "seconds": round(time.time()-t0, 1)}
    print(name, json.dumps(results[name], ensure_ascii=False)[:800], flush=True)

json.dump(results, open("probe-results.json", "w"), ensure_ascii=False, indent=1)
print("DONE")
