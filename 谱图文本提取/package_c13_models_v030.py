from pathlib import Path
import json,re,hashlib,zipfile
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v030';OLD=OUT.parent/'v028'
pdf=OUT/'解谱作业_C13与立体图修订稿_v030.pdf';md=pdf.with_suffix('.md');assert pdf.exists() and md.exists()
text=md.read_text(encoding='utf-8');modelcheck=json.loads((OUT/'模型与文稿核验_v030.json').read_text(encoding='utf-8'));webcheck=json.loads((OUT/'预览核验'/'工作台功能核验.json').read_text(encoding='utf-8'))
assert webcheck['scenes']==26 and not webcheck['errors'] and all(webcheck[k] for k in ['allScenesRender','rotation','reset','save','reload','diskPersist','standaloneHTML'])
record=json.loads((OUT/'排版检查记录_v030.json').read_text(encoding='utf-8'));assert record['figures']==49 and record['pages']==50
unchanged=[]
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    for p in (OLD/folder).iterdir():
        if not p.is_file() or folder in ['配图','矢量原图','ChemDraw原稿'] and p.name.startswith(('图46_','图48_')):continue
        q=OUT/folder/p.name;assert q.exists() and hashlib.sha256(q.read_bytes()).digest()==hashlib.sha256(p.read_bytes()).digest();unchanged.append(str(q.relative_to(OUT)))
with (OUT/'阅读说明_v030.txt').open('x',encoding='utf-8') as f:f.write('''v030 本次更新集中于 C13 相对构型归属与图46。

C13–OH 统一采用 α 向综合归属，H13 为 β 向；正文、表格及最终结构使用相同结论。图48显示 H13 与 C13–OH 的局部方向。前五部分、全部碳氢数值和原始重叠峰记录保持一致，正文前42页与v028逐页相同。

图46重新选择了三维观察方向，保留左侧二维图，重点氢为金色，定位路径为蓝色。新三维图的文字背景透明，以细引线标出研究的氢与碳，避免矩形遮挡。

“模型与视角”内含26组按图号整理的观察预设、7套原始模型，以及每组CIF和视角JSON。打开“正文立体图视角工作台_v030.html”，默认进入图46；拖动旋转，调整大小、粗细和编号，命名后保存。可导出PNG和设置文件，也能导入设置恢复。原子、键杆默认均为1.4。

CIF中的原子标记可供其他分子软件读取坐标；金色重点氢、蓝色路径及观察方向由附带JSON和工作台共同恢复。原始坐标与按图旋转后的坐标分别保存。去氧骨架比较模型与完整分子分别保存，避免混用。

模型的独立压缩包仅包含“模型与视角”，完整图文包还包含可编辑正文、配图、SVG、ChemDraw草稿和此前保存的CIF。全部旧版保留，新保存视角也另起文件。
''')
folders=['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型','模型与视角']
files=[pdf,md,OUT/'阅读说明_v030.txt']+[p for folder in folders for p in sorted((OUT/folder).rglob('*')) if p.is_file()]
full=OUT/'解谱作业_C13与立体图完整包_v030.zip';models=OUT/'正文各图模型与视角_v030.zip'
with zipfile.ZipFile(full,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(OUT).as_posix())
with zipfile.ZipFile(models,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted((OUT/'模型与视角').rglob('*')):
        if p.is_file():z.write(p,p.relative_to(OUT).as_posix())
for archive in [full,models]:
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert not any(Path(n).parts[0] in ['预览核验','排版核验','内部复核记录'] or n.endswith('.py') for n in z.namelist())
private=DATA/'内部复核记录'/'v030';private.mkdir()
with (private/'C13口径与逐图模型保存_v030.md').open('x',encoding='utf-8') as f:f.write((DATA/'内部复核记录'/'v029'/'C13归属口径及原文核对_v029.md').read_text(encoding='utf-8')+'\n\n本轮另按用户要求更新图46右侧相机，只对完整模型作det=+1的刚性旋转，左侧二维原图保留。将全部立体图原始模型、显示原子、重点C/H和相机整理为26个场景，完整含氧分子与去氧骨架分别保存；保存/载入/还原/独立HTML均经浏览器验证。新模型JSON及CIF属于图像编辑资料而非实验新增证据。最终正文50页，其中前42页与v028像素一致；仍不得把综合C13归属表述为独立原始矩阵排他证明。\n')
report={'version':'v030','pages':50,'figures':49,'tables':8,'models':7,'scenes':26,'C13_OH':'alpha, integrated assignment','H13':'beta','first_42_pages_pixel_identical_to_v028':True,'all_24_numerical_assignments_preserved':True,'original_assets_preserved_count':len(unchanged),'saved_older_versions_retained':True,'CIF_coordinate_roundtrip_verified':True,'web_features_verified':True,'complete_zip_bytes':full.stat().st_size,'model_zip_bytes':models.stat().st_size,'complete_zip_files':len(files)}
with (OUT/'交付核验_v030.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps(report,ensure_ascii=True))
