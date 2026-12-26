from pathlib import Path
import json,re,hashlib,shutil,zipfile
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
OLD=ROOT/'解谱作业_正推稿'/'CIF显示优化_v005';OUT=OLD.parent/'CIF视角保存_v006'
assert not OUT.exists()
before={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
html=(OLD/'本题分子_可调球棒预览_v005.html').read_text(encoding='utf-8')
payload=json.loads(re.search(r'const data=(\{.*?\});\nconst \$=',html,re.S).group(1))
fingerprint=hashlib.sha256(json.dumps({'atoms':payload['atoms'],'bonds':payload['bonds']},sort_keys=True,separators=(',',':')).encode()).hexdigest()
template=(DATA/'molecular_display_v005_template.html').read_text(encoding='utf-8')
css='''
input[type=text]{font:inherit;color:inherit;border:1px solid #c7d2dc;border-radius:5px;padding:7px 10px;min-width:0;background:white}button:disabled{opacity:.5;cursor:default}.save-panel{background:white;padding:17px 20px;border:1px solid #dce4e9;border-radius:8px;margin-top:12px}.save-panel h2{font-size:17px;font-weight:600;margin:0 0 4px}.save-tip{color:#6c7d88;font-size:13px;margin:0 0 12px}.save-row{display:flex;flex-wrap:wrap;align-items:center;gap:9px;margin-top:10px}.save-row label{flex:1 1 280px;min-width:0}.save-row input[type=text],.save-row select{flex:1;min-width:0;width:100%}.save-status{min-height:22px;color:#42637a;font-size:13px;margin:11px 0 0}.save-status[data-error=true]{color:#a3443d}@media(max-width:650px){.save-panel{padding:15px}.save-row label{flex-basis:100%}}
'''
template=template.replace('</style>',css+'</style>',1)
panel='''<section class="save-panel" aria-labelledby="saved-views-heading">
<h2 id="saved-views-heading">保存视角</h2>
<p class="save-tip">当前显示会自动记住；给喜欢的视角命名后，可随时恢复。</p>
<div class="save-row"><label for="view-name">名称 <input id="view-name" type="text" maxlength="100" placeholder="例如：骨架总览、含氧环侧面"></label><button id="save-view" type="button">保存当前视角</button></div>
<div class="save-row"><label for="saved-views">已保存 <select id="saved-views"><option value="">还没有保存的视角</option></select></label><button id="restore-view" type="button" disabled>恢复视角</button><button id="export-views" type="button" disabled>导出视角设置</button><button id="import-views" type="button">导入视角设置</button><input id="view-file" type="file" accept=".json,application/json" hidden></div>
<p id="save-status" class="save-status" role="status" aria-live="polite"></p>
</section>
'''
template=template.replace('<p class="note">',panel+'<p class="note">',1)
presets=(DATA/'view_presets_v006.js').read_text(encoding='utf-8').replace('__MODEL_FINGERPRINT__',fingerprint)
needle='new ResizeObserver(draw).observe(canvas);draw();'
assert template.count(needle)==1
template=template.replace(needle,presets+'\n'+needle,1)
template=template.replace("atomCount:data.atoms.length,bondCount:data.bonds.length};", "atomCount:data.atoms.length,bondCount:data.bonds.length,savedViews:()=>structuredClone(savedViews),orientation:()=>orientation(),modelFingerprint};")
template=template.replace('__MOLECULE_DATA__',json.dumps(payload,ensure_ascii=False,separators=(',',':')))
OUT.mkdir()
with (OUT/'本题分子_可保存视角预览_v006.html').open('x',encoding='utf-8') as f:f.write(template)
for p in OLD.iterdir():
    if p.suffix in ('.cif','.png','.svg'):shutil.copy2(p,OUT/p.name)
manifest={'fingerprint':fingerprint,'formula':'C24H35NO5','baseViews':payload['views'],'coordinateFrame':'CIF_acceptance_v002_cartesian_minus_cell_center'}
with (OUT/'视角模型标识.json').open('x',encoding='utf-8') as f:json.dump(manifest,f,ensure_ascii=False,indent=2)
(OUT/'用户保存的视角').mkdir()
note='''视角保存版 v006

在“名称”中输入简短名称，点击“保存当前视角”。保存内容包括旋转角度、两组基础视角、缩放、原子球大小、键杆粗细、碳编号及氢的显示方式。

从“已保存”列表中选择一项，点击“恢复视角”，即可恢复全部显示参数。同名视角每次保存都会生成新记录，原有记录保留。

当前调整过程会自动保存在本机浏览器，刷新后继续使用。命名视角也保存在浏览器；通过本机预览服务打开时，同时生成独立JSON文件，放在“用户保存的视角”文件夹。

点击“导出视角设置”可下载全部命名视角；“导入视角设置”可恢复这些记录。导出文件保留与分子坐标对应的旋转矩阵，可用于后续静态立体分图。

直接在浏览器打开本包HTML文件时，可以本机保存与导出。新版保留v005的分子几何和配图，旧版本未覆盖。
'''
with (OUT/'视角保存使用说明_v006.txt').open('x',encoding='utf-8') as f:f.write(note)
archive=OUT/'本题分子_可保存视角预览包_v006.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix in ('.html','.cif','.png','.svg','.txt'):z.write(p,p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
assert before=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
private=DATA/'内部复核记录'/'CIF视角保存_v006';private.mkdir()
with (private/'改动记录_v006.json').open('x',encoding='utf-8') as f:json.dump({'previous_version_preserved':True,'model_fingerprint':fingerprint,'changes':['Named view save and exact restoration','Browser working-state persistence','Immutable server-side view files','Import/export with coordinate-frame rotation matrix'],'molecular_data_unchanged':True,'previous_sha256':before},f,ensure_ascii=False,indent=2)
print(json.dumps({'model_fingerprint':fingerprint,'previous_version_preserved':True,'named_view_save_added':True},ensure_ascii=True))
