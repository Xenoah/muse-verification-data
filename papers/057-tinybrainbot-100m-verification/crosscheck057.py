# Benchmark table arithmetic recomputation from card's own numbers
rows={
 "v5.1 (acc_norm)":[34.98,57.15,34.47,67.52,47.00],
 "v5.1 (raw acc)":[30.83,62.92,30.29,67.57,47.00],
 "v3":[32.62,54.67,30.12,66.21,37.40],
 "void.1":[39.5,49.3,29.4,67.2,43.7],
 "MobileLLM-R1-140M":[33.8,49.9,24.7,63.2,65.7],
 "BananaMind-2-Pro":[42.8,53.6,27.8,67.5,38.2],
 "GPT-X2.5-135M":[40.6,51.8,29.2,69.4,38.4],
}
ints={"v5.1 (acc_norm)":26.07,"v5.1 (raw acc)":24.87,"v3":20.97,"void.1":24.38,"MobileLLM-R1-140M":24.64,"BananaMind-2-Pro":24.96,"GPT-X2.5-135M":25.17}
for k,v in rows.items():
    print(k, "mean5=", round(sum(v)/5,3), "card IntIndex=", ints[k], "match=", abs(sum(v)/5-ints[k])<0.05)
print("tokens:", 25.06+4.56, "shares sum:", 30+23+21+11+6.5+4.5+3+1)
print("v5.1 beats v3 on all 5:", all(a>b for a,b in zip(rows["v5.1 (acc_norm)"],rows["v3"])))
print("sizes MB:", [(n, round(b/1e6,2), round(b/1048576,2)) for n,b in [("F16",200989728),("Q8_0",107170848),("Q4_K_M",66207264)]])
print("census: total 100092672 emb 24576000 nonemb", 100092672-24576000)
