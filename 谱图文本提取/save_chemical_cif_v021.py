from pathlib import Path
import re,json,shutil,hashlib

ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿';PREVIOUS=BASE/'v020';OUT=BASE/'v021'
assert not OUT.exists()
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in PREVIOUS.rglob('*') if p.is_file()}
source_word=ROOT/'2D_NMR_Problems_2026_final_ver.docx'
word_hash=hashlib.sha256(source_word.read_bytes()).hexdigest()
assert word_hash=='413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'
NEW=ROOT/'谱图文本提取'/'化学线式图_v021i'
old=(PREVIOUS/'解谱作业_NOE分组图解稿_v020.md').read_text(encoding='utf-8')
text=old.replace((PREVIOUS/'配图').as_posix(),(OUT/'配图').as_posix())
OUT.mkdir();shutil.copytree(PREVIOUS/'配图',OUT/'配图');shutil.copytree(PREVIOUS/'矢量原图',OUT/'矢量原图')
replaced=[]
for p in sorted((NEW/'配图').glob('*.png')):
    number=int(re.match(r'图(\d+)_',p.name).group(1))
    oldfig=next((OUT/'配图').glob(f'图{number:02d}_*.png'))
    if p.name!=oldfig.name:
        text=text.replace(oldfig.as_posix(),(OUT/'配图'/p.name).as_posix())
        oldfig.unlink()
    shutil.copy2(p,OUT/'配图'/p.name)
    for svg in (OUT/'矢量原图').glob(f'图{number:02d}_*.svg'):svg.unlink()
    shutil.copy2(p.with_suffix('.svg'),OUT/'矢量原图'/p.with_suffix('.svg').name)
    replaced.append(number)

def paragraph(prefix,new):
    global text
    pattern=r'^'+re.escape(prefix)+r'[^\n]*$'
    assert len(re.findall(pattern,text,re.M))==1,prefix
    text=re.sub(pattern,lambda m:new,text,flags=re.M)

paragraph('图22按同一方位',
    '图22按同一方位排列各片段，依次加入 M 桥头、H–O 含氮桥、J 桥头及 D–B–P 连接。四幅分图保持各碳的位置，新增的键逐步把局部片段并入完整骨架；桥键在交叉处留出间隔，便于追踪每条连接。此处表达平面连接，取代基朝向在下一部分讨论。')
paragraph('我们把空间联系逐组画开',
    '我们把空间联系逐组画开，并统一采用化学线式图。图中省略与当前讨论无关的碳上氢，蓝色 C–C 路径和 C–H 键定位正在比较的两个氢，红色弯曲虚线表示 NOE 联系。常规环键采用一致的线式比例，桥键用虚线和交叉间隔表现穿插关系，取代基及相关氢用楔形键表示朝向。各幅图沿用本节最后讨论的完整相对构型模型，因此不同组联系可以直接放在同一骨架上比较。')
intro='为了看清六环核心的穿插关系，我们将文献［2］中相关化合物的晶体骨架与已经建立的本题连接图逐原子对应。共同核心包含十八个碳和一个氮，六个环的连接一致。随后保留这一核心，将外围取代基换为本题的 N–乙基、乙酸酯、三个羟基及末端亚甲基，并在核心约束下调整局部几何，得到本题的适配模型。该模型用于图式安排和空间邻域核对；取代基的相对朝向继续由下面的谱学分析与完整构型模型说明。'
needle='![空间骨架的两个观察方向]'
assert needle in text
text=text.replace(needle,intro+'\n\n![结构编号与相关氢的选择性显示]',1)
paragraph('图25先给出同一模型',
    '图25左侧给出完整结构编号，右侧以 H1、H5 为例，仅显示这一组 NOE 涉及的氢，并标出 C1–C10–C5 定位路径。图中的上下位置服务于线式布局，α、β 沿用下文以 C18 甲基一侧建立的统一参照；楔形键表示各键在当前投影中的前后朝向。')
paragraph('图27用青绿色',
    '图27用蓝色突出 C18–C4–C5，C18 以 CH3 表示整组三氢，H5 单独显示。红色弯曲虚线连接甲基氢组与 H5，表达原谱中这两组信号的 NOE 联系。')
