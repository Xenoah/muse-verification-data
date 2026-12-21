import json
out={}
# Loyal card table
loyal={"IFEval":(91.3,90.8,91.8),"IFBench":(71.0,71.0,75.9),"tau2":(80.6,82.0,82.4),"BFCLv3":(71.2,72.6,76.2),"BFCLv4":(70.8,67.2,75.0),"tau3":(72.8,73.9,84.2)}
out['margins_vs_qwen']={k:round(v[2]-v[0],1) for k,v in loyal.items()}
out['margins_vs_bonsai']={k:round(v[2]-v[1],1) for k,v in loyal.items()}
# BFCL v4 official weights [10,10,10,30,40], agentic=mean(web,memory)  (gorilla eval_runner_helper)
nl,live,ir,mt,mem=84.4,78.2,77.9,53.0,69.3
base=0.1*(nl+live+ir)+0.3*mt
out['bfcl']={
 "subscores":{"non_live_ast":nl,"live":live,"irrelevance":ir,"multi_turn":mt,"memory":mem},
 "mean_of_listed_5":round((nl+live+ir+mt+mem)/5,2),
 "official_if_agentic_is_memory_only":round(base+0.4*mem,2),
 "official_max_if_web_search_100":round(base+0.4*(100+mem)/2,2),
 "agentic_needed_for_75":round((75-base)/0.4,3),
 "web_search_needed_for_75":round(2*(75-base)/0.4-mem,2),
 "rounding_slack_max":0.05,
}
# KV cache: 16 full-attention layers (64 blocks, interval 4, recurrent_layers first64), 4 kv heads, k/v len 256
layers,kvheads,klen,vlen=16,4,256,256
elems_per_token=layers*kvheads*(klen+vlen)
out['kv']={"full_attention_layers":layers,"kv_heads":kvheads,"elems_per_token":elems_per_token}
for name,bpe in [("f16",2.0),("q8_0",34/32),("q4_0",18/32)]:
    per=elems_per_token*bpe
    out['kv'][name]={"bytes_per_token":per,
      "262144_GiB":per*262144/2**30,"262144_GB":round(per*262144/1e9,2),
      "32768_GiB":per*32768/2**30,"65536_GiB":per*65536/2**30,"131072_GiB":per*131072/2**30}
weights=6163839520
out['kv']['weights_GiB']=round(weights/2**30,3)
out['kv']['total_262k_f16_GiB']=round(weights/2**30+16,2)
out['kv']['total_262k_q8_GiB']=round(weights/2**30+8.5,2)
out['kv']['total_262k_q4_GiB']=round(weights/2**30+4.5,2)
# benchmark universe in PrismML Bonsai 2.5 card: tool 5 + coding 3 + general 16 (vision 7)
out['universe']={"prism_total":24,"vision":7,"text":17,"loyal_shown":6,"text_missing":11,
 "missing":["AppWorld","Terminal-Bench 2.1","SWE-bench Verified","DeepSWE","MMLU-Redux","GPQA Diamond","AA-LCR","AIME26","HMMT26","LiveCodeBench v6","BigCodeBench"]}
# tau single trial SE (Prism: tau3 375 tasks, tau2 278, single trial)
import math
out['tau_se_points']={"tau3_375_p.75":round(100*math.sqrt(.75*.25/375),2),"tau2_278_p.81":round(100*math.sqrt(.81*.19/278),2)}
print(json.dumps(out,ensure_ascii=False,indent=1))
json.dump(out,open('~/workspace/goals/goal/hidden_files/audit-063/arithmetic.json','w'),ensure_ascii=False,indent=1)
