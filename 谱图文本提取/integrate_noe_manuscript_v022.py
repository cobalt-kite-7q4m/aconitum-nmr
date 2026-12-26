from pathlib import Path
import sys,json,re,hashlib,shutil,ast
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,FancyArrowPatch
from matplotlib.colors import to_rgb
import matplotlib.patheffects as pe
from matplotlib import font_manager
OLD=ROOT/'解谱作业_正推稿'/'v021';OUT=OLD.parent/'v022';ATLAS=OLD.parent/'NOE立体配图_v011'
assert not OUT.exists(),'Keep all earlier manuscript versions'
before={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
OUT.mkdir()
for name in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:(OUT/name).mkdir()
old=next(OLD.glob('*.md')).read_text(encoding='utf-8');text=old
payload=json.loads((ATLAS/'NOE视角与配图设置_v011.json').read_text(encoding='utf-8'))
model=json.loads((ATLAS/'模型基准.json').read_text(encoding='utf-8'))
atoms=model['atoms'];bonds=model['bonds'];lookup={a['label']:i for i,a in enumerate(atoms)};heavy=[i for i,a in enumerate(atoms) if a['element']!='H'];xyz=np.array([a['xyz'] for a in atoms])
BLUE='#226d99';GOLD='#c29228';DARKGOLD='#906b13';RED='#ba3a4f';INK='#263847'
base_radius={'C':.095,'N':.105,'O':.115,'H':.075};palette={'C':'#667787','N':'#3182b6','O':'#d5666e','H':GOLD}
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':['Microsoft YaHei','Arial'],'svg.fonttype':'path','pdf.fonttype':42,'axes.unicode_minus':False})
tree=ast.parse((DATA/'build_noe_atlas_v011.py').read_text(encoding='utf-8'))
function=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='draw_model')
exec(compile(ast.Module(body=[function],type_ignores=[]),'approved_3D_renderer','exec'))
number_map={n:n if n<=25 else n+1 for n in range(1,40)}
cases={c['number']:c for c in payload['cases']}

def paragraph(prefix,new):
    global text
    pattern=r'^'+re.escape(prefix)+r'[^\n]*$';assert len(re.findall(pattern,text,re.M))==1,prefix
    text=re.sub(pattern,lambda m:new,text,flags=re.M)

paragraph('我们把空间联系逐组画开',
 '我们把空间联系逐组画开，并将每组二维线式图与三维球棒图并列。二维图保留蓝色 C–C 路径和 C–H 键，便于从连接关系找到正在比较的两个氢；三维图用金色小球突出该组涉及的氢，并沿用同一条蓝色骨架路径。红色弯曲虚线表示 NOE 联系，邻位耦合则用红色实线弧表示。每组图只显示当前讨论所需的碳上氢，并单独选择观察方向，使有关的氢及其所连的碳清楚展开。各幅三维图采用本节最后讨论的完整相对构型模型，因此不同组联系可以放在同一骨架上比较。')
paragraph('为了看清六环核心的穿插关系',
 '为了把已经建立的平面连接与空间位置对照，我们按完整连接图整理了近似三维模型，将 N-乙基、乙酸酯、三个羟基及末端亚甲基放到对应的位置。模型中的原子连接与前面的骨架组装一致，供下面的空间邻域分析使用。我们先通过结构编号找到各个位置，再从正面和两侧观察六环核心的穿插关系。')
paragraph('图27用蓝色突出',
 '图27左侧沿用原二维图，以 CH3 表示 C18 甲基的整组三氢；右侧将三个甲基氢和 H5 用金色小球单独显示。蓝色 C18–C4–C5 路径定位它们各自所连的碳，红色弯曲虚线对应甲基整组信号与 H5 的 NOE 联系。三维图中三个甲基氢的展开位置帮助我们看清甲基所在的一侧。')
paragraph('图28只突出',
 '图28左侧从 C5–C10–C9 路径定位 H5、H9，右侧将两个氢转到清楚展开的观察方向。蓝色路径保留了它们围绕 C10 的连接关系，金色氢显示对应的空间位置；结合红色虚线所标出的 NOE，H9 随之进入 β 侧参照。')
