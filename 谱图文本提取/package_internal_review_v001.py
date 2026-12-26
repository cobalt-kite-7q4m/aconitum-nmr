from pathlib import Path
import json,re,shutil,csv,html,zipfile,hashlib

ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'内部复习本'/'v001';QA=OUT/'_制作核验'
MD=OUT/'解谱内部复习本_从碳氢谱到六环结构_v001.md';PDF=MD.with_suffix('.pdf');WEB=OUT/'打开复习本.html'
record=json.loads((QA/'排版检查_04'/'排版与文字核验.json').read_text(encoding='utf-8'))
assert record['LatinOutsideTimes']==[] and len(record['figures'])==40 and len(record['chapters'])==18
raw=OUT/'原题谱图';raw.mkdir()
names=['IR','1H','13C','DEPT-135','HSQC','COSY','NOESY','HMBC'];source_map=[]
for i,name in enumerate(names,1):
    source=ROOT/'谱图文本提取'/'原Word内嵌谱图'/f'image{i}.png';target=raw/(str(i).zfill(2)+'_'+name+'.png');shutil.copy2(source,target)
    source_map.append({'name':name,'source':str(source),'file':target.name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
cards=''.join(f'<section id="s{i}"><h2>{i}. {html.escape(v["name"])}</h2><a href="{html.escape(v["file"])}" target="_blank"><img src="{html.escape(v["file"])}" alt="原题{html.escape(v["name"])}谱图"></a><p>点击图片可单独放大。题面杂质与原始标注均保留。</p></section>' for i,v in enumerate(source_map,1))
nav=' · '.join(f'<a href="#s{i}">{html.escape(v["name"])}</a>' for i,v in enumerate(source_map,1))
gallery='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>原题谱图练习</title><style>body{margin:0;background:#f2f5f7;color:#29475b;font:17px/1.8 "Times New Roman","SimSun",serif}main{max-width:1450px;margin:auto;padding:25px}section{background:white;padding:22px;margin:24px 0;border-radius:8px;scroll-margin-top:15px}h1,h2{font-family:"Times New Roman","SimHei",sans-serif}img{width:100%;height:auto}a{color:#377e9c}nav{padding:13px;background:white;border-radius:8px}p{color:#6b8190}</style></head><body><main><h1>原题谱图练习</h1><p>先读复习本，再遮住讲解独立读谱。这里保留原 Word 中的八张谱图。</p><nav>'+nav+'　|　<a href="../打开复习本.html">返回复习本</a></nav>'+cards+'</main></body></html>'
(raw/'打开原题谱图.html').write_text(gallery,encoding='utf-8')
(raw/'图片来源.json').write_text(json.dumps(source_map,ensure_ascii=False,indent=2),encoding='utf-8')
text=MD.read_text(encoding='utf-8');table_groups=re.findall(r'(?:^\|[^\n]*\n)+',text,re.M)
for header,name in [('标签','碳氢对应清单.tsv'),('编号与碳标签','完整编号归属表.tsv')]:
    table=next(t for t in table_groups if t.startswith('| '+header+' |'))
    rows=[]
    for line in table.splitlines():
        parts=[p.strip() for p in line.strip().strip('|').split('|')]
        if not all(re.fullmatch(r':?-+:?',p) for p in parts):rows.append(parts)
    assert len(rows)==25
    with (OUT/name).open('x',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
with (OUT/'学习记录空表.tsv').open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter='\t');writer.writerow(['碳标签','δC','DEPT表现','类型','HSQC直接氢','积分与氢数','COSY片段','HMBC邻域','本次归属与理由']);writer.writerows([[chr(n)]+['']*8 for n in range(ord('A'),ord('X')+1)])
links=f'<div style="margin:22px 0;padding:12px 16px;background:#edf3f6;border-radius:6px"><a href="原题谱图/打开原题谱图.html">打开原题谱图练习</a>　·　<a href="{PDF.name}">打开PDF</a>　·　<a href="{MD.name}" download>保存文字稿</a></div>'
webtext=WEB.read_text(encoding='utf-8');assert '</p><nav>' in webtext
WEB.write_text(webtext.replace('</p><nav>','</p>'+links+'<nav>',1),encoding='utf-8')
instructions=f'''解谱内部复习本 v001

这是在定稿 v030 基础上另存的内部学习版本，共 {record['pages']} 页，17 章加附录，40 幅配图，包含 11 幅新增教学图、18 道带完整讲解的练习，以及两组简单酯的教学模拟谱。

怎样开始
双击“打开复习本.html”可离线阅读，目录可跳转，原题谱图和 PDF 入口都在页面上方。PDF 适合连续阅读、批注和打印。Markdown 文字稿保留可编辑正文；配图采用相对路径，与“配图”文件夹一起保存即可。

建议的三遍读法
第一遍读前九章，重点看位置、面积、裂分、碳类型、HSQC 对应和三个官能团。第二遍读第十至十三章，拿纸跟着剩余价态逐条接键，再看立体部分。第三遍先做第十四章练习，再看第十六章的两个模拟小分子，检查自己能否把方法用到别的谱。

原题与练习资料
“原题谱图”保存八张原 Word 谱图，双击其中的“打开原题谱图.html”可集中浏览；点击图片可单独放大。“学习记录空表.tsv”可以用表格软件打开，按 A–X 自行填读数和理由。两个归属表 TSV 是讲解完成后的对照答案。

数据与模型的说明
本书保留定稿的原题碳氢数值，不新增实验。新增曲线与二维图来自既有原生导出；模拟谱和模拟分子都已明确标为教学设定。C13 等综合立体归属在内部本中说明了实际重叠和已知归属核对的作用。三维模型用于辅助理解，与实验峰分别看待。

三维图仍可在桌面“解谱立体图工作台”里按正文图号调整。原有文稿、模型和已保存视角保持原样。

备份时复制整个 v001 文件夹，或保存“内部复习本_完整包_v001.zip”。后续修改继续递增版本号。
'''
(OUT/'先读我.txt').write_text(instructions,encoding='utf-8-sig')
files=[PDF,MD,WEB,OUT/'先读我.txt',OUT/'碳氢对应清单.tsv',OUT/'完整编号归属表.tsv',OUT/'学习记录空表.tsv']
for folder in ['配图','矢量教学图','原题谱图']:files.extend(p for p in (OUT/folder).rglob('*') if p.is_file())
manifest=[{'file':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)]
manifest_path=OUT/'文件清单.json';manifest_path.write_text(json.dumps({'version':'v001','files':manifest},ensure_ascii=False,indent=2),encoding='utf-8');files.append(manifest_path)
zip_path=OUT/'内部复习本_完整包_v001.zip';assert not zip_path.exists()
with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for p in files:z.write(p,p.relative_to(OUT))
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(files)
delivery={'pages':record['pages'],'figures':40,'newTeachingFigures':11,'chapters':17,'appendices':1,'exercises':18,'rawSpectrumImages':8,'filesInBundle':len(files),'bundleBytes':zip_path.stat().st_size,'PDFBytes':PDF.stat().st_size,'PDF':str(PDF),'HTML':str(WEB),'ZIP':str(zip_path)}
(QA/'交付核验.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(delivery,ensure_ascii=True))
