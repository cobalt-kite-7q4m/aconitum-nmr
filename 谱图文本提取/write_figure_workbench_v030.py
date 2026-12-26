from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v030'/'模型与视角'
html=(DATA/'figure_workbench_v030.html').read_text(encoding='utf-8');model=(OUT/'全部图号与模型.json').read_text(encoding='utf-8')
assert html.count('__MODEL_DATA__')==1
html=html.replace('__MODEL_DATA__',model.replace('<','\\u003c'))
with (OUT/'正文立体图视角工作台_v030.html').open('x',encoding='utf-8') as f:f.write(html)
with (OUT/'使用说明.txt').open('x',encoding='utf-8') as f:f.write('''按正文图号打开“正文立体图视角工作台_v030.html”，默认进入图46。拖动旋转，滚轮缩放，原子与键杆默认均为1.4。重点氢为金色，路径碳为蓝色，编号无白色底框。

“各图模型”中每组均有CIF与JSON。CIF保留所选模型的完整原子及键，并附研究原子标记；JSON同时保留原始坐标、观察矩阵、研究C/H与路径，工作台依此高亮。普通CIF查看器可能忽略高亮注释，可用工作台恢复完整显示。

“原始模型”保存七套未按图旋转的完整坐标，含完整分子、美观正面展示模型及五种去氧骨架比较模型。去氧模型将OAc和三个OH暂以H替代，与完整分子分别保存。

“保存视角”保存在浏览器列表；由本机预览服务打开时，还会以新文件保存到“用户保存的视角”。“导出当前设置”可把含坐标和标记的设置文件下载保存，日后用“导入设置”恢复。“还原本图预设”恢复原始模型、视角与显示参数。此前所有版本保持不动。
''')
print('Created the standalone figure workbench with 26 marked scenes.')
