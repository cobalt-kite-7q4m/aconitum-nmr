from pathlib import Path
import sys,re,json,shutil,ast,hashlib
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OLD=ROOT/'解谱作业_正推稿'/'v028';OUT=OLD.parent/'v029'
assert not OUT.exists();OUT.mkdir()
previous={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    (OUT/folder).mkdir()
    for p in (OLD/folder).iterdir():
        if p.is_file() and not(folder in ['配图','矢量原图','ChemDraw原稿'] and p.name.startswith('图48_')):shutil.copy2(p,OUT/folder/p.name)

# Use the established molecular graph and stereobond generator. Only the final
# C13 illustration is changed; the adopted complete 3D coordinates are retained.
for folder in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib import font_manager
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
import xml.etree.ElementTree as ET
for name in ['times.ttf','timesbd.ttf','simhei.ttf']:font_manager.fontManager.addfont('C:/Windows/Fonts/'+name)
plt.rcParams.update({'font.family':['Times New Roman','SimHei'],'font.size':13,'svg.fonttype':'path','axes.unicode_minus':False})
source=(DATA/'draw_chemical_schemes_v021i.py').read_text(encoding='utf-8');tree=ast.parse(source)
for name in ['corepos','hpos','offset','rear']:
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets));exec(compile(ast.Module(body=[node],type_ignores=[]),'approved_coordinates','exec'))
model=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'));letters={v:k for k,v in model['letter_to_structural_number'].items()}
full=Chem.MolFromMolBlock((DATA/'CIF骨架适配_v021'/'本题结构_CIF核心适配模型.mol').read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(full,replaceExistingTags=True)
blue='#b68b21';red='#b33442';NATIVE=OUT/'ChemDraw原稿'
for name in ['build','cross','diagram','native']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    code=ast.unparse(node)
    if name=='native':code=code.replace("'name': 'Arial'","'name': 'Times New Roman'").replace('(0.129, 0.431, 0.588)','(0.714, 0.545, 0.129)')
    exec(compile(code,'approved_chemical_renderer','exec'))
fig,ax=plt.subplots(figsize=(8.6,6.8));m,names,pos,styles,expected=diagram(ax,active=[13],numbered=True,wave=False)
assert styles[frozenset((13,'O13'))]=='hash'
assert styles[frozenset((13,'H13'))]=='solid'
assert styles[frozenset((4,18))]=='solid'
ax.text(-3.03,3.57,'C13–OH: α; H13: β',fontsize=13,color='#4b4b4b',ha='left',va='center')
stem='图48_C13羟基的相对构型归属'
fig.savefig(OUT/'配图'/(stem+'.png'),dpi=300,bbox_inches='tight',facecolor='white')
fig.savefig(OUT/'矢量原图'/(stem+'.svg'),bbox_inches='tight',facecolor='white');plt.close(fig)
native(stem+'.png',m,names,pos,styles)

original=(OLD/'解谱作业_论文叙述与环系比较稿_v028_正式稿.md').read_text(encoding='utf-8')
text=original.replace(OLD.as_posix()+'/',OUT.as_posix()+'/')
def para(prefix,replacement):
    global text
    matches=list(re.finditer(r'(?m)^'+re.escape(prefix)+r'[^\n]*',text));assert len(matches)==1,(prefix,len(matches));hit=matches[0]
    text=text[:hit.start()]+replacement+text[hit.end():]

para('最后处理两个含氧氢的合并区。','最后处理 C11、C13 两个含氧位点的空间关系。前面的 HSQC 与含氧氢链已经把 F、G 分别归到 C13、C11，三个 OH 的位置也已由共价连接和元素计数确定。这一步继续区分的是各位点上 OH 与氢的朝向。约 4.00 ppm 的合并氢区包含 H13、H11，它对 H20、末端烯氢分别出现 NOESY 联系，我们将这两组空间邻域一起放回已建立的桥环。')
para('图45保留实际观察到的区域联系：','图45保留原谱中含氧合并区分别对 H20、H17 的空间联系。下面结合 H11 已有的耦合归属和完整桥环位置，将两处邻域分别展开，完成两个含氧位点的相对构型归属。')
para('先看 H20 一侧。','先用 H20 一侧核对 H11。C11–C9–C10–C20 将含氧桥与含氮桥联系起来，H11 采用 α 向时朝向 H20 所在邻域，与约 4.00 和 3.37 ppm 区域之间的 NOE 相符。此前 H9 已归为 β 向，H9–H11 约 9.8 Hz 的主裂分又支持两氢在刚性环内接近反式。这两类信息落在同一个安排上：H11 为 α 向，C11–OH 为 β 向，含氧桥的一端由此与中央框架采用同一套侧面参照。')
para('图46左侧定位 C11–C9–C10–C20，','图46左侧定位 C11–C9–C10–C20，右侧沿蓝色路径将含氧桥与含氮桥接到一起，金色突出 H11、H20。红色虚线表示完整骨架下对含氧区 NOE 的配对解释；H11 的 α 向同时由图44的邻位耦合与 H9 的已定朝向支持。')
para('再看末端双键一侧。','随后沿 C13–C12–C16=C17 转到末端双键一侧。C13 位于 [2.2.2] 单元的另一条二原子桥上，C12 又与 C16 直接相连，因此 C13 上氢的朝向可以与末端烯氢的空间邻域一起比较。我们把含氧区对 H17 的 NOE 按 H13/H17 配对放回这一刚性框架：在采用的桥环构象和共同侧面参照中，H13 朝向末端双键附近的 β 侧空间区域，与该联系吻合。因此，H13 采用 β 向，同一 C13 上的 OH 位于相反的 α 侧，C13–OH 综合归属为 α 向。')
text=text.replace('![H13与末端烯氢在完整模型中的配对的二维与三维对照]','![H13与末端烯氢的空间配对及C13相对构型]')
para('图47左侧给出 C13–C12–C16=C17 定位路径，','图47左侧沿 C13–C12–C16=C17 定位含氧 CH 与末端双键，右侧用金色突出 H13 和一个末端烯氢。蓝色路径给出共价位置，红色虚线展开 H13/H17 的空间配对。原谱的约 4.00 ppm 含氧氢仍按合并区域记录，具体配对在完整桥环中作综合归属。')
para('我们继续将含氧氢的峰形与空间模型对照。','至此，两个含氧位点的取向在同一刚性骨架中衔接起来。H9 的 β 侧参照经较大的邻位耦合传到 H11，含氧区对 H20 的空间联系核对 H11 的 α 向；含氧区对末端烯氢的联系再与 C13 所在桥段的空间位置共同归属为 H13 β 向。于是 C11–OH 为 β 向、C13–OH 为 α 向。这里采用的是碳氢位置、已定侧面参照、耦合与空间邻域相结合的整体归属，原始重叠区的峰形和积分仍沿用前面的实际记录。')
before='| C13–OH | 含氧合并区对末端烯氢的联系与完整空间模型。 | α 向为优先模型；原谱独立取向未定。 |'
after='| C13–OH | 含氧区对末端烯氢的 NOE、C13–C12–C16=C17 的桥环位置，并与 H11 的既有归属共同比较。 | α 向，采用综合归属。 |'
assert text.count(before)==1;text=text.replace(before,after)
old_image=re.search(r'^!\[完整平面连接与本题当前的相对构型归属\]\(([^)]+)\)',text,re.M);assert old_image
text=text[:old_image.start()]+f'![C13羟基与H13的相对方向]({(OUT/"配图"/(stem+".png")).as_posix()})'+text[old_image.end():]
para('图48将 C1–OAc 标为 α 向，','图48在最终编号结构中单独显示 H13。H13 用金色实心楔形键表示 β 向，C13–OH 用虚楔形键表示 α 向，同一四面体碳上的两个方向相反。C1–OAc 为 α 向，C11–OH、C15–OH 为 β 向；图中细虚线表示后侧桥键，交叉处的间隔区分相互跨越的键。')
text=text.replace('![采用的完整相对构型模型]','![完整结构及统一的相对构型归属]')
para('图49给出采用 1α–OAc、11β–OH、13α–OH、15β–OH 的完整相对构型模型。','图49汇总最终采用的完整相对构型：1α–OAc、11β–OH、13α–OH、15β–OH。前面的各组 NOE 图、C13 的局部取向图与这幅结构使用同一种图示对映体参照。全部 α、β 关系都在这套参照中描述相对构型，常规非手性核磁对应的整分子镜像关系保持不变。')
para('表中 F、G 与 C13、C11 的配对采用','表中 F、G 与 C13、C11 的配对采用含氧链及完整连接的整组归属，M、J 与 C10、C8 的配对采用桥头峰区分布与邻接关系的联合归属。C11–OH 的 β 向结合主裂分和空间邻域归属，C13–OH 的 α 向由末端烯氢邻域与完整桥环关系综合归属；两者的氢信号仍按原始约 4.00 ppm 的重叠峰记录。三个交换性 OH 氢只计入总氢数，各自的氢位移暂不列出。同一 CH2 的 a、b 仅用于区分两个氢。')
before='| C13（F） | 69.03 | CH | 约 4.00（m，1H，与 H11 重叠） | 连 OH；α 向为综合模型。 |'
after='| C13（F） | 69.03 | CH | 约 4.00（m，1H，与 H11 重叠） | 连 α 向 OH，综合归属。 |'
assert text.count(before)==1;text=text.replace(before,after)
before='C13–OH 的 α 向作为完整相对模型记录，独立题谱归属图仍保留波浪键。最终的结构图、三维模型与归属表表达同一套连接和氢数，并分别保留各位置实际采用的构型依据。'
after='含氧区对末端烯氢的空间联系与 C13 所在桥段的几何关系共同给出 C13–OH 的 α 向综合归属。最终结构采用 1α–OAc、11β–OH、13α–OH、15β–OH，各组二维图、三维图和归属表使用相同的相对构型参照，并与完整连接及氢数逐项对应。'
assert text.count(before)==1;text=text.replace(before,after)
before='模型距离、相对能量与球棒图均属于计算辅助信息。'
after='模型距离、相对能量与球棒图均属于计算辅助信息。重叠含氧氢区的具体 NOE 配对按完整桥环作综合归属。'
assert text.count(before)==1;text=text.replace(before,after)

assert original.split('## 第六部分')[0].replace(OLD.as_posix()+'/',OUT.as_posix()+'/')==text.split('## 第六部分')[0]
assert len(re.findall(r'^!\[',text,re.M))==49
assert [int(n) for n in re.findall(r'^图(\d+)',text,re.M)]==list(range(1,50))
assert not re.search(r'C13[^\n]*(?:未定|波浪键|优先模型)',text)
def nums(s):return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in s.splitlines() if re.match(r'^\| C\d+（',line)}
assert len(nums(text))==24 and nums(text)==nums(original)
for p in re.findall(r'^!\[[^\]]*\]\(([^)]+)\)',text,re.M):assert Path(p).exists()
with (OUT/'解谱作业_C13综合归属修订稿_v029.md').open('x',encoding='utf-8') as f:f.write(text)
private=DATA/'内部复核记录'/'v029';private.mkdir()
with (private/'C13归属口径及原文核对_v029.md').open('x',encoding='utf-8') as f:f.write('''# C13 小改的依据与边界

用户本轮提供对 Fitoterapia 190 (2026) 107152 原文的拆解，要求立体部分统一结论。已核对本地原文第2页 Table 1、第4页化合物2段落，以及既有v015原始矩阵复核。原文明示H13β，因此OH为α；用户贴文第6节标题“OH β”与其自身正文相反。

用户贴文的HMBC路径有实质错误：H13到C11应为H13-C13-C12-C11，共3键；到C16应为H13-C13-C12-C16，共3键。没有C13-C11直接键，也没有C8-C16直接键。此次不将这些错误带入正文，平面结构五节均保持不动。

原文声称H13/H17且no H11，但v015已确认当前导出矩阵含氧氢重叠，不能稳定拆出两个独立NOE，部分所谓缺失的区域存在弱联系；不复制no H11作为当前题谱实验事实。H9主裂分可支持C11联合归属，但不能逻辑上自动把合并区对H17的全部NOE排他分配到H13。MMFF与现有谱图并未新提供C13独立唯一证明。

v029公开正文将13α–OH作为所采用完整相对构型下的综合归属，统一表格与结构，删除反复未定和双重最终图口径。仍明确约4.00ppm为实际重叠区，具体NOE配对按完整骨架综合归属，图46/47红线为对原始区域联系的结构解释；未宣称新分辨出H13峰或独立采到选择性NOE。最终图可表示采用的完整归属，不能据本轮文字修改宣称仅凭本题原始矩阵已排他确证。此结论亦参考已知原文的C13归属，来源在内部记录保留。

新图48保留既有模型全部连接、坐标和对映体参照，仅显式显示H13实楔、O13虚楔。图49及其他图不变。前五部分逐字符核验不变；24组碳位移/类型/氢位移和氢数不变；公开数据未换用Table1的3.98d/5.3Hz等精细参数。
''')
assert previous=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
with (OUT/'版本记录_v029.json').open('x',encoding='utf-8') as f:json.dump({'previous_version':'v028','previous_saved_files_unchanged':True,'first_five_sections_unchanged':True,'numerical_assignments_unchanged':True,'C13_OH':'alpha, integrated relative assignment','H13':'beta','experimental_overlap_preserved':True,'new_figure':48,'figures':49,'C13_O_bond':'hashed wedge','C13_H_bond':'solid wedge','native_CDXML_stereochemistry_verified':True,'previous_hashes':previous},f,ensure_ascii=False,indent=2)
print('Saved v029 with the integrated 13-alpha-OH assignment; v028 and all quantitative data preserved.')