paragraph('图28只突出',
    '图28只突出 H5、H9 及蓝色 C5–C10–C9 路径。骨架键用于定位两个氢，红色弯曲虚线表示两组氢之间的 NOE 联系，H9 由此加入 β 侧参照。')
paragraph('图29以青绿色',
    '图29以蓝色定位 C1、C10、C5，并单独显示 H1 与 H5。H1 所在的酯化碳和 H5 所在的桥环位置，都可沿这条骨架路径找到，红色弯曲虚线标出二者的 NOE 联系。')
paragraph('图31用蓝色',
    '图31用蓝色突出 C15–C8–C7 和 H15、H7。红色弯曲虚线表示完整模型对 4.18 与约 2.03 ppm 区域联系的解释；该脂肪氢区同时包含一个 H2，归属由区域 NOE 与桥环几何共同支持。')
paragraph('图34以紫色',
    '图34以蓝色突出 H9–C9–C11–H11，红色实线弧标注约 9.8 Hz 的邻位耦合。前面的 NOE 建立 H9 朝向，一维主裂分再将这一参照传递到 H11。')
paragraph('图36以橙色',
    '图36以蓝色定位 C11–C9–C10–C20，并将 H11、H20 单独显示。红色弯曲虚线表示完整模型对含氧合并区 NOE 的配对解释；原谱区域相关见图35，C11 的联合归属同时使用图34中的耦合线索。')
paragraph('图37以橙色',
    '图37以蓝色定位 C13–C12–C16=C17，单独显示完整模型中的 H13 和一个 H17。红色弯曲虚线标出这组配对；题谱给出的是约 4.00 ppm 合并氢区对烯氢的 NOE，图中单个氢的配对采用完整模型解释。')
text=text.rstrip()+'\n\n［2］K. G. M. Kou 等，A Unifying Synthesis Approach to the C18-, C19-, and C20-Diterpenoid Alkaloids，Journal of the American Chemical Society 139（2017），13882–13896，DOI：10.1021/jacs.7b07706。相关补充材料的 endo-108 晶体骨架用于已完成平面连接后的核心对应、几何适配和图式参考；本题所绘为取代基修改并经过几何优化的适配模型。\n'

def numerical(t):
    return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert len(numerical(text))==24 and numerical(old)==numerical(text)
md=OUT/'解谱作业_化学线式与CIF适配稿_v021.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
shutil.copytree(NEW/'ChemDraw原稿',OUT/'ChemDraw原稿')
models=OUT/'适配模型';models.mkdir()
for extension in ('mol','sdf'):
    p=ROOT/'谱图文本提取'/'CIF骨架适配_v021'/('本题结构_CIF核心适配模型.'+extension)
    shutil.copy2(p,models/p.name)
readme='''本包为 v021，所有此前版本均保留。

正文为 PDF 与 Markdown，39 幅配图中重新绘制了 14 幅结构线式图；矢量原图可缩放、编辑。

“ChemDraw原稿”包含 11 幅 CDXML：9 幅单组相关图和2幅最终结构图。CDXML 已通过结构解析核对，分子式均为 C24H35NO5，已标出的立体键与本稿采用的模型一致。文件为可编辑的原生格式草稿；当前桌面连接未能操作 ChemDraw，软件中的实际显示尚待打开核验。

“适配模型”包含 MOL 与 SDF 三维结构。将提供的 JACS 晶体 CIF 六环核心对应到本题后，按本题连接图调整取代基并进行约束几何优化。该文件是适配计算模型。C13 的完整取向采用正文图39所述的综合模型，正文图38另保留独立题谱归属的波浪键。

每幅 NOE 图仅显示该组讨论涉及的碳上氢；甲基以 CH3 表示。红色虚线弧表示 NOE，蓝色骨架路径用于定位，图34的红色实线弧表示邻位耦合。
'''
with (OUT/'使用说明.txt').open('x',encoding='utf-8') as f:f.write(readme)

