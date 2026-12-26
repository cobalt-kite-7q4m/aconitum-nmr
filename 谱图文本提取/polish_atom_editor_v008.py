from pathlib import Path
import json,shutil,hashlib,zipfile
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
OLD=ROOT/'解谱作业_正推稿'/'CIF原子微调_v007';OUT=OLD.parent/'CIF原子微调_v008'
assert not OUT.exists();OUT.mkdir()
files=[p for p in OLD.rglob('*') if p.is_file()]
before={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
html=(OLD/'本题分子_原子微调与视角保存_v007.html').read_text(encoding='utf-8')
old="const reply=await response.json();if(!response.ok)throw Error(reply.error||'未能写入视角文件。');return reply;"
new="const reply=await response.json();if(!response.ok){const error=Error(reply.error||'未能写入保存文件。');error.httpStatus=response.status;throw error;}return reply;"
assert old in html;html=html.replace(old,new,1)
html=html.replace("  button.disabled=true;\n  try{", "  button.disabled=true;$('download-updated-cif').hidden=true;\n  try{",1)
html=html.replace("if(reply.cifFile)link.href=encodeURIComponent(reply.cifFile);setStatus('已保存“'+name+'”，刷新后可以恢复。');", "if(reply.cifFile)link.href=encodeURI(reply.cifFile);setStatus('已保存“'+name+'”，刷新后可以恢复。');if(source==='model'){$('edit-status').textContent='已更新并另存“'+name+'”。';$('edit-status').dataset.error='false';}",1)
old="catch{setStatus(browserSaved?'“'+name+'”已保存在本机浏览器；可导出设置留存。':'请点击“导出视角设置”保存刚才的视角。',!browserSaved);}"
new="""catch(error){
        if(error.httpStatus>=400&&error.httpStatus<500){
          savedViews=savedViews.filter(entry=>entry.id!==view.id);selectedViewId='';storageWrite(':saved',savedViews);renderSavedViews();
          setStatus('未保存：'+error.message,true);if(source==='model'){$('edit-status').textContent='未保存：'+error.message;$('edit-status').dataset.error='true';}
        }else{
          const message=browserSaved?'“'+name+'”已保存在本机浏览器；可导出设置留存。':'请点击“导出视角设置”保存刚才的视角。';setStatus(message,!browserSaved);
          if(source==='model'){$('edit-status').textContent=message;$('edit-status').dataset.error=String(!browserSaved);}
        }
      }"""
assert old in html;html=html.replace(old,new,1)
old="}else setStatus(browserSaved?'已保存“'+name+'”，刷新后可以恢复；也可导出设置。':'请点击“导出视角设置”保存刚才的视角。',!browserSaved);"
new="}else{const message=browserSaved?'已保存“'+name+'”，刷新后可以恢复；也可导出设置。':'请点击“导出视角设置”保存刚才的视角。';setStatus(message,!browserSaved);if(source==='model'){$('edit-status').textContent=message;$('edit-status').dataset.error=String(!browserSaved);}}"
assert old in html;html=html.replace(old,new,1)
old="const incoming=parsed.views.map(cleanView);mergeViews(incoming);\n    if(incoming.length){selectedViewId=incoming[0].id;renderSavedViews();}\n    let fileSaved=true;if(hasServer)for(const view of incoming){try{await persistOnServer(view);}catch{fileSaved=false;}}"
new="const incoming=parsed.views.map(cleanView);\n    let fileSaved=true;if(hasServer)for(const view of incoming){try{await persistOnServer(view);}catch(error){if(error.httpStatus>=400&&error.httpStatus<500)throw error;fileSaved=false;}}\n    mergeViews(incoming);if(incoming.length){selectedViewId=incoming[0].id;renderSavedViews();}"
assert old in html;html=html.replace(old,new,1)
html=html.replace("$('edit-status').textContent='已还原 '+data.atoms[editState.selected].label+' 及跟随的氢。';draw();", "$('edit-status').textContent='已还原 '+data.atoms[editState.selected].label+' 及跟随的氢。';$('edit-status').dataset.error='false';draw();",1)
with (OUT/'本题分子_原子微调与视角保存_v008.html').open('x',encoding='utf-8') as f:f.write(html)
for filename in ['模型基准.json','视角模型标识.json']:shutil.copy2(OLD/filename,OUT/filename)
manifest=json.loads((OUT/'视角模型标识.json').read_text(encoding='utf-8'));manifest['legacyViewDirectories'].append(str(OLD/'用户保存的视角'))
# This is a newly created version-local manifest, before any user save is made.
with (OUT/'视角模型标识.json').open('w',encoding='utf-8') as f:json.dump(manifest,f,ensure_ascii=False,indent=2)
shutil.copy2(OLD/'原始模型_完整坐标_v007.cif',OUT/'原始模型_完整坐标_v008.cif')
note=(OLD/'原子微调使用说明_v007.txt').read_text(encoding='utf-8').replace('v007','v008')
with (OUT/'原子微调使用说明_v008.txt').open('x',encoding='utf-8') as f:f.write(note)
(OUT/'用户保存的视角').mkdir()
server=(DATA/'serve_molecular_editor_v007.py').read_text(encoding='utf-8').replace('v007','v008')
with (DATA/'serve_molecular_editor_v008.py').open('x',encoding='utf-8') as f:f.write(server)
check=(DATA/'verify_atom_editor_v007.cjs').read_text(encoding='utf-8').replace('v007','v008')
needle="await page.screenshot({path:path.join(qa,'desktop-atom-editor.png'),fullPage:true});"
extra="""const countBeforeRejection=(await page.evaluate(()=>window.TaskMoleculePreview.savedViews())).length;
 await page.route('**/api/views',route=>route.request().method()==='POST'?route.fulfill({status:400,contentType:'application/json',body:JSON.stringify({error:'构型核对未通过，请还原后调整。'})}):route.continue());
 await page.locator('#update-model').click();await page.waitForFunction(()=>document.getElementById('edit-status').textContent.includes('未保存'));
 assert((await page.evaluate(()=>window.TaskMoleculePreview.savedViews())).length===countBeforeRejection,'Rejected save was kept as a saved model');
 await page.unroute('**/api/views');await page.locator('#saved-views').selectOption(view.id);await page.locator('#restore-view').click();
 """+needle
assert needle in check;check=check.replace(needle,extra,1)
with (DATA/'verify_atom_editor_v008.cjs').open('x',encoding='utf-8') as f:f.write(check)
with zipfile.ZipFile(OUT/'本题分子_原子微调预览包_v008.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
    for p in OUT.iterdir():
        if p.is_file() and p.suffix in ('.html','.cif','.txt'):z.write(p,p.name)
assert before=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
print('Saved a separate version with immediate model-save feedback and explicit validation rejection handling.')