paragraph('图29以蓝色定位',
 '图29左侧定位 C1、C10、C5，右侧单独显示 H1 和 H5 的空间位置。沿蓝色路径可以从酯化碳 C1 走到桥头 C10，再找到 C5；两个金色氢将对应的空间联系清楚展开，红色弯曲虚线标出它们的 NOE 联系。')
paragraph('图30显示 H1 与 H9',
 '图30左侧给出 H1 与 H9 的定位路径，右侧从另一观察方向显示两个金色氢及其所连的 C1、C9。我们将这条联系与图29、图28及甲基参照共同解释，使 H1、H5、H9 的同侧关系相互印证，完成 C1–OAc 的 α 向归属。')
paragraph('图31用蓝色突出',
 '图31左侧保留 H15、H7 的二维位置，右侧将 C15–C8–C7 路径及两个金色氢放在桥环前方展开。红色虚线表示完整模型对 4.18 与约 2.03 ppm 区域联系的解释。该脂肪氢区同时包含一个 H2，这一归属由区域 NOE 与桥环几何共同支持。')
paragraph('图32显示 C15–C8–C14',
 '图32左侧定位 C15–C8–C14，右侧转到能够看清 H15 与 C14 一侧氢的位置。右侧的 H14 标签对应模型中朝向 H15 的一个氢，两个金色小球将这组邻域清楚展开。约 1.04 ppm 区域与乙基甲基的重叠继续保留在谱学记录中，两组区域联系共同支持 C15–OH 的 β 向。')
paragraph('图34以蓝色突出',
 '图34左侧以蓝色突出 H9–C9–C11–H11，右侧将两个金色氢及 C9–C11 键从便于观察的方向展开。红色实线弧标注约 9.8 Hz 的邻位耦合。前面的 NOE 建立 H9 朝向，一维主裂分再将这一参照传递到 H11，两类证据在同一含氧片段中相互核对。')
paragraph('图36以蓝色定位',
 '图36左侧定位 C11–C9–C10–C20，右侧沿蓝色路径把含氧环和含氮桥联系起来，单独显示 H11、H20 的空间位置。红色虚线展开完整模型对含氧合并区 NOE 的配对解释；原谱区域相关见图35，C11 的联合归属同时使用图34中的耦合线索。')
paragraph('再看末端双键一侧',
 '再看末端双键一侧。C13–C12–C16=C17 给出了含氧 CH 到烯基的位置关系。在采用的完整相对模型中，H13 取 β 向，并与一个末端烯氢形成相邻的空间区域，对应 C13–OH 取 α 向。我们将这一配对单独展开，用它对照约 4.00 ppm 合并氢区与烯氢区的联系；C13 的独立题谱取向仍在最终谱学归属图中保留未定。')
paragraph('图37以蓝色定位',
 '图37左侧给出 C13–C12–C16=C17 定位路径，右侧将 H13 和模型中的一个 H17 用金色小球显示。三维图中的蓝色路径保留了含氧 CH 到末端双键的连接，红色虚线展开这组模型配对。题谱给出的是约 4.00 ppm 合并氢区对烯氢的 NOE，图中的 H17 标签用于定位所展示的一个末端烯氢。')
paragraph('我们继续将含氧氢的峰形',
 '我们继续将含氧氢的峰形与空间模型对照。HSQC 把约 4.00 ppm 区域联系到两个近邻含氧碳，NOESY 将这一区域接到 H20 和末端烯氢的空间邻域。由于 H11、H13 在该区域重叠，两个具体配对由整组空间关系展开解释，C13 的独立取向保留未定。最终两幅结构图分别表示当前题谱支持的相对归属，以及采用 13α–OH 的完整相对模型。')
text=text.replace('含氧合并区对末端烯氢的联系与完整空间模型，并与文献中的相同空间判据核对。','含氧合并区对末端烯氢的联系与完整空间模型。')
paragraph('图39给出采用',
 '图39给出采用 1α–OAc、11β–OH、13α–OH、15β–OH 的完整相对构型模型。图中的 C13 α 向属于所采用的完整模型，图38则保留当前题谱对该位置的独立分辨程度。前面的逐组空间图沿用这一完整模型，便于把不同邻域的联系放在同一骨架中比较。常规非手性核磁保持相对构型层次，绝对构型另需独立依据。')
