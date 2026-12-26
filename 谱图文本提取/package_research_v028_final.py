from pathlib import Path
import sys,json,hashlib,zipfile,re
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v028'
sys.path.insert(0,str(DATA/'分析工具包'))
from PIL import Image,ImageChops
old=json.loads((OUT/'排版检查记录_v028.json').read_text(encoding='utf-8'));final=json.loads((OUT/'排版检查记录_v028_正式稿.json').read_text(encoding='utf-8'))
assert old['pages']==final['pages']==49 and final['figures']==49 and final['tables']==8
changed=[]
for p in sorted((OUT/'排版核验_正式稿').glob('page-*.png')):
    previous=OUT/'排版核验'/p.name
    with Image.open(p) as a,Image.open(previous) as b:
        if a.size!=b.size or ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():changed.append(int(re.search(r'(\d+)\.png',p.name).group(1)))
md=OUT/'解谱作业_论文叙述与环系比较稿_v028_正式稿.md';pdf=md.with_suffix('.pdf')
assert pdf.exists()
readme=(OUT/'阅读说明_v028.txt').read_text(encoding='utf-8').replace('“定稿.md”','“正式稿.md”')
readme+='\n正式交付文件带有“正式稿”后缀。本目录中先前保存的排版稿继续保留。\n'
with (OUT/'阅读说明_v028_正式稿.txt').open('x',encoding='utf-8') as f:f.write(readme)
allowed=['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']
files=[pdf,md,OUT/'阅读说明_v028_正式稿.txt']+[p for folder in allowed for p in sorted((OUT/folder).rglob('*')) if p.is_file()]
archive=OUT/'解谱作业_论文叙述与环系比较图文包_v028.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(OUT).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(len(Path(n).parts)==1 or Path(n).parts[0] in allowed for n in z.namelist())
    assert not any(n.endswith('.json') or n.endswith('.py') for n in z.namelist())
record={'version':'v028','PDF':str(pdf),'ZIP':str(archive),'pages':49,'figures':49,'tables':8,'all_final_pages_rendered':True,'changed_pages_from_previously_visually_checked_render':changed,'other_pages_pixel_identical_to_checked_render':49-len(changed),'font_checks':final['fonts'],'English_numbers_not_in_Times':len(final['Latin_digits_outside_Times']),'archive_files':len(files),'archive_bytes':archive.stat().st_size,'PDF_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'previous_saved_versions_preserved':True}
with (OUT/'交付核验_v028_正式稿.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in record.items() if k not in ['font_checks','PDF','ZIP']},ensure_ascii=True))
