import os, re, json, glob
ROOT=os.path.expanduser('~/workspace/goals/goal/hidden_files')
out={}
email_re=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
for n in range(1,26):
    p3=f'{n:03d}'
    d={}
    # audit folder
    af=os.path.join(ROOT,f'audit-{p3}')
    d['audit_folder']=os.path.isdir(af)
    d['audit_files']=sum(len(fs) for _,_,fs in os.walk(af)) if d['audit_folder'] else 0
    d['audit_results_json']=bool(glob.glob(os.path.join(af,'*results*.json'))) if d['audit_folder'] else False
    d['audit_script']=bool(glob.glob(os.path.join(af,'*.py'))) if d['audit_folder'] else False
    # draft markdown in root: paper-NNN-*.md excluding note-body/with-figures
    drafts=[f for f in glob.glob(os.path.join(ROOT,f'paper-{p3}-*.md'))]
    d['draft_md']=len(drafts)>0; d['draft_files']=[os.path.basename(x) for x in drafts]
    # note body txt
    nb=glob.glob(os.path.join(ROOT,f'paper-{p3}-note-body*.txt'))
    d['note_body']=len(nb)>0; d['note_body_files']=[os.path.basename(x) for x in nb]
    d['final_txt']=any('final' in os.path.basename(x) for x in nb)
    # figures
    fg=os.path.join(ROOT,f'figures-{p3}')
    d['figures_folder']=os.path.isdir(fg)
    d['figure_files']=sum(len(fs) for _,_,fs in os.walk(fg)) if d['figures_folder'] else 0
    # archive staging
    ast=os.path.join(ROOT,f'archive-{p3}-staging')
    d['archive_staging']=os.path.isdir(ast)
    d['archive_staging_files']=sum(len(fs) for _,_,fs in os.walk(ast)) if d['archive_staging'] else 0
    # gpt review record anywhere relevant
    gr=[]
    if d['audit_folder']: gr+=glob.glob(os.path.join(af,'*gpt*'))+glob.glob(os.path.join(af,'*review*'))
    gr+=glob.glob(os.path.join(ROOT,f'*gpt*{p3}*'))+glob.glob(os.path.join(ROOT,f'*review*{p3}*'))
    d['gpt_review_files']=sorted(set(os.path.basename(x) for x in gr))
    d['gpt_review']=len(gr)>0
    # email pattern hits in draft+note body (count only)
    hits=0
    for f in drafts+nb:
        try: hits+=len(email_re.findall(open(f,encoding='utf-8',errors='ignore').read()))
        except: pass
    d['email_hits']=hits
    out[p3]=d
tot_files=sum(len(fs) for _,_,fs in os.walk(ROOT))
root_files=len([f for f in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT,f))])
summary={
 'papers':25,
 'audit_folder':sum(1 for v in out.values() if v['audit_folder']),
 'audit_results_json':sum(1 for v in out.values() if v['audit_results_json']),
 'audit_script':sum(1 for v in out.values() if v['audit_script']),
 'draft_md':sum(1 for v in out.values() if v['draft_md']),
 'note_body':sum(1 for v in out.values() if v['note_body']),
 'final_txt':sum(1 for v in out.values() if v['final_txt']),
 'figures_folder':sum(1 for v in out.values() if v['figures_folder']),
 'archive_staging':sum(1 for v in out.values() if v['archive_staging']),
 'gpt_review':sum(1 for v in out.values() if v['gpt_review']),
 'email_hits_total':sum(v['email_hits'] for v in out.values()),
 'hidden_root_files_total':root_files,
}
res={'summary':summary,'per_paper':out}
json.dump(res,open(os.path.join(ROOT,'audit-026/audit-026-results.json'),'w'),ensure_ascii=False,indent=1)
print(json.dumps(summary,ensure_ascii=False,indent=1))
for k,v in out.items():
    print(k, 'audit' if v['audit_folder'] else '-', 'res' if v['audit_results_json'] else '-', 'py' if v['audit_script'] else '-', 'draft' if v['draft_md'] else '-', 'body' if v['note_body'] else '-', 'final' if v['final_txt'] else '-', f"fig{v['figure_files']}", 'arch' if v['archive_staging'] else '-', 'gpt' if v['gpt_review'] else '-', 'mail',v['email_hits'])
