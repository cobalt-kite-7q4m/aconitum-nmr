from pathlib import Path
import json,zipfile,hashlib,re
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'解谱作业_正推稿'/'v022'
md=OUT/'解谱作业_二维三维融合稿_v022.md';pdf=OUT/'解谱作业_二维三维融合稿_v022_正式稿.pdf'
record=json.loads((OUT/'版本记录_v022.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OUT.parent/'v021'/p).read_bytes()).hexdigest()==digest for p,digest in record['previousVersionHashes'].items())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest for p,digest in record['original2DImageHashes'].items())
with (OUT/'正式稿阅读说明_v022.txt').open('x',encoding='utf-8') as f:f.write('正文正式稿共 39 页，含 40 幅图、7 张表。\n\n正文从分子式和题谱逐步展开。第六部分加入骨架正面、A、B 三视角总览，八组 NOE 与一组邻位耦合均采用原有二维图加新增三维图的并列形式。金色氢、蓝色骨架路径和红色相关弧与图注相互对应。\n\n图号、图注和正文引用已经更新。原有二维图、MestReNova 读数及二十四个碳氢归属保留；C13 的独立题谱取向与完整模型的表示继续区分。\n\nMarkdown 为可编辑正文，配图及矢量原图随包保存。原有二维原图、ChemDraw 草稿与十二个视角 CIF 另附。所有此前保存的版本保留。\n')
with (OUT/'目视排版复核_v022_正式稿.txt').open('x',encoding='utf-8') as f:f.write('已查看全部三十九页的排版总览，并放大核对新增对照图、原谱空间相关、最终构型图及归属表。\n\n图前分析段落、单组对照图和图注连排。合并含氧氢区的说明与原谱图连排。中文全角标点采用行首避让，正式稿的正文抽取结果未发现以中文逗号、分号、冒号、句号、问号或叹号开始的排版行。\n\n四十幅图的图注编号连续，七个分析部分完整，七张表保留。全部原有二维图文件的哈希一致，v021 全目录哈希一致。三维图只加入已经验收的近似模型视角，分组图中原子大小与键杆粗细均为 1.4。\n')
portable=md.read_text(encoding='utf-8').replace(OUT.as_posix()+'/','')
archive=OUT/'解谱作业_二维三维融合图文包_v022.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr(md.name,portable);z.write(pdf,pdf.name)
    for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
        for p in sorted((OUT/folder).iterdir()):
            if p.is_file():z.write(p,str(p.relative_to(OUT)))
    for name in ['使用说明.txt','正式稿阅读说明_v022.txt']:z.write(OUT/name,name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None;names=z.namelist()
    assert sum(n.startswith('配图/') and n.endswith('.png') for n in names)==40
    assert sum(n.endswith('.cif') for n in names)==12
    assert sum(n.endswith('.cdxml') for n in names)==11
    assert not any('内部' in n or '核验' in n or '文献' in n for n in names)
print(json.dumps({'archive':str(archive),'publicFiles':len(names),'pages':39,'figures':40,'CIFs':12,'previousVersionsPreserved':True},ensure_ascii=True))
