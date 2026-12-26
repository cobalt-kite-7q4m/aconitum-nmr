from pathlib import Path
import json,shutil,re
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
OLD=ROOT/'解谱作业_正推稿'/'CIF原子微调_v009';OUT=OLD.parent/'NOE立体配图_v011'
payload=json.loads((OUT/'NOE视角与配图设置_v011.json').read_text(encoding='utf-8'))
html=(OLD/'本题分子_原子微调与视角保存_v009.html').read_text(encoding='utf-8')
def change(old,new):
    global html
    assert old in html,old[:100]
    html=html.replace(old,new,1)
change('<title>本题分子的球棒显示</title>','<title>骨架三视角与 NOE 分组观察</title>')
change('<h1>本题分子的球棒显示</h1>','<h1>骨架三视角与 NOE 分组观察</h1>')
change('调整显示比例，观察六环骨架与取代基。','在原有二维图旁观察三维关系，旋转后可命名保存。')
change('<button id="view-a"', '<button id="view-front" type="button" aria-pressed="true">骨架正面</button>\n<button id="view-a"')
change('id="view-a" type="button" aria-pressed="true"','id="view-a" type="button" aria-pressed="false"')
change('<option value="key">关键碳</option>','<option value="focus">本组编号</option><option value="key">关键碳</option>')
change('<option value="none">隐藏</option><option value="oh">羟基氢</option>','<option value="focus">本组氢</option><option value="none">隐藏</option><option value="oh">羟基氢</option>')
selector='<div class="scene-selector"><label for="scene-view">观察内容 <select id="scene-view">'
for n,name in [(2,'骨架正面'),(0,'视角 A'),(1,'视角 B')]+[(c['viewIndex'],c['name']) for c in payload['cases']]:selector+=f'<option value="{n}">{name}</option>'
selector+='</select></label><button id="download-current-png" type="button">导出当前三维图</button></div><h2 id="scene-heading">骨架正面</h2><p id="case-caption" class="case-caption"></p><p id="scene-key" class="scene-key" hidden></p><p class="preset-tip">切换预设会恢复该组模型与视角；微调结果可先命名保存。</p>'
change('<div class="stage">',selector+'\n<div id="pair-layout" class="pair-layout"><section id="two-d-panel" class="two-d-panel" hidden><h3>原有二维结构图</h3><img id="noe-two-d" alt="原有二维结构图"></section><div class="stage">')
change('</div>\n<section id="atom-editor"','</div></div>\n<section id="atom-editor"')
change('<p class="note">C₂₄H₃₅NO₅','<details class="overview" open><summary>正面、A、B 并列总览</summary><img src="三维配图/骨架三视角总览_v011.png" alt="骨架正面与视角 A、B 的并列总览"></details><p class="note">C₂₄H₃₅NO₅')
css='''.scene-selector{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:16px 0 8px}.scene-selector label{min-width:0}.scene-selector select{max-width:100%;min-width:230px}#scene-heading{font-size:18px;font-weight:600;margin:12px 0 5px}.case-caption{color:#526a7a;font-size:14px;margin:0 0 5px;max-width:900px}.scene-key{color:#6e7d87;font-size:12px;margin:6px 0}.preset-tip{font-size:12px;color:#80919c;margin:4px 0 10px}.pair-layout{display:grid;grid-template-columns:1fr;gap:12px}.pair-layout.has-case{grid-template-columns:1fr 1fr}.two-d-panel{background:white;border:1px solid #dce4e9;border-radius:8px;display:flex;align-items:center;justify-content:center;flex-direction:column;min-width:0}.two-d-panel h3{align-self:flex-start;font-size:13px;color:#6c7d88;font-weight:400;margin:12px 18px 0}.two-d-panel img{display:block;width:100%;height:485px;object-fit:contain;padding:12px}.pair-layout.has-case .legend{top:38px;left:18px;right:auto}.overview{margin:18px 0;background:white;border:1px solid #dce4e9;border-radius:8px;padding:12px}.overview summary{cursor:pointer;color:#557083}.overview img{display:block;width:100%;margin-top:12px}@media(max-width:760px){.pair-layout.has-case{grid-template-columns:1fr}.two-d-panel img{height:330px}.scene-selector{display:block}.scene-selector label{flex-wrap:wrap;display:flex}.scene-selector select{width:100%;min-width:0}.scene-selector button{margin-top:10px}.two-d-panel{order:2}.pair-layout.has-case .stage{order:1}}
'''
change('</style>',css+'</style>')
change("const state={view:0,rx:0,ry:0,atom:1,bond:1,zoom:1,labels:'key',hydrogens:'none'};", "const state={view:2,rx:0,ry:0,atom:1.4,bond:1.4,zoom:1,labels:'none',hydrogens:'none'};")
pos=html.index('\nconst $=id=>')
inject='\ndata.views='+json.dumps(payload['views'],separators=(',',':'))+';\ndata.noeCases='+json.dumps(payload['cases'],ensure_ascii=False,separators=(',',':'))+';\ndata.frontUserView='+json.dumps(payload['frontUserView'],ensure_ascii=False,separators=(',',':'))+';'
html=html[:pos]+inject+html[pos:]
change("function allowed(a,i){return a.element!=='H'||", "function allowed(a,i){return a.element!=='H'||state.hydrogens==='focus'&&isFocusHydrogen(i)||")
change("scene.push({z,type:'bond',u,v,element});","scene.push({z,type:'bond',u,v,element,strong:isRouteBond(b)});")
change('color=mix(palette[obj.element],','color=mix(sceneColor(obj),')
change('O:.115,H:.055','O:.115,H:.075')
change("ctx.strokeStyle=obj.element==='H'?'#9aaaba':'#ffffff';","ctx.strokeStyle=isFocusHydrogen(obj.i)?'#926b1d':obj.element==='H'?'#9aaaba':'#ffffff';")
change("  ctx.font='13px Arial, Microsoft YaHei, sans-serif';", "  drawNoeArc(projected,keep,scale);\n  ctx.font='13px Arial, Microsoft YaHei, sans-serif';")
change("const labels=state.labels==='all'?", "const labels=state.labels==='focus'&&currentCase()?[...currentCase().ends,...currentCase().route]:state.labels==='all'?")
change('const w=ctx.measureText(label).width;ctx.fillStyle=',"const displayLabel=currentCase()?.hydrogenLabels[label]||label;ctx.font=isFocusHydrogen(i)?'bold 14px Arial':'12px Arial';const w=ctx.measureText(displayLabel).width;ctx.fillStyle=")
change("ctx.fillStyle='#2b3b49';ctx.fillText(label,...target);","ctx.fillStyle=isFocusHydrogen(i)?'#906b13':'#557381';ctx.fillText(displayLabel,...target);")
change("function selectView(n){state.view=n;state.rx=0;state.ry=0;$('view-a').setAttribute('aria-pressed',String(n===0));$('view-b').setAttribute('aria-pressed',String(n===1));draw();}", "function selectView(n){restoreScene(n);}")
change("$('view-a').addEventListener('click',()=>selectView(0));", "$('view-front').addEventListener('click',()=>selectView(2));$('scene-view').addEventListener('change',()=>selectView(Number($('scene-view').value)));$('download-current-png').addEventListener('click',()=>{const anchor=document.createElement('a');anchor.download=(currentCase()?.id||'skeleton')+'_'+Date.now()+'.png';anchor.href=canvas.toDataURL('image/png');anchor.click();});\n$('view-a').addEventListener('click',()=>selectView(0));")
change("const storagePrefix='task-molecule-view:'+modelFingerprint;","const storagePrefix='task-molecule-view:'+modelFingerprint+':noe-v011';")
change("[['view',0,1],['rx'", "[['view',0,data.views.length-1],['rx'")
change("['key','none','all'].includes(value.labels)||!['none','oh','all'].includes(value.hydrogens)","['focus','key','none','all'].includes(value.labels)||!['focus','none','oh','all'].includes(value.hydrogens)")
change("$('view-b').setAttribute('aria-pressed',String(state.view===1));draw();rememberWorkingView();", "$('view-b').setAttribute('aria-pressed',String(state.view===1));updateScenePanel();draw();rememberWorkingView();")
change("version:2,modelFingerprint,formula:","version:3,modelFingerprint,baseViews:data.views,formula:")
change("![1,2].includes(parsed.version)","![1,2,3].includes(parsed.version)")
change("new ResizeObserver(draw).observe(canvas);draw();",(DATA/'noe_scene_extension_v011.js').read_text(encoding='utf-8')+"\nif(!storageRead(':working'))applySettings(presetSettings(2),data.frontUserView.atomPositions);\nupdateScenePanel();new ResizeObserver(draw).observe(canvas);draw();")
change("atomLabels:data.atoms.map(a=>a.label)","atomLabels:data.atoms.map(a=>a.label),caseInfo:()=>structuredClone(currentCase()),presetCount:data.views.length")
with (OUT/'骨架三视角与NOE分组预览_v011.html').open('x',encoding='utf-8') as f:f.write(html)
shutil.copy2(OLD/'模型基准.json',OUT/'模型基准.json')
shutil.copy2(OLD/'原始模型_完整坐标_v009.cif',OUT/'原始模型_完整坐标_v009.cif')
manifest=json.loads((OLD/'视角模型标识.json').read_text(encoding='utf-8'));manifest['baseViews']=payload['views'];manifest['legacyViewDirectories'].append(str(OLD/'用户保存的视角'))
with (OUT/'视角模型标识.json').open('x',encoding='utf-8') as f:json.dump(manifest,f,ensure_ascii=False,indent=2)
server=(DATA/'serve_molecular_editor_v009.py').read_text(encoding='utf-8')
server=server.replace("'CIF原子微调_v009'","'NOE立体配图_v011'")
server=server.replace("('view',0,1)","('view',0,len(manifest['baseViews'])-1)")
server=server.replace("clean['view'] not in (0,1)","clean['view'] not in range(len(manifest['baseViews']))")
server=server.replace("('key','none','all')","('focus','key','none','all')").replace("('none','oh','all')","('focus','none','oh','all')")
server=server.replace('本题分子_原子微调与视角保存_v009.html','骨架三视角与NOE分组预览_v011.html')
with (DATA/'serve_noe_viewer_v011.py').open('x',encoding='utf-8') as f:f.write(server)
print('Created new NOE preview; old 2D images and all saved user coordinates are retained.')
