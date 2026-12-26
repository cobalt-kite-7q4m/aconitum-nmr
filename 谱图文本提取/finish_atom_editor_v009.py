from pathlib import Path
import json,shutil,zipfile,hashlib
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
OLD=ROOT/'解谱作业_正推稿'/'CIF原子微调_v008';OUT=OLD.parent/'CIF原子微调_v009'
assert not OUT.exists();OUT.mkdir()
before={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
html=(OLD/'本题分子_原子微调与视角保存_v008.html').read_text(encoding='utf-8')
old="$('view-name').value=view.name;setStatus('已恢复“'+view.name+'”。');"
new="$('view-name').value=view.name;setStatus('已恢复“'+view.name+'”。');$('edit-status').textContent='已恢复“'+view.name+'”的模型与视角。';$('edit-status').dataset.error='false';"
assert old in html;html=html.replace(old,new,1)
with (OUT/'本题分子_原子微调与视角保存_v009.html').open('x',encoding='utf-8') as f:f.write(html)
shutil.copy2(OLD/'模型基准.json',OUT/'模型基准.json')
manifest=json.loads((OLD/'视角模型标识.json').read_text(encoding='utf-8'));manifest['legacyViewDirectories'].append(str(OLD/'用户保存的视角'))
with (OUT/'视角模型标识.json').open('x',encoding='utf-8') as f:json.dump(manifest,f,ensure_ascii=False,indent=2)
shutil.copy2(OLD/'原始模型_完整坐标_v008.cif',OUT/'原始模型_完整坐标_v009.cif')
note=(OLD/'原子微调使用说明_v008.txt').read_text(encoding='utf-8').replace('v008','v009')
with (OUT/'原子微调使用说明_v009.txt').open('x',encoding='utf-8') as f:f.write(note)
(OUT/'用户保存的视角').mkdir()
for source,target in [('serve_molecular_editor_v008.py','serve_molecular_editor_v009.py'),('verify_atom_editor_v008.cjs','verify_atom_editor_v009.cjs')]:
    text=(DATA/source).read_text(encoding='utf-8').replace('v008','v009')
    with (DATA/target).open('x',encoding='utf-8') as f:f.write(text)
with zipfile.ZipFile(OUT/'本题分子_原子微调预览包_v009.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
    for p in OUT.iterdir():
        if p.is_file() and p.suffix in ('.html','.cif','.txt'):z.write(p,p.name)
assert before=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
print('Saved the final editor revision separately; model restoration clears obsolete status messages.')