text=re.sub(r'^［[12]］[^\n]*\n?', '',text,flags=re.M)
text=text.replace('![文献支持的完整相对构型模型]','![采用的完整相对构型模型]')
paragraph('本稿采用 2D_NMR_Problems',
 '本稿采用 2D_NMR_Problems_2026_final_ver.docx 中的题谱和对应 MestReNova 文本导出。谱轴匹配、重叠峰处理、HMBC 一键耦合残留及 NOESY 相位对照结合课堂实录中的整理方法。全部谱区配图均取自题面展示范围内的数据。二维连接图与近似三维模型用于呈现已经建立的连接和相对位置，三维球棒图的显示颜色与谱图相位颜色分别说明。A–X 为本稿采用的碳谱标签，C1–C24 为连接完成后加入的结构编号；s、d、dd、t、m 分别表示单峰、双重峰、双双重峰、三重峰和多重峰，app 表示表观裂分，br 表示宽峰。')
text=text.replace('首先回到题谱。','__THREE_VIEW_FIGURE__\n\n首先回到题谱。',1)

figures=[];source_images={};two_d_hashes={};lines=[]
for line in text.splitlines():
    match=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if not match:
        lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(number_map.get(int(m.group(1)),int(m.group(1)))),line));continue
    source=Path(match.group(2));n=int(re.match(r'图(\d+)_',source.name).group(1));new_number=number_map[n]
    source_images[n]=str(source)
    original_name=source.name.replace('文献支持的完整构型模型','完整相对构型模型')
    shutil.copy2(source,OUT/'原有二维图'/original_name)
    two_d_hashes[str(OUT/'原有二维图'/original_name)]=hashlib.sha256(source.read_bytes()).hexdigest()
    stem=re.sub(r'^图\d+_',f'图{new_number:02d}_',Path(original_name).stem)
    if n in cases:
        case=cases[n];stem+='与三维对照'
        fig=plt.figure(figsize=(7.08,4.55),facecolor='white')
        fig.text(.022,.969,'二维连接图',fontsize=8.5,color='#647b8c');fig.text(.524,.969,'三维空间图',fontsize=8.5,color='#647b8c')
        left=fig.add_axes([.006,.025,.482,.91]);left.imshow(plt.imread(source));left.axis('off')
        right=fig.add_axes([.512,.025,.482,.91]);draw_model(right,xyz,case['rotationMatrix'],case)
        fig.savefig(OUT/'配图'/(stem+'.png'),dpi=320,facecolor='white')
        fig.savefig(OUT/'矢量原图'/(stem+'.svg'),facecolor='white');plt.close(fig)
        alt=match.group(1)+'的二维与三维对照'
    else:
        shutil.copy2(source,OUT/'配图'/(stem+'.png'));alt=match.group(1)
        svg=OLD/'矢量原图'/source.with_suffix('.svg').name
        if svg.exists():shutil.copy2(svg,OUT/'矢量原图'/(stem+'.svg'))
    original_svg=OLD/'矢量原图'/source.with_suffix('.svg').name
    if original_svg.exists():shutil.copy2(original_svg,OUT/'原有二维矢量图'/original_svg.name.replace('文献支持的完整构型模型','完整相对构型模型'))
    destination=OUT/'配图'/(stem+'.png');figures.append(str(destination));lines.append(f'![{alt}]({destination.as_posix()})')

