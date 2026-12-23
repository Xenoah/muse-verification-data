import json,os,glob,re,collections
os.chdir(os.path.expanduser('~/workspace/goals/goal/hidden_files/audit-064'))
api=json.load(open('hf-api.json')); files=[x['rfilename'] for x in api['siblings']]
evals=[f for f in files if f.startswith('evals/')]
print('total files',len(files),'evals/',len(evals))
print('ppl files:',[f for f in files if 'ppl' in f.lower()])
print('v19 files:',[f for f in files if 'v19' in f])
print('v17 evals:',[f for f in evals if 'v17' in f]); print('v13_2 evals:',[f for f in evals if 'v13_2' in f])
print('v5/v6/v7 evals:',[f for f in evals if re.search(r'sftv[567][^0-9]',f)])
print('base 100k ppl 47.59 file?', [f for f in files if '100' in f])
print('heldout corpus file?',[f for f in files if 'heldout' in f or 'fineweb' in f.lower()])
print()
# dump small ppl/base jsons
for f in sorted(glob.glob('evals_all/evals/*ppl*')+glob.glob('evals_all/evals/eval_base*')+glob.glob('evals_all/evals/eval_stable*')+glob.glob('evals_all/evals/eval_sftv3b*')+glob.glob('evals_all/eval_*.json')):
    print(f, json.load(open(f)))
print()
# golden jsonl reaggregate
rows=[json.loads(l) for l in open('evals/eval_sftv19final_step4600_golden40.jsonl')]
g=json.load(open('evals/eval_sftv19final_step4600_golden40.json'))
print('golden40 json',g)
print('jsonl n',len(rows),'score sum',sum(r['score'] for r in rows),'calls',sum(r['call_ok'] for r in rows),
      'grounded',sum(r['grounded'] for r in rows),'tools',collections.Counter(r['tool'] for r in rows),
      'score==.5call+.5g all?',all(r['score']==.5*r['call_ok']+.5*r['grounded'] for r in rows),
      'keys',sorted({k for r in rows for k in r}))
print('per tool grounded',{t:(sum(r['grounded'] for r in rows if r['tool']==t),sum(r['tool']==t for r in rows)) for t in ('search','fetch','read_file')})
reg=[json.loads(l) for l in open('evals/eval_sftv19final_step4600_regression24.jsonl')]
rj=json.load(open('evals/eval_sftv19final_step4600_regression24.json')); print('regression json',rj)
print('jsonl n',len(reg),'pass',sum(r['pass'] for r in reg),
      {c:(sum(r['pass'] for r in reg if r['category']==c),sum(r['category']==c for r in reg)) for c in {r['category'] for r in reg}})
print()
# older golden rows reaggregate vs card table
for f in sorted(glob.glob('evals_all/evals/*golden40.json')):
    d=json.load(open(f))
    if 'rows' in d:
        r=d['rows']; print(os.path.basename(f),'label',d.get('label'),'score',d['score'],'rowsum',sum(x['score'] for x in r),
          'calls',sum(x['call_ok'] for x in r),'grounded',sum(x['grounded'] for x in r),'n',len(r),'ckpt',d.get('checkpoint'))
print()
# all other eval summaries
for f in sorted(glob.glob('evals_all/evals/*.json')):
    d=json.load(open(f))
    if isinstance(d,dict) and ('passed' in d or 'pass' in d):
        pr=d.get('probes') or []
        print(os.path.basename(f),{k:d[k] for k in d if k in ('label','passed','pass','total','verdict','stale_wins','corrections','holds','heldout_verdict','musts_ok','expected_version','render_mode','harness_version','direct','indirect_heldout')},
              'probes',len(pr),'probe_pass_sum',sum(bool(p.get('pass')) for p in pr) if pr else '-',
              'has_prompt_text', any(('probe' in p and len(str(p['probe']))>30) or 'prompt' in p or 'question' in p for p in pr) if pr else '-')
print()
print('arithmetic')
print('v19 SFT 12000+4800+1600=',12000+4800+1600,' 2400x2=',2400*2,'800x2=',800*2,'200x4=',200*4)
print('v17 13000+10000*? card: 13000 spine 1ep +10000 targeted(2ep)+1500 dialogues(2ep): as rows',13000+10000+1500,'as row-epochs',13000+20000+3000,'card says 36000')
print('v13.2 25999+1028=',25999+1028,'614+414=',614+414)
print('v12.2 15831+6459=',15831+6459); print('v11 11099+4866=',11099+4866,'card 15831 diff',11099+4866-15831)
print('v9 8177+1650=',8177+1650); print('v8 6500+1265+400+12=',6500+1265+400+12)
print('35.5/40=',35.5/40*100,'34.5/40=',34.5/40*100,'33.5/40=',33.5/40*100,'32.5/40=',32.5/40*100,'32/40=',80,'35/40=',87.5)
print('GGUF 80341504 bytes =',80341504/1024**2,'MiB =',80341504/1e6,'MB; bits/param vs 100111872:',80341504*8/100111872,'vs gguf total 124687872:',80341504*8/124687872)
print('gguf total-claimed=',124687872-100111872,'= lm_head untying? 32000*768=',32000*768,'diff from that',124687872-100111872-24576000)
print('PPL gaps 55.19/54.60-1=',55.19/54.60-1,'55.88/54.60-1=',55.88/54.60-1)
print('bf16 file 200240448 =',200240448/1024**2,'MiB')
print('emb share',24576000/100111872)
print('regression bar >=2/24 vs 7; compare 6/6 of 7 passes')
print('golden base 3.0/40 0 calls -> grounded implied',3.0/0.5)
# smoke files
for f in sorted(glob.glob('evals_all/evals/*smoke*')): print(os.path.basename(f),open(f).read()[:700].replace('\n',' '))
