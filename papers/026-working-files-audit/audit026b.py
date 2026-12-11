import os, json, glob
ROOT=os.path.expanduser('~/workspace/goals/goal/hidden_files')
res={}
for n in range(1,26):
    p3=f'{n:03d}'
    figs=glob.glob(os.path.join(ROOT,f'**/*{p3}*'),recursive=True)
    figfiles=[f for f in figs if os.path.isfile(f) and ('fig' in os.path.basename(f).lower() or 'figure' in f.lower()) and 'audit-026' not in f]
    # drafts anywhere: files named paper-NNN or audit-NNN containing .md draft (not results)
    drafts=[f for f in glob.glob(os.path.join(ROOT,f'**/*{p3}*.md'),recursive=True) if 'audit-026' not in f]
    res[p3]={'figure_like_files':len(figfiles),'figure_examples':[os.path.relpath(x,ROOT) for x in figfiles[:4]],'md_files':[os.path.relpath(x,ROOT) for x in drafts]}
    print(p3,'figfiles',len(figfiles),'md',len(drafts))
json.dump(res,open(os.path.join(ROOT,'audit-026/audit-026-figures-drafts.json'),'w'),ensure_ascii=False,indent=1)
