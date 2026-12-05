import base64, json, os, sys
OUT="~/workspace/goals/goal/hidden_files/audit-042"
def b64(p):
    return base64.b64encode(open(p,'rb').read()).decode()
pairs=[
 ("A seed42", "A1.png","A2.png","正プロンプト: a woman wearing glasses in a professional office, photograph / 左=負なし、右=負'glasses'"),
 ("B seed42", "B1.png","B2.png","正プロンプト: a rusty old coin on a wooden table, photograph / 左=負なし、右=負'rusty'"),
]
content=[{"type":"text","text":"あなたは画像生成実験の独立評価者です。以下に2組の画像ペア（各組とも左がネガティブプロンプトなし、右がネガティブプロンプトあり、シードと生成条件は組内で同一）を示します。主観的な画質の良し悪しではなく、次の観点だけを組ごとに判定してください: (1)左画像に対象（A・C組は眼鏡、B組は錆びた質感）が見えるか (2)右画像で対象が見えるか／弱まったか／変わらないか (3)対象以外（人物・構図・背景）はどの程度変わったか。判定は「見える／見えない／判別困難」の3択を基本とし、根拠を1文で添えてください。分からない場合は判別困難としてください。最後に2組を通じた総括を2文以内で述べてください。"}]
for name,l,r,desc in pairs:
    content.append({"type":"text","text":f"組 {name}: {desc}  左画像:"})
    content.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b64(os.path.join(OUT,l))}"}})
    content.append({"type":"text","text":f"組 {name} 右画像:"})
    content.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b64(os.path.join(OUT,r))}"}})
body={"model":"gpt-5","messages":[{"role":"user","content":content}]}
json.dump(body,open(os.path.join(OUT,"gpt-eval-request.json"),"w"))
print("written", os.path.getsize(os.path.join(OUT,"gpt-eval-request.json")))
