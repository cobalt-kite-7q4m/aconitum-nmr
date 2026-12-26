"""Collect an independent copy; leave all manuscript-version files untouched."""
import copy
import hashlib
import json
import re
import shutil
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
SOURCE_ROOT = WORKSPACE / '解谱作业_正推稿' / 'v030'
SOURCE = SOURCE_ROOT / '模型与视角'
OUT = WORKSPACE / '立体图视角工作台_v030'
assert not OUT.exists(), 'Preserve an existing standalone folder.'
OUT.mkdir()
(OUT / '_运行支持').mkdir()
data = json.loads((SOURCE / '全部图号与模型.json').read_text(encoding='utf-8'))
original_data = copy.deepcopy(data)

def portable(value):
    if isinstance(value, dict):
        return {k: portable(v) for k, v in value.items()}
    if isinstance(value, list):
        return [portable(v) for v in value]
    if isinstance(value, str) and (value.startswith('../配图/') or value.startswith('../原有二维图/')):
        source_file = (SOURCE / value).resolve()
        assert source_file.is_relative_to(SOURCE_ROOT.resolve()) and source_file.is_file()
        relative = value[3:]
        target = OUT / relative
        target.parent.mkdir(exist_ok=True, parents=True)
        if not target.exists():
            shutil.copy2(source_file, target)
        return relative
    return value

data = portable(data)
for name in ('各图模型', '原始模型', '用户保存的视角'):
    shutil.copytree(SOURCE / name, OUT / name)