overview_stem='图26_骨架正面与AB视角总览'
shutil.copy2(ATLAS/'三维配图'/'骨架三视角总览_v011.png',OUT/'配图'/(overview_stem+'.png'))
shutil.copy2(ATLAS/'三维配图'/'骨架三视角总览_v011.svg',OUT/'矢量原图'/(overview_stem+'.svg'))
overview='!['+'六环骨架的正面与两个侧向视角'+']('+ (OUT/'配图'/(overview_stem+'.png')).as_posix()+')\n\n图26依次展示骨架正面、视角 A 和视角 B，三幅图均省略碳上氢，原子大小及键杆粗细的显示倍率均为 1.4。正面图为看清穿插关系，对少数键作了展示调整；A、B 保留近似模型的原始几何。下面的逐组 NOE 三维图采用原近似模型，通过整体旋转选择观察方向。'
text='\n'.join(lines).replace('__THREE_VIEW_FIGURE__',overview).rstrip()+'\n'
assert len(re.findall(r'^!\[',text,re.M))==40
assert [int(n) for n in re.findall(r'^图(\d+)',text,re.M)]==list(range(1,41))
assert '文献' not in text and '［1］' not in text and '［2］' not in text
def numerical(t):return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert len(numerical(text))==24 and numerical(old)==numerical(text)
md=OUT/'解谱作业_二维三维融合稿_v022.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
for p in (OLD/'ChemDraw原稿').glob('*.cdxml'):
    n=int(re.match(r'图(\d+)_',p.name).group(1));name=re.sub(r'^图\d+_',f'图{number_map[n]:02d}_',p.name).replace('文献支持的完整构型模型','完整相对构型模型');shutil.copy2(p,OUT/'ChemDraw原稿'/name)
for p in (ATLAS/'各视角CIF').glob('*.cif'):shutil.copy2(p,OUT/'三维模型'/p.name)
with (OUT/'使用说明.txt').open('x',encoding='utf-8') as f:f.write('v022 正文整合版。\n\n保留原有二维图，新增骨架三视角总览，并为八组 NOE 及一组邻位耦合加入三维对照。三维图中的讨论氢用金色表示，定位路径为蓝色，NOE 用红色虚线弧，邻位耦合用红色实线弧。\n\n正文有 PDF 与 Markdown 两种形式。“配图”含正文四十幅图；“原有二维图”和“原有二维矢量图”保留原图。“矢量原图”含各组对照图，“ChemDraw原稿”保留可编辑二维草稿。\n\n“三维模型”含正面、A、B 及各组空间图的十二个 CIF。正面沿用为了观感调整的展示坐标，其余采用原近似模型的整体旋转。模型用于说明连接与相对位置；C13 的独立题谱取向仍在相应结构图中保留未定。\n\n各组二维图保持原样，原题数据、碳氢数及数值归属保持一致。全部旧版本保留。\n')
record={'version':'v022','previous':'v021','figures':40,'pairedNOEFigures':8,'pairedCouplingFigures':1,'newOverview':26,'figureNumberMap':number_map,'numericalAssignmentsUnchanged':True,'original2DImageHashes':two_d_hashes,'previousVersionHashes':before,'sourcesFor3D':str(ATLAS),'unresolvedC13Kept':True}
with (OUT/'版本记录_v022.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
private=DATA/'内部复核记录'/'v022';private.mkdir()
with (private/'图文整合及模型来源_v022.md').open('x',encoding='utf-8') as f:
    f.write('# v022 内部复核\n\n本次将已验收的 NOE 立体配图整合到 v021 正文。原二维图的像素文件和可编辑稿保留，右侧三维图只将原近似模型刚性旋转。正面总览使用用户保存的手动展示坐标，正文图注明确其几何经过展示调整。原题数值和二十四个碳氢归属逐项一致。\n\n计算模型的实际来源与前版本一致：已知答案参与内部复核，图式参考和核心适配涉及已授权参考材料；本次新增图片不增加独立实验约束。正文按用户既有排版要求移除具体论文引用，来源记录继续在内部保存。没有将这一呈现变化改写为独立晶体实验，也没有把 C13 的完整模型取向宣称为题谱独立确证。\n\n近似三维模型包括由 JACS 2017 endo-108 的六环核心对应、取代基调整和约束优化得到的几何，化合物原 CIF 并不是题目样品的晶体结构。用户正面显示的部分键经过拉长，逐组 NOE 图使用未手动编辑的近似模型。图28等甲基关系是整组氢信号；H14、H17 仅为被显示的模型氢位置，H11/H20 及 H13/H17 的配对保留合并氢区的解释含义。\n\n原稿中的参考核对段落存档如下，以保存模型来源：\n\n')
    f.write('\n\n'.join(line for line in old.splitlines() if '文献' in line or line.startswith('［'))+'\n')
assert before=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest for p,digest in two_d_hashes.items())
print(json.dumps({'version':'v022','figures':40,'paired':9,'old2DUnchanged':True,'oldVersionPreserved':True},ensure_ascii=True))
