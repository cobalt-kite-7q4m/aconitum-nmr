from pathlib import Path
import re,json,shutil,hashlib
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿';PREVIOUS=BASE/'v018';OUT=BASE/'v019'
assert not OUT.exists()
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in PREVIOUS.rglob('*') if p.is_file()}
old=(PREVIOUS/'解谱作业_立体核验与作图优化稿_v018.md').read_text(encoding='utf-8')
NEW=ROOT/'谱图文本提取'/'分组空间配图_v019d'/'配图'
start=old.index('## 第六部分');end=old.index('## 第七部分',start)
section='''## 第六部分 将空间相关放回完整骨架，说明取代基朝向

平面结构完成后，各个碳的连接、乙酸酯的位置、含氮桥及三个羟基的位置已经落实。接下来，我们将 NOESY 中的氢区换成相应结构编号，比较它们在刚性骨架上的空间邻域。NOESY 给出氢之间的空间接近，取代基的朝向则由这些联系在骨架中的位置解释。后文采用同一套 α、β 参照，谱图的红、蓝颜色继续表示相关峰的相位。

我们把空间联系逐组画开，使每幅图都能直接找到相关的两个氢。空间图采用本节最后讨论的完整相对构型模型；灰色骨架保留整体位置，彩色 C–C 路径和 C–H 键突出当前讨论的氢。紫红色弯曲虚线单独表示 NOE 联系，已有共价键则保持实线。我们还转动模型，按实际前后深度处理键的交叉，并将氢标签与原子之间加上引线。这样，从桥环连接到具体氢的空间位置，可以在每组分析中分别核对。

![空间骨架的两个观察方向](@NEW@/图50_空间骨架的两个观察方向.png)

图50先给出同一模型的两个视角。交叉处后方的键留出遮挡间隔，前方的键连续通过；较深和较浅的灰色辅助显示前后层次。蓝色为氮，红色为氧。图上的上下位置随视角转动，α、β 仍沿用下文以 C18 甲基一侧建立的参照。

首先回到题谱。约 5.27 ppm 的 H1 峰组与约 1.45、1.65 ppm 区域相关，4.18 ppm 的 H15 则与约 2.03、1.04 ppm 区域相关。我们先保留这两组实际观察，再把每一条联系分别放回已建立的骨架。

![H1和H15周围的题谱空间相关](@OLD@/图25_H1与H15的NOESY.png)

图25保留两组原谱 NOESY 邻域：左侧为 H1 峰组对 H5、H9 区域的联系，右侧为 H15 对两个脂肪氢区的联系。下面的结构分图逐条解释这些观察，并保留重叠区的共同信号。

同侧参照从 C18 甲基开始。U 对应约 0.72 ppm 的三氢单峰，这组甲基氢与 K 对应的 H5 有 NOESY 联系。沿已经确定的 C18–C4–C5 片段定位后，两组氢落在骨架的同一侧。我们以 C18 甲基所在的一侧作为 β 侧，随之将 H5 纳入 β 侧的空间邻域。

![C18甲基与H5的空间参照](@NEW@/图51_C18甲基与H5的空间参照.png)

图51用青绿色突出 C18–C4–C5 及相应氢。C18 的三个氢一起表示甲基信号，弯曲虚线连接其中朝向 H5 的示意氢与 H5，表达整组甲基氢的 NOE 联系。

这个参照随后沿 H5 与 H9 的空间联系延伸。K、N 分别对应约 1.45、1.65 ppm 的氢，两组氢之间的 NOESY 将 H9 接入刚才建立的同侧邻域。在结构中，C5、C9 分别连到 C10；将 C5–C10–C9 这一定位路径标出后，可以直接看到它们围绕同一桥头的分布。

![H5与H9的同侧空间联系](@NEW@/图52_H5与H9的同侧联系.png)

图52只突出 H5、H9 及 C5–C10–C9。实线表示已有骨架路径，紫红色弯曲虚线表示两组氢之间的空间联系，H9 由此加入 β 侧参照。

再看酯化 CH 上的 H1。约 5.27 ppm 的峰组与 H5 所在区相关，我们将 C1–C10–C5 放回同一模型，这条联系把 H1 接到 H5 所在的一侧。约 5.3 ppm 中烯氢与 H1 的重叠仍按前面 HSQC 的碳氢对应处理，这里采用 H1 峰组在脂肪氢区形成的整组联系。

![H1与H5的空间联系](@NEW@/图53_H1与H5的空间联系.png)

图53以青绿色定位 C1、C10、C5，并单独显示 H1 与 H5。H1 所在的酯化碳和 H5 所在的桥环位置，都可沿这条骨架路径找到。

H1 峰组同时与 H9 区域相关。我们将第二条联系单独展开，C1–C10–C9 给出了对应位置。H1–H5 与 H1–H9 两条联系相互配合，使 H1、H5、H9 共同进入以 C18 甲基为参照的 β 侧邻域。因此，H1 采用 β 向，与它连接在同一个 C1 上的 OAc 采用相反的 α 向。

![H1与H9的空间联系](@NEW@/图54_H1与H9的空间联系.png)

图54显示 H1 与 H9 的第二条同侧联系。我们将它与图53、图52及甲基参照共同解释，完成 C1–OAc 的 α 向归属。

接着转到 H15。D 对应 4.18 ppm 的氢，这一位置与约 2.03 ppm 区域有 NOESY 联系。O 对应的 H7 落在这一脂肪氢区，结构中的 C15–C8–C7 则将两者联系到同一桥头附近。将 H15 和 H7 单独显示后，它们在桥环一侧的邻近关系清楚呈现；原谱这一坐标还包含一个 H2，因此这里沿用区域相关与桥环几何的联合归属。

![H15与H7的空间联系](@NEW@/图55_H15与H7的空间联系.png)

图55用蓝色突出 C15–C8–C7 和 H15、H7。虚线展示完整模型对 4.18 与约 2.03 ppm 区域联系的解释，图下注明该区域的 H2 重叠。

H15 对约 1.04 ppm 的另一条联系提供了邻域的补充。S 对应 C14 的两个氢，其中较高场的一个落在这一位置。我们沿 C15–C8–C14 找到 C14，并把该 CH2 中朝向 H15 的氢单独显示。约 1.04–1.05 ppm 还叠加乙基甲基，这条联系仍与上一条区域 NOE、刚性桥环几何共同使用。两条联系共同支持 H15 归为 α 向，因此 C15–OH 归为 β 向。

![H15与C14一侧氢的空间联系](@NEW@/图56_H15与H14的空间联系.png)

图56显示 C15–C8–C14 和朝向 H15 的一个 H14。这里的 H14 标签用于图中定位；谱学记录保留约 1.04 ppm 区域与乙基甲基的重叠，并由两组区域联系联合支持 C15–OH 的 β 向。

接着，我们把一维谱的主裂分重新放回含氧氢链。H9 所在的约 1.65 ppm 区域有两组清楚的主峰，位置约为 1.6617、1.6373 ppm，间距约 0.0244 ppm。在约 400 MHz 的测定条件下，这个间距对应约 9.8 Hz。C9 的三个碳邻位是 C8、C10、C11，其中前两个是不带氢的桥头，C11 则带一个氢。因此，这组较大的主裂分首先指向 H9–H11 的邻位耦合。

H12 所在的约 2.90 ppm 区域也有四组主峰。按表观 dd 整理，主裂分约为 8.6 Hz 和 3.2 Hz，与 H12 同时邻接两个含氧 CH 的连接相呼应。这两级裂分提供了耦合大小的比较；两组含氧氢本身仍然重叠，具体耦合与位点的配对继续放在完整含氧片段中判断。这里采用主峰间距作近似比较，归属表仍按整组复杂峰形记录。

![两组较孤立CH提供的主裂分信息](@OLD@/图26_相邻CH的主裂分.png)

图26左侧给出 H9 的两组主峰及约 9.8 Hz 的间距，右侧给出 H12 的四组主峰。主峰间距采用题谱数值直接计算；H12 的两级裂分按表观 dd 近似整理。

H9 已由 H1、H5 和 C18 甲基的空间邻域归到 β 侧。较大的 H9–H11 邻位耦合支持两者在刚性含氧环中呈反式关系，因此将 H11 归为 α 向、C11–OH 归为 β 向。我们将 C9–C11 及它们各自的氢单独画出，这一取向关系也与后面含氧区对 H20 的空间联系相呼应。

![H9与H11的邻位耦合及相对位置](@NEW@/图57_H9与H11的邻位耦合.png)

图57以紫色突出 H9–C9–C11–H11，并标明约 9.8 Hz 的邻位耦合。这里的弧线标注 J；前面的 NOE 建立 H9 朝向，一维主裂分再将这一参照传递到 H11。

最后处理两个含氧氢的合并区。F、G 所在的约 4.00 ppm 区域包含 H13、H11，两组碳氢对应和前面的含氧链已经把 OH 的位置分别落实到 C13、C11。NOESY 给出这一合并区对 H20、H17 的空间联系，将含氧片段接入含氮桥与末端双键的空间邻域。

![含氧合并区与两处空间参照的联系](@OLD@/图27_含氧氢空间相关与构型.png)

图27保留实际观察到的区域联系：H20、H17 分别与含 H11、H13 的合并氢区相关。下面两幅空间图将完整模型中的配对分别展开，便于检查每个氢所在的位置。

先看 H20 一侧。C11–C9–C10–C20 将含氧环与含氮桥放在同一骨架路径中，模型中的 H11 朝向 H20，解释约 4.00 与 3.37 ppm 的区域联系。这个安排与刚才由 H9–H11 邻位耦合得到的 H11 α 向一致，因此 C11–OH 的 β 向由邻位耦合、H9 的已定朝向和空间邻域共同支持。

![H11与H20在完整模型中的配对](@NEW@/图58_H11与H20的模型配对.png)

图58以橙色定位 C11–C9–C10–C20，并将 H11、H20 单独显示。虚线表示完整模型对含氧合并区 NOE 的配对解释；原谱区域相关见图27，C11 的联合归属同时使用图57中的耦合线索。

再看末端双键一侧。C13–C12–C16=C17 给出了含氧 CH 到烯基的位置关系。在完整模型中，H13 采用 β 向并靠近一个末端烯氢，对应 C13–OH 为 α 向。我们将这一配对单独画开，并与文献［1］采用的 H13/烯氢空间判据核对，将 13α–OH 记录为完整相对构型模型的优先归属。

![H13与末端烯氢在完整模型中的配对](@NEW@/图59_H13与烯氢的模型配对.png)

图59以橙色定位 C13–C12–C16=C17，显示完整模型中 H13 与一个 H17 的相邻位置。题谱给出的是约 4.00 ppm 合并氢区对烯氢的 NOE，图中单个氢的配对采用完整模型解释。

我们继续将含氧氢的峰形与空间模型对照。HSQC 支持两个近邻含氧碳的共同信号，NOESY 的双组分恢复仍依赖峰形假设；某些构象中的 H11 也能接近烯氢。因此，区域 NOE 由整组空间关系解释，C13 的独立取向保留未定。完整模型采用的 13α–OH 与文献空间判据一致，最终图将这一综合归属与原谱独立分辨程度分别表示。

| 取代位置 | 主要谱学判据 | 本稿的相对取向归属 |
|---|---|---|
| C1–OAc | H1 与 H5、H9 的 NOESY 邻域，并由 C18 甲基一侧统一参照。 | α 向。 |
| C11–OH | H9 约 9.8 Hz 的主裂分、H9 的 β 向参照，以及含氧合并区对 H20 的空间联系。 | β 向，采用联合归属。 |
| C13–OH | 含氧合并区对末端烯氢的联系与完整空间模型，并与文献中的相同空间判据核对。 | α 向为优先模型；原谱独立取向未定。 |
| C15–OH | H15 对约 2.03、1.04 ppm 区域的 NOESY，并结合桥环几何。 | β 向，采用联合归属。 |

![完整平面连接与本题当前的相对构型归属](@OLD@/图29_最终结构与当前相对归属.png)

图29将 C1–OAc 标为 α 向，C11–OH、C15–OH 标为 β 向；C13–OH 的独立取向仍以波浪键表示。细虚线表示位于后侧的桥键，交叉处的断开用于区分彼此跨越的键。

![文献支持的完整相对构型模型](@OLD@/图30_文献支持的完整构型模型.png)

图30给出采用 1α–OAc、11β–OH、13α–OH、15β–OH 的完整相对构型模型。C13 的 α 向为整组空间联系与文献判据支持的综合归属，与图29中的独立题谱表示相互对应。常规非手性核磁保持相对构型层次，绝对构型另需独立依据。

'''
text=old[:start]+section.replace('@NEW@',NEW.as_posix()).replace('@OLD@',(PREVIOUS/'配图').as_posix())+old[end:]
matches=list(re.finditer(r'^!\[([^\]]*)\]\(([^)]+)\)',text,re.M));assert len(matches)==39
mapping={int(re.match(r'图(\d+)_',Path(m.group(2)).name).group(1)):i for i,m in enumerate(matches,1)}
assert len(mapping)==39
OUT.mkdir();(OUT/'配图').mkdir();(OUT/'矢量原图').mkdir()
lines=[]
for line in text.splitlines():
    match=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if match:
        p=Path(match.group(2));n=int(re.match(r'图(\d+)_',p.name).group(1))
        name=re.sub(r'^图\d+_',f'图{mapping[n]:02d}_',p.name);dest=OUT/'配图'/name
        shutil.copy2(p,dest);lines.append(f'![{match.group(1)}]({dest.as_posix()})')
        svg=p.with_suffix('.svg') if p.with_suffix('.svg').exists() else PREVIOUS/'矢量原图'/p.with_suffix('.svg').name
        if svg.exists():shutil.copy2(svg,OUT/'矢量原图'/Path(name).with_suffix('.svg'))
    else:
        lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(mapping.get(int(m.group(1)),int(m.group(1)))),line))
