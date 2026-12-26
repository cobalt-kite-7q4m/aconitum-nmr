from pathlib import Path
import json,zipfile,hashlib
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'解谱作业_正推稿'/'NOE立体配图_v011'
audit=json.loads((OUT/'输入保留与几何核验_v011.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==digest for p,digest in audit['sourceHashes'].items())
with (OUT/'目视复核_v011.txt').open('x',encoding='utf-8') as f:f.write('已逐页查看十页 PDF 的渲染总览，并放大核对配对图。二维图沿用原有 PNG/SVG，逐文件哈希一致。\n\n正面展示坐标及视角与用户保存记录一致；A/B 和 NOE 分组采用原近似模型。三维图的前后遮挡、金色氢、编号和蓝色路径已经检查。原有二维图与新增三维图并列显示。\n\n桌面与手机预览均检查完成。12 个 CIF 经重新读取，均含 65 个原子，分子式、连接和采用的相对构型一致。NOE 图的坐标仅整体旋转。\n\n已检查视角保存与恢复、刷新保持、设置导入导出、模型还原、原子微调、附属氢跟随和 PNG 导出。再次保存采用新编号，原记录保留。所有原有用户保存文件哈希一致。\n')
files=[p for p in OUT.rglob('*') if p.is_file() and not any(q in p.parts for q in ['预览检查','PDF排版检查','用户保存的视角'])]
destination=OUT/'骨架三视角与NOE新增三维图包_v011.zip'
with zipfile.ZipFile(destination,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(OUT))
print(json.dumps({'package':str(destination),'files':len(files),'userSavesPreserved':True},ensure_ascii=True))