# Per-scene JSON stays useful even when opened separately from the HTML.
for file in (OUT / '各图模型').glob('*.json'):
    value = json.loads(file.read_text(encoding='utf-8'))
    file.write_text(json.dumps(portable(value), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(OUT / '全部图号与模型.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

html = (SOURCE / '正文立体图视角工作台_v030.html').read_text(encoding='utf-8')
html, count = re.subn(r'(<script id="model-data" type="application/json">)[\s\S]*?(</script>)',
    lambda m: m[1] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + m[2], html, count=1)
assert count == 1
html = html.replace("key='nmr-figure-views-v030'", "key='nmr-figure-views-v030-standalone'")
old_save = "$('save').addEventListener('click',async()=>{const v=snapshot();saved.push(v);try{localStorage.setItem(key,JSON.stringify(saved))}catch{}updateSaved();$('saved').value=String(saved.length-1);notify('已保存到本机视角列表。');if(location.protocol.startsWith('http'))try{const r=await fetch('/api/views',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(v)});if(r.ok){const x=await r.json();notify('已另存到文件夹：'+x.filename)}}catch{}});"
new_save = """$('save').addEventListener('click',async()=>{const v=snapshot();saved.push(v);try{localStorage.setItem(key,JSON.stringify(saved))}catch{}updateSaved();$('saved').value=String(saved.length-1);notify('已保存到当前浏览器；点击“导出当前设置”可另存文件。');if(location.protocol.startsWith('http'))try{const r=await fetch('/api/views',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(v)});const x=await r.json();if(!r.ok)throw new Error(x.error||'文件保存失败');notify('已另存到“用户保存的视角”：'+x.filename);}catch(e){notify('已保存到当前浏览器。文件另存未完成，请点击“导出当前设置”保存。');}});"""
assert old_save in html
html = html.replace(old_save, new_save)
old_boot = "try{saved=JSON.parse(localStorage.getItem(key)||'[]').filter(valid)}catch{saved=[]}updateSaved();choose(packageData.initialScene);new ResizeObserver(draw).observe(canvas);"
new_boot = """try{saved=JSON.parse(localStorage.getItem(key)||'[]').filter(valid)}catch{saved=[]}updateSaved();choose(packageData.initialScene);new ResizeObserver(draw).observe(canvas);
window.workbenchReady=(async()=>{if(!location.protocol.startsWith('http')){notify('当前直接打开 HTML：视角保存在此浏览器，可用“导出当前设置”另存文件。');return;}try{const r=await fetch('/api/views',{cache:'no-store'});if(!r.ok)throw new Error('读取失败');const data=await r.json(),seen=new Set(saved.map(v=>JSON.stringify(v))),selectedBefore=$('saved').value;for(const v of data.views||[]){if(valid(v)&&!seen.has(JSON.stringify(v))){saved.push(v);seen.add(JSON.stringify(v));}}try{localStorage.setItem(key,JSON.stringify(saved))}catch{}updateSaved();if(selectedBefore)$('saved').value=selectedBefore;notify(`工作台已就绪；文件夹内有 ${data.views.length} 个已保存视角。每次保存都会另起文件。`);}catch{notify('视角可保存在当前浏览器，也可用“导出当前设置”另存文件。');}})();"""
assert old_boot in html
html = html.replace(old_boot, new_boot)
html = html.replace('保存的新视角另起文件，不覆盖原稿。', '双击“打开视角工作台”即可启动；保存的新视角另起文件，重开后自动回到列表。直接打开 HTML 时可用“导出当前设置”保存文件。')
(OUT / '立体图视角工作台.html').write_text(html, encoding='utf-8')
shutil.copy2(WORKSPACE / '谱图文本提取' / 'standalone_workbench_server_v030.pyw', OUT / '_运行支持' / '启动工作台.pyw')
runtime = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/pythonw.exe'
assert runtime.is_file()
launcher = f'''Option Explicit
Dim files, shell, folder, runtime, entry
Set files = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
folder = files.GetParentFolderName(WScript.ScriptFullName)
runtime = "{str(runtime)}"
entry = folder & "\\_运行支持\\启动工作台.pyw"
If files.FileExists(runtime) Then
    shell.Run Chr(34) & runtime & Chr(34) & " " & Chr(34) & entry & Chr(34), 0, False
Else
    shell.Run Chr(34) & folder & "\\立体图视角工作台.html" & Chr(34), 1, False
End If
'''
(OUT / '打开视角工作台.vbs').write_text(launcher, encoding='utf-16')
instructions = '''立体图视角工作台（v030 独立保存版）

下次怎么打开
双击桌面的“解谱立体图工作台”，或本文件夹里的“打开视角工作台”。它会自动启动并在浏览器中打开，电脑重启后也可照常使用，不需要先打开 Codex。重复打开会沿用已经运行的工作台。

怎样保存、还原
选好图号，拖动旋转、滚轮缩放，给视角起名后点击“保存视角”。每次都会在“用户保存的视角”内另存一个 JSON 文件，含模型坐标、观察方向、重点 C/H 与显示参数；同名保存也不会覆盖之前的文件。下次从快捷方式进入，文件夹里的视角会自动出现在“已保存”列表中。选中后点击“载入所选视角”。“还原本图预设”恢复本图原始坐标和显示设置，已经保存的视角仍然保留。

HTML 也可以直接打开
“立体图视角工作台.html”已包含全部模型数据，配图和模型下载文件也已放在本文件夹中，离线可用。直接双击 HTML 时，“保存视角”会保存在当前浏览器；需要独立文件时点击“导出当前设置”，日后用“导入设置”恢复。从桌面快捷方式或“打开视角工作台”进入，可直接保存到本文件夹。

文件都放在哪里
“各图模型”：26 组图号对应的 CIF、JSON，包含预设视角与研究原子标记。
“原始模型”：7 套原始坐标模型。
“配图”和“原有二维图”：正文定位图与二维图，保留与模型的对应关系。
“全部图号与模型.json”：整套模型及预设。
“用户保存的视角”：你自行保存的新视角。
“_运行支持”：自动打开及保存视角所需的运行文件，请与工作台一起保留。

要备份或搬动时，复制整个“立体图视角工作台_v030”文件夹即可。在这台电脑上，即使文件夹改位置，里面的“打开视角工作台”仍可打开；桌面快捷方式指向原位置，移动后可重新给“打开视角工作台”创建桌面快捷方式。另一台电脑可直接打开 HTML；自动启动入口使用本机已有的 Python 运行环境。

默认进入图46；原子大小和键杆粗细都是1.4。重点氢为金色，研究路径为蓝色，编号使用透明背景。原先 v030 文稿和工作台均保留。
'''
(OUT / '使用说明.txt').write_text(instructions, encoding='utf-8-sig')
manifest = []
for file in sorted(OUT.rglob('*')):
    if file.is_file():
        manifest.append({'file': file.relative_to(OUT).as_posix(), 'bytes': file.stat().st_size,
                         'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
(OUT / '_运行支持' / '初始文件清单.json').write_text(json.dumps({'files': manifest}, ensure_ascii=False, indent=2), encoding='utf-8')
assert data['models'] == original_data['models']
assert [s['rotationMatrix'] for s in data['scenes']] == [s['rotationMatrix'] for s in original_data['scenes']]
for s in data['scenes']:
    for k in ('paperImage', 'cifFile', 'settingsFile'):
        assert (OUT / s[k]).is_file(), (s['id'], k, s[k])
print(json.dumps({'folder': str(OUT), 'scenes': len(data['scenes']), 'models': len(data['models']),
                  'files': len(manifest), 'copiedSavedViews': len(list((OUT / '用户保存的视角').glob('*.json')))}, ensure_ascii=True))
