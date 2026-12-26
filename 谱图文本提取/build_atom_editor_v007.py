from pathlib import Path
import json,re,hashlib,shutil,zipfile,sys
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
sys.path.insert(0,str(DATA/'后续正推核验'/'分子绘图工具'))
from rdkit import Chem
OLD=ROOT/'解谱作业_正推稿'/'CIF视角保存_v006';OUT=OLD.parent/'CIF原子微调_v007'
assert not OUT.exists()
files=[p for p in OLD.rglob('*') if p.is_file()]
before={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
html=(OLD/'本题分子_可保存视角预览_v006.html').read_text(encoding='utf-8')
payload=json.loads(re.search(r'const data=(\{.*?\});\nconst \$=',html,re.S).group(1))
manifest=json.loads((OLD/'视角模型标识.json').read_text(encoding='utf-8'))
rw=Chem.RWMol()
for atom in payload['atoms']:
    a=Chem.Atom(atom['element'])
    if atom['element']=='C':a.SetAtomMapNum(int(atom['label'][1:]))
    rw.AddAtom(a)
for b in payload['bonds']:rw.AddBond(b['a'],b['b'],Chem.BondType.DOUBLE if b['order']==2 else Chem.BondType.SINGLE)
mol=rw.GetMol();Chem.SanitizeMol(mol);conf=Chem.Conformer(mol.GetNumAtoms());conf.Set3D(True)
for i,atom in enumerate(payload['atoms']):conf.SetAtomPosition(i,atom['xyz'])
mol.AddConformer(conf);Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
def determinant(a,b,c):return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
checks=[]
for atom in mol.GetAtoms():
    if atom.GetSymbol()!='C' or atom.GetChiralTag()==Chem.ChiralType.CHI_UNSPECIFIED:continue
    neighbors=[a.GetIdx() for a in atom.GetNeighbors()]
    if len(neighbors)!=4:continue
    p=[payload['atoms'][i]['xyz'] for i in neighbors]
    volume=determinant(*[[p[k][j]-p[3][j] for j in range(3)] for k in range(3)])
    checks.append({'center':atom.GetIdx(),'neighbors':neighbors,'sign':1 if volume>0 else -1})
payload['chiralityChecks']=checks
html=re.sub(r'const data=(\{.*?\});\nconst \$=',lambda m:'const data='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\nconst $=',html,count=1,flags=re.S)
css='''
[hidden]{display:none!important}canvas.editing{cursor:crosshair}.editor-options{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin:10px 0}.editor-options input[type=checkbox]{accent-color:#2b5f80}.axis-controls{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}.axis-pair{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.axis-pair>span{color:#6c7d88;font-size:13px}.atom-detail{font-size:13px;color:#456171;overflow-wrap:anywhere;margin:10px 0}.editor-actions{display:flex;gap:9px;flex-wrap:wrap}#update-model{background:#20394d;color:white;border-color:#20394d}.download-link{font-size:13px;margin-left:10px}@media(max-width:650px){.axis-controls{grid-template-columns:1fr}.editor-options{gap:10px}.axis-pair{gap:10px}}
'''
html=html.replace('</style>',css+'</style>',1)
html=html.replace('<button id="view-a"','<button id="mode-browse" type="button" aria-pressed="true">浏览模式</button>\n<button id="mode-edit" type="button" aria-pressed="false">编辑原子</button>\n<button id="view-a"',1)
html=html.replace('<div class="hint">','<div class="hint" id="canvas-hint">',1)
panel='''<section id="atom-editor" class="save-panel" aria-labelledby="atom-editor-heading" hidden>
<h2 id="atom-editor-heading">原子微调</h2>
<p class="save-tip">点选原子后，沿当前画面的方向微调。局部键长会随位置改变，可随时还原。</p>
<div class="editor-options"><label for="edit-atom">原子 <select id="edit-atom"><option value="">请选择原子</option></select></label><label for="edit-step">步长 <select id="edit-step"><option value="0.01">0.01 Å</option><option value="0.02" selected>0.02 Å</option><option value="0.05">0.05 Å</option><option value="0.1">0.10 Å</option></select></label><label for="follow-hydrogens"><input id="follow-hydrogens" type="checkbox" checked>相连的氢一起移动</label></div>
<div class="axis-controls"><div class="axis-pair"><span>左右</span><button id="move-left" type="button" data-atom-nudge="0,-1" disabled>← 左</button><button id="move-right" type="button" data-atom-nudge="0,1" disabled>右 →</button></div><div class="axis-pair"><span>上下</span><button id="move-down" type="button" data-atom-nudge="1,-1" disabled>↓ 下</button><button id="move-up" type="button" data-atom-nudge="1,1" disabled>上 ↑</button></div><div class="axis-pair"><span>前后</span><button id="move-far" type="button" data-atom-nudge="2,-1" disabled>远一点</button><button id="move-near" type="button" data-atom-nudge="2,1" disabled>近一点</button></div></div>
<p id="atom-detail" class="atom-detail">点击图中的原子，或从列表选择。</p><p id="edit-count" class="save-tip">坐标与原始模型一致。</p>
<div class="editor-actions"><button id="reset-atom" type="button" disabled>还原选中原子</button><button id="reset-model" type="button" disabled>全部还原</button><button id="update-model" type="button" disabled>更新并保存</button><a id="download-updated-cif" class="download-link" hidden download>下载微调后的 CIF</a></div>
<p id="edit-status" class="save-status" role="status" aria-live="polite"></p>
</section>
'''
html=html.replace('<div class="controls">',panel+'<div class="controls">',1)
html=html.replace('当前显示会自动记住；给喜欢的视角命名后，可随时恢复。','当前显示与微调草稿会自动记住；命名保存后，可一起恢复视角和坐标。',1)
html=html.replace('显示调节保持原子坐标与键长比例。','视角与球棒大小属于显示设置，原子微调另存为展示模型。',1)
needle="const state={view:0,rx:0,ry:0,atom:1,bond:1,zoom:1,labels:'key',hydrogens:'none'};"
html=html.replace(needle,needle+"\nconst originalAtomPositions=data.atoms.map(a=>a.xyz.slice());\nconst editState={mode:'view',selected:null,step:.02,followHydrogens:true};",1)
old="function allowed(a){return a.element!=='H'||state.hydrogens==='all'||state.hydrogens==='oh'&&a.label.startsWith('H_O');}"
new="function allowed(a,i){return a.element!=='H'||state.hydrogens==='all'||state.hydrogens==='oh'&&a.label.startsWith('H_O')||editState.mode==='edit'&&editState.selected===i;}"
assert old in html;html=html.replace(old,new,1)
old="const min=[0,1].map(j=>Math.min(...heavy.map(q=>q[j]))),max=[0,1].map(j=>Math.max(...heavy.map(q=>q[j])));"
new="const fitting=originalAtomPositions.filter((p,i)=>data.atoms[i].element!=='H').map(p=>rotate(multiply(p,data.views[state.view])));\n  const min=[0,1].map(j=>Math.min(...fitting.map(q=>q[j]))),max=[0,1].map(j=>Math.max(...fitting.map(q=>q[j])));"
assert old in html;html=html.replace(old,new,1)
html=html.replace("visibleBonds.forEach((other,j)=>{","if(length<.0001)return [];\n    visibleBonds.forEach((other,j)=>{",1)
html=html.replace("const offsets=b.order===2?[-spacing,spacing]:[0];","if(length<.0001)return;\n    const offsets=b.order===2?[-spacing,spacing]:[0];",1)
old="const labels=state.labels==='all'?data.atoms.filter(a=>a.element==='C').map(a=>a.label):state.labels==='key'?data.keyLabels:[];"
new="const labels=state.labels==='all'?data.atoms.filter(a=>a.element==='C').map(a=>a.label):state.labels==='key'?data.keyLabels.slice():[];\n  if(editState.mode==='edit'&&editState.selected!==null&&!labels.includes(data.atoms[editState.selected].label))labels.push(data.atoms[editState.selected].label);\n  if(editState.mode==='edit'&&editState.selected!==null){const q=projected[editState.selected],r=radii[data.atoms[editState.selected].element]*scale*state.atom;ctx.beginPath();ctx.arc(q[0],q[1],r+4,0,Math.PI*2);ctx.strokeStyle='#2478b2';ctx.lineWidth=1.4;ctx.stroke();}"
assert old in html;html=html.replace(old,new,1)
old="lastGeometry={visibleAtoms:keep.filter(Boolean).length,scale,positions:projected.map(p=>p.slice()),atomScale:state.atom,bondScale:state.bond};"
new="lastGeometry={visibleAtoms:keep.filter(Boolean).length,visibleIndices:keep.map((v,i)=>v?i:-1).filter(i=>i>=0),scale,positions:projected.map(p=>p.slice()),worldPositions:coordinatesSnapshot(),atomScale:state.atom,bondScale:state.bond};\n  refreshEditor();"
assert old in html;html=html.replace(old,new,1)
html=html.replace("canvas.addEventListener('pointerdown',e=>{drag=", "canvas.addEventListener('pointerdown',e=>{if(editState.mode==='edit'&&!e.shiftKey){const picked=pickAtom(e);if(picked!==null){selectAtom(picked);canvas.focus();return;}}drag=",1)
html=html.replace("canvas.addEventListener('keydown',e=>{const turns=", "canvas.addEventListener('keydown',e=>{if(editState.mode==='edit'&&editState.selected!==null&&!e.shiftKey){const steps={ArrowLeft:[0,-1],ArrowRight:[0,1],ArrowUp:[1,1],ArrowDown:[1,-1]};if(steps[e.key]){e.preventDefault();nudgeAtom(...steps[e.key]);return;}}const turns=",1)

presets=(DATA/'view_presets_v006.js').read_text(encoding='utf-8')
presets=presets.replace("  return {id:value.id,name:value.name.trim()", "  const cleaned={id:value.id,name:value.name.trim()",1)
presets=presets.replace("coordinateFrame:'CIF_acceptance_v002_cartesian_minus_cell_center'};", "coordinateFrame:'CIF_acceptance_v002_cartesian_minus_cell_center'};\n  if(value.atomPositions!==undefined)cleaned.atomPositions=validatePositions(value.atomPositions);\n  return cleaned;",1)
presets=presets.replace("function rememberWorkingView(){", "function workingDraft(){return {settings:cleanSettings(state),atomPositions:coordinatesSnapshot(),editor:{...editState}};}\nfunction rememberWorkingView(){",1)
presets=presets.replace("storageWrite(':working',cleanSettings(state))", "storageWrite(':working',workingDraft())")
presets=presets.replace("function applySettings(settings){\n  Object.assign", "function applySettings(settings,positions){\n  if(positions)setAtomPositions(positions);\n  Object.assign",1)
start=presets.index("$('save-view').addEventListener('click',async()=>{")
end=presets.index("$('saved-views').addEventListener",start)
section=presets[start:end]
section=section.replace("$('save-view').addEventListener('click',async()=>{\n  const button=$('save-view');button.disabled=true;", "async function saveCurrentSnapshot(button,source='view'){\n  button.disabled=true;",1)
section=section.replace("||'视角 '+(savedViews.length+1)","||(source==='model'?'微调模型 ':'视角 ')+(savedViews.length+1)",1)
section=section.replace("settings:cleanSettings(state),rotationMatrix:orientation(),viewport:", "settings:cleanSettings(state),rotationMatrix:orientation(),atomPositions:coordinatesSnapshot(),viewport:",1)
section=section.replace("try{await persistOnServer(view);setStatus", "try{const reply=await persistOnServer(view);const link=$('download-updated-cif');link.hidden=!reply.cifFile;if(reply.cifFile)link.href=encodeURIComponent(reply.cifFile);setStatus",1)
assert section.endswith('});\n')
section=section[:-4]+"}\n$('save-view').addEventListener('click',()=>saveCurrentSnapshot($('save-view')));\n"
presets=presets[:start]+section+presets[end:]
presets=presets.replace("applySettings(view.settings);", "applySettings(view.settings,view.atomPositions||originalAtomPositions);",1)
presets=presets.replace("version:1,modelFingerprint", "version:2,modelFingerprint",1)
presets=presets.replace("parsed.version!==1", "![1,2].includes(parsed.version)",1)
presets=presets.replace("if(working)applySettings(working);", "if(working){if(working.editor){const e=working.editor;editState.mode=e.mode==='edit'?'edit':'view';editState.selected=Number.isInteger(e.selected)&&e.selected>=0&&e.selected<data.atoms.length?e.selected:null;editState.step=[.01,.02,.05,.1].includes(e.step)?e.step:.02;editState.followHydrogens=e.followHydrogens!==false;}applySettings(working.settings||working,working.atomPositions||originalAtomPositions);}",1)
presets=presets.replace('__MODEL_FINGERPRINT__',manifest['fingerprint'])
editor=(DATA/'atom_editor_v007.js').read_text(encoding='utf-8')
start=html.index("const modelFingerprint='")
end=html.index('new ResizeObserver(draw).observe(canvas);draw();',start)
html=html[:start]+editor+'\n'+presets+'\n'+html[end:]
html=html.replace("savedViews:()=>structuredClone(savedViews),orientation:()=>orientation(),modelFingerprint};", "savedViews:()=>structuredClone(savedViews),orientation:()=>orientation(),modelFingerprint,coordinates:()=>coordinatesSnapshot(),editor:()=>({...editState,editedAtoms:editedAtomIndices().map(i=>data.atoms[i].label)}),atomLabels:data.atoms.map(a=>a.label)};",1)
OUT.mkdir()
with (OUT/'本题分子_原子微调与视角保存_v007.html').open('x',encoding='utf-8') as f:f.write(html)
model={'atoms':payload['atoms'],'bonds':payload['bonds'],'views':payload['views'],'chiralityChecks':checks,'fingerprint':manifest['fingerprint']}
with (OUT/'模型基准.json').open('x',encoding='utf-8') as f:json.dump(model,f,ensure_ascii=False,indent=2)
manifest['legacyViewDirectories']=[str(OLD/'用户保存的视角')]
with (OUT/'视角模型标识.json').open('x',encoding='utf-8') as f:json.dump(manifest,f,ensure_ascii=False,indent=2)
shutil.copy2(OLD/'本题分子_观察方向优化_完整坐标_v005.cif',OUT/'原始模型_完整坐标_v007.cif')
(OUT/'用户保存的视角').mkdir()
note='''原子微调与视角保存 v007

点击“编辑原子”，再点选图中的原子，或从原子列表选择。蓝圈标出当前原子。按左右、上下、远近按钮微调；也可用方向键移动。按住Shift拖动仍可旋转模型。

默认步长0.02埃，可选择0.01、0.05、0.10埃。相连的氢默认跟随选中的碳或氧一起移动。面板显示位移和邻接键长。

“还原选中原子”还原当前原子及跟随的氢；“全部还原”恢复原始坐标。两者保留当前观察角度。

“更新并保存”把当前坐标和视角另存为一条新记录。通过本机预览服务保存时，同时生成新的CIF；文件保留计算与手动微调的模型说明。连接、分子式及采用的构型在保存前核对。原始模型与此前保存的记录保留。

保存当前视角也会保留当前微调坐标；恢复记录时，模型和显示参数一起恢复。工作草稿可刷新继续，导出设置包含模型坐标，导入兼容此前的纯视角设置。
'''
with (OUT/'原子微调使用说明_v007.txt').open('x',encoding='utf-8') as f:f.write(note)
with zipfile.ZipFile(OUT/'本题分子_原子微调预览包_v007.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
    for p in OUT.iterdir():
        if p.is_file() and p.suffix in ('.html','.cif','.txt'):z.write(p,p.name)
assert before=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
private=DATA/'内部复核记录'/'CIF原子微调_v007';private.mkdir()
with (private/'原子微调改动记录_v007.json').open('x',encoding='utf-8') as f:json.dump({'old_version_preserved':True,'base_molecular_data_preserved':True,'chiral_center_checks':len(checks),'saved_coordinates_are_manual_display_models':True,'previous_sha256':before},f,ensure_ascii=False,indent=2)
print(json.dumps({'editor_added':True,'old_version_preserved':True,'chiral_centers_checked':len(checks),'atom_count':len(payload['atoms'])},ensure_ascii=True))