text='\n'.join(lines)+'\n'
md=OUT/'解谱作业_NOE分组图解稿_v019.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
writer=(ROOT/'谱图文本提取'/'save_stereo_delivery_v018.py').read_text(encoding='utf-8')
start=writer.index("writer = (ROOT / '谱图文本提取' / 'save_stereo_delivery_v017.py')")
end=writer.index("exec(compile(converter, 'typeset_v018', 'exec'))",start)
setup=writer[start:end].replace('v018','v019')
setup=setup.replace('解谱作业_立体核验与作图优化稿_v019.pdf','解谱作业_NOE分组图解稿_v019.pdf').replace('解谱作业_立体核验与作图优化图文包_v019.zip','解谱作业_NOE分组图解图文包_v019.zip')
exec(compile(setup,'converter_setup_v019','exec'))
converter=converter.replace('range(1,31)','range(1,40)').replace('len(image_refs)==30','len(image_refs)==39')
converter=converter.replace("title='乌头属生物碱的谱图解析 立体核验与作图优化稿'","title='乌头属生物碱的谱图解析 NOE分组图解稿'")
exec(compile(converter,'typeset_v019','exec'))
assert before=={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in PREVIOUS.rglob('*') if p.is_file()}
def nums(t):return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert nums(old)==nums(text)
record={'version':'v019','previous_version':'v018','previous_files_unchanged':True,'original_final_numerical_assignments_unchanged':True,'figures':39,'tables':7,'editable_SVG_figures':len(list((OUT/'矢量原图').glob('*.svg'))),'changes':['Replaced the combined spatial NOE model by eight separate NOE-contact diagrams, one scalar-coupling diagram and one two-view orientation figure.','Highlighted the C-C positioning route and corresponding C-H bonds in every contact diagram.','Compared projected crossing depths to interrupt the rear bond and preserve the front bond.','Expanded the stereochemical narrative to explain every figure while retaining regional overlap and full-model qualifications.'],'old_to_new_figure_numbers':mapping,'previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
private=ROOT/'谱图文本提取'/'内部复核记录'/'v019';private.mkdir()
review=(private.parent/'v018'/'立体核验及作图说明_v018.md').read_text(encoding='utf-8').replace('# v018 内部复核：','# v019 内部复核：',1)
review+='\n\nv019 将空间图拆为八幅 NOE 配对图、一幅邻位耦合图和一幅双视角总览。所有空间图使用原有同一计算构型，只作刚性旋转与投影，没有加入新的实验归属。彩色 C–C 路径均已与正推连接图核对。H15 的两处联系继续按重叠区与桥环几何联合解释，H11/H20 和 H13/H17 继续明确为合并 NOE 区域在模型中的配对，C13 独立取向仍未定。\n'
with (private/'立体图分组及证据边界_v019.md').open('x',encoding='utf-8') as f:f.write(review)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8').replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v019'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_NOE分组图解稿_v019.pdf')
exec(compile(render,'render_v019','exec'))
print('v019 saved separately; 39 figures await final page inspection.')