# Reuse the tested typesetting rules, including keeping each contact discussion with its figure.
writer=(ROOT/'谱图文本提取'/'save_noe_groups_v020.py').read_text(encoding='utf-8')
start=writer.index("writer=(ROOT/'谱图文本提取'/'save_noe_groups_v019.py')")
end=writer.index("exec(compile(converter,'typeset_v020','exec'))",start)
setup=writer[start:end].replace('v020','v021')
exec(compile(setup,'converter_setup_v021','exec'))
for source,target in [
    ('解谱作业_NOE分组图解稿_v021.pdf','解谱作业_化学线式与CIF适配稿_v021.pdf'),
    ('解谱作业_NOE分组图解图文包_v021.zip','解谱作业_化学线式与CIF适配图文包_v021.zip')]:
    assert source in converter,source
    converter=converter.replace(source,target)
converter=converter.replace("title='乌头属生物碱的谱图解析 NOE分组图解稿'", "title='乌头属生物碱的谱图解析 化学线式与CIF适配稿'")
needle="    for p in sorted((OUT/'矢量原图').glob('*.svg')):z.write(p,'矢量原图/'+p.name)"
assert needle in converter
converter=converter.replace(needle,needle+"\n    for p in sorted((OUT/'ChemDraw原稿').glob('*.cdxml')):z.write(p,'ChemDraw原稿/'+p.name)\n    for p in sorted((OUT/'适配模型').iterdir()):z.write(p,'适配模型/'+p.name)\n    z.write(OUT/'使用说明.txt','使用说明.txt')")
exec(compile(converter,'typeset_v021','exec'))

assert before=={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in PREVIOUS.rglob('*') if p.is_file()}
assert word_hash==hashlib.sha256(source_word.read_bytes()).hexdigest()
record={'version':'v021','previous_version':'v020','previous_files_unchanged':True,
    'all_original_final_numerical_assignments_preserved':True,'source_word_unchanged':True,
    'replaced_figures':replaced,'figures':39,'tables':7,
    'SVG_figures':len(list((OUT/'矢量原图').glob('*.svg'))),
    'native_CDXML_figures':len(list((OUT/'ChemDraw原稿').glob('*.cdxml'))),
    'adapted_model_formula':'C24H35NO5','previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
private=ROOT/'谱图文本提取'/'内部复核记录'/'v021';private.mkdir()
audit='''# v021 内部复核

本次集中改造结构图及对应图注。原题谱、数值归属、平面连接和立体证据层次保留。

提供的 ja7b07706_si_007.cif 属于 endo-108，C24H33NO5，并非本题目标物。含碳氮六环2-core为19个原子，拓扑与本题核心同构。两种映射中选择共同桥头方向全部匹配的一种，移植核心后用 MMFF 软约束优化外围取代基，最终 C24H35NO5，完整立体 SMILES 与原稿的计算模型一致。原CIF采用P-1空间群，不能作为本题绝对构型的实验依据。晶体氢使用约束位置，模型氢距离也不是独立NOE测量。

14幅PNG/SVG采用规则的二维化学线式布局。平面组装图22及编号图23不提前标出取代基立体键。立体节分图仅显示讨论氢。11幅CDXML已解析核对重原子连接、分子式及已声明立体键；所有已声明构型均匹配本题完整模型。原生格式尚未通过实际ChemDraw界面显示核验，原因是桌面控制连接初始化失败。

原生文件图37将H17作为化学线式图注显示，C17仍保留终端CH2价态，避免解析器把显式与隐式的两个等价氢误作烯烃E/Z取代基。

C11保留约9.8 Hz邻位主裂分与空间邻域的联合归属。C13独立题谱取向仍未定；图38波浪键、图39完整优先模型分开。模型适配未增加独立实验约束。
'''
with (private/'CIF适配与化学线式图核验_v021.md').open('x',encoding='utf-8') as f:f.write(audit)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8').replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v021'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_化学线式与CIF适配稿_v021.pdf')
exec(compile(render,'render_v021','exec'))
print('Saved v021 separately and rendered every page for inspection.')
