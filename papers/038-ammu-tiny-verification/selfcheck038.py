import json, re
bench=json.load(open("bench-results.json")); graph=json.load(open("onnx-graph.json")); ja=json.load(open("ja-probe.json"))
paper=open("../paper-038-ammu-tiny-verification.md").read()
for s in ["95.37","98.79","95.56","93.53","94,661,332","90.28","128,133,624","122.20","26.12","32,031,820","20,750,631","11,281,189","19,341,312","7.70","15.83","116.7","72.95","50.6","600.5","0.9992","0.5917","2,017","2,002"]:
    print(("OK " if s in paper else "MISSING "), s)
print("email pattern count:", len(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", paper)))
print("headings:", re.findall(r"^## .*", paper, re.M))
print("chars:", len(paper))
print("f1 overall", bench["full_test"]["macro_f1"], "confusion sum", sum(sum(r) for r in bench["full_test"]["confusion"]))
print("int8 share %.1f" % (11281189/32031820*100), "emb share %.1f" % (19341312/32031820*100), "fp32 share %.1f" % (20750631/32031820*100))
print("retention blog-internal %.2f" % (95.44/96.23*100))
print("ja probe preds:", [(r["prompt"][:10], r["pred"]) for r in ja])
