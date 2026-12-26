from pathlib import Path
import re,json,hashlib,shutil
ROOT=Path(__file__).resolve().parent.parent;BASE=ROOT/'解谱作业_正推稿';PREVIOUS=BASE/'v014';OUT=BASE/'v015'
assert not OUT.exists()
oldfiles=sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in oldfiles}
old=(PREVIOUS/'解谱作业_评议加固定稿_v014.md').read_text(encoding='utf-8');text=old
NEW=ROOT/'谱图文本提取'/'期刊式配图_v015b'/'配图'
def replace_once(a,b):
    global text
    assert text.count(a)==1,(a[:60],text.count(a))
    text=text.replace(a,b,1)

start=text.index('最后检查 C11、C13 的两个含氧氢。')
end=text.index('## 第七部分',start)
section='''接着，我们把一维谱的主裂分重新放回含氧氢链。H9 所在的约 1.65 ppm 区域有两组清楚的主峰，位置约为 1.6617、1.6373 ppm，间距约 0.0244 ppm。在约 400 MHz 的测定条件下，这个间距对应约 9.8 Hz。C9 的三个碳邻位是 C8、C10、C11，其中前两个是不带氢的桥头，C11 则带一个氢。因此，这组较大的主裂分首先指向 H9–H11 的邻位耦合。

H9 已经由 H1、H5 和 C18 甲基构成的空间邻域归到 β 侧。在刚性含氧环中，较大的 H9–H11 邻位耦合支持两者接近反式反平面的关系，将 H11 安排到 α 侧、C11–OH 安排到 β 侧。这个安排同时解释合并含氧氢区与 H20 的空间联系。C11 的取向由邻位耦合、已建立的 H9 朝向和空间邻域联合归属，证据也由此从合并 NOE 区域延伸到了另一组较孤立的氢。

H12 所在的约 2.90 ppm 区域也有四组主峰。按表观 dd 整理，主裂分约为 8.6 Hz 和 3.2 Hz，与 H12 同时邻接两个含氧 CH 的连接相呼应。这两级裂分提供了耦合大小的比较；两组含氧氢本身仍然重叠，具体耦合与位点的配对继续放在完整含氧片段中判断。这里采用主峰间距作近似比较，归属表仍按整组复杂峰形记录。

![两组较孤立CH提供的主裂分信息](@NEW@/图40_相邻CH的主裂分.png)

图40左侧给出 H9 的两组主峰及约 9.8 Hz 的间距，右侧给出 H12 的四组主峰。主峰间距采用题谱数值直接计算；H12 的两级裂分按表观 dd 近似整理。

最后处理 C13 的朝向。F、G 所在的约 4.00 ppm 区域仍包含 H13、H11，两组碳氢对应和前面的含氧链已经把 OH 的位置分别落实到 C13、C11。NOESY 给出这一合并区对 H20、H17 的空间联系，将含氧片段接入含氮桥与末端双键的空间邻域。

![含氧合并区与两处空间参照的联系](@OLD@/图26_含氧氢空间相关与构型.png)

图26保留实际观察到的区域联系：H20、H17 分别与含 H11、H13 的合并氢区相关。C11 的方向结合上面的邻位耦合归属，C13 的方向继续接受完整空间模型的检查。

我们进一步比较了这两组含氧氢的峰形，并将不同 OH 取向放入同一连接图建立空间模型。HSQC 支持两个近邻含氧碳的共同信号，但改变合理的峰形假设后，NOESY 中两组氢的分配仍会变化。空间模型也显示，末端烯氢在某些构象中能够接近 H11。因此，合并区对烯氢的一条联系需要由整组空间关系解释，C13 的朝向在独立题谱归属中继续保留未定。

在完整模型中，H11 采用 α 向并靠近 H20，H13 采用 β 向并靠近末端烯氢，分别对应 C11–OH 为 β 向、C13–OH 为 α 向。这一安排与文献［1］使用的两组空间判据一致，也能将本题的区域 NOE 放回同一刚性结构中解释。我们因此将 13α–OH 作为完整相对构型模型的优先归属，并把它与原谱独立分辨程度分别表示。

![含氧片段在空间模型中的相对位置](@NEW@/图42_含氧片段的空间构型模型.png)

图42展示按完整连接构建的计算空间模型。灰色为碳、蓝色为氮、红色为氧；橙色虚线表示模型对两条区域 NOE 的解释，箭头所指的单个氢是模型中的配对。原谱给出的合并区相关见图26。

| 取代位置 | 主要谱学判据 | 本稿的相对取向归属 |
|---|---|---|
| C1–OAc | H1 与 H5、H9 的 NOESY 邻域，并由 C18 甲基一侧统一参照。 | α 向。 |
| C11–OH | H9 约 9.8 Hz 的主裂分、H9 的 β 向参照，以及含氧合并区对 H20 的空间联系。 | β 向，采用联合归属。 |
| C13–OH | 含氧合并区对末端烯氢的联系与完整空间模型，并与文献中的相同空间判据核对。 | α 向为优先模型；原谱独立取向未定。 |
| C15–OH | H15 对约 2.03、1.04 ppm 区域的 NOESY，并结合桥环几何。 | β 向，采用联合归属。 |

![完整平面连接与本题当前的相对构型归属](@NEW@/图27_最终结构与当前相对归属.png)

图27将 C1–OAc 标为 α 向，C11–OH、C15–OH 标为 β 向；C13–OH 的独立取向仍以波浪键表示。细虚线表示位于后侧的桥键，交叉处的断开用于区分彼此跨越的键。

![文献支持的完整相对构型模型](@NEW@/图41_文献支持的完整构型模型.png)

图41给出采用 1α–OAc、11β–OH、13α–OH、15β–OH 的完整相对构型模型。C13 的 α 向为整组空间联系与文献判据支持的综合归属，与图27中的独立题谱表示相互对应。常规非手性核磁保持相对构型层次，绝对构型另需独立依据。

'''
text=text[:start]+section+text[end:]
replace_once('表中 F、G 与 C13、C11 的配对采用含氧链及完整连接的整组归属，M、J 与 C10、C8 的配对采用桥头峰区分布与邻接关系的联合归属。C11、C13 的 OH 用波浪键表示取向未定，C1、C15 的相对朝向沿用第六部分的分析。三个交换性 OH 氢只计入总氢数，各自的氢位移暂不列出。同一 CH2 的 a、b 仅用于区分两个氢。',
'表中 F、G 与 C13、C11 的配对采用含氧链及完整连接的整组归属，M、J 与 C10、C8 的配对采用桥头峰区分布与邻接关系的联合归属。C11–OH 的 β 向结合主裂分与空间邻域归属，C13–OH 的独立取向保留未定，其 α 向另在完整模型中表示。三个交换性 OH 氢只计入总氢数，各自的氢位移暂不列出。同一 CH2 的 a、b 仅用于区分两个氢。')
replace_once('| C11（G） | 67.86 | CH | 约 4.00（m，1H，与 H13 重叠） | 连 OH；取向未定。 |','| C11（G） | 67.86 | CH | 约 4.00（m，1H，与 H13 重叠） | 连 β 向 OH，联合归属。 |')
replace_once('| C13（F） | 69.03 | CH | 约 4.00（m，1H，与 H11 重叠） | 连 OH；取向未定。 |','| C13（F） | 69.03 | CH | 约 4.00（m，1H，与 H11 重叠） | 连 OH；α 向为综合模型。 |')
replace_once('在这一平面结构上，NOESY 的空间邻域支持 C1–OAc 为 α 向，并结合桥环几何将 C15–OH 归为 β 向。C11、C13 的羟基位置已确定，各自取向以波浪键保留。最终图将完整平面连接与本题获得的相对构型信息同时表达，归属表中的氢数、碳位移和取代位置与之逐项对应。',
'在这一平面结构上，NOESY 的空间邻域支持 C1–OAc 为 α 向，C15–OH 为 β 向；H9 的主裂分与含氧氢区的空间联系进一步支持 C11–OH 为 β 向。C13–OH 的 α 向作为完整模型的综合归属记录，独立题谱表示仍保留波浪键。最终两幅结构图分别表达当前谱学归属与完整相对构型模型，归属表中的氢数、碳位移和取代位置与它们逐项对应。')
replace_once('## 数据来源与记号说明','## 数据来源、构型核对与记号说明')
text=text.rstrip()+'''\n\n［1］L. Yang 等，Two new diterpenoid alkaloids from the roots of Aconitum pendulum，Fitoterapia 190（2026），107152，DOI：10.1016/j.fitote.2026.107152。用于已完成平面连接后的空间判据、完整构型模型与图式布局核对。\n'''
text=text.replace('@OLD@',(PREVIOUS/'配图').as_posix()).replace('@NEW@',NEW.as_posix())
matches=list(re.finditer(r'^!\[([^\]]*)\]\(([^)]+)\)',text,re.M));assert len(matches)==30,len(matches)
mapping={}
for i,m in enumerate(matches,1):
    n=int(re.match(r'图(\d+)_',Path(m.group(2)).name).group(1));assert n not in mapping;mapping[n]=i
OUT.mkdir();(OUT/'配图').mkdir();(OUT/'矢量原图').mkdir()
lines=[]
for line in text.splitlines():
    m=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if m:
        p=Path(m.group(2));n=int(re.match(r'图(\d+)_',p.name).group(1))
        if n in [22,23]:p=NEW/p.name
        assert p.exists(),p
        name=re.sub(r'^图\d+_',f'图{mapping[n]:02d}_',p.name);dest=OUT/'配图'/name
        shutil.copy2(p,dest);lines.append(f'![{m.group(1)}]({dest.as_posix()})')
        if p.with_suffix('.svg').exists():shutil.copy2(p.with_suffix('.svg'),OUT/'矢量原图'/Path(name).with_suffix('.svg'))
    else:lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(mapping.get(int(m.group(1)),int(m.group(1)))),line))
text='\n'.join(lines)+'\n';md=OUT/'解谱作业_立体核验与作图优化稿_v015.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
writer=(ROOT/'谱图文本提取'/'polish_referee_v014.py').read_text(encoding='utf-8')
begin=writer.index("writer=(ROOT/'谱图文本提取'/'save_referee_revision_v013.py')")
end=writer.index("exec(compile(converter,'typeset_v014','exec'))",begin)
setup=writer[begin:end].replace("/'v014'","/'v015'").replace('解谱作业_评议加固定稿_v014.pdf','解谱作业_立体核验与作图优化稿_v015.pdf').replace('解谱作业_评议加固定稿图文包_v014.zip','解谱作业_立体核验与作图优化图文包_v015.zip')
setup=setup.replace("title='乌头属生物碱的谱图解析 评议加固定稿'","title='乌头属生物碱的谱图解析 立体核验与作图优化稿'")
exec(compile(setup,'converter_setup_v015','exec'))
converter=converter.replace('range(1,28)','range(1,31)').replace('len(image_refs)==27','len(image_refs)==30').replace('table_count==6','table_count==7')
converter=converter.replace("elif rows[0][0]=='核对项目':","elif rows[0][0]=='取代位置':\n            widths=[72,287,WIDTH-359]\n        elif rows[0][0]=='核对项目':")
converter=converter.replace("    for p in image_refs:z.write(p,'配图/'+p.name)","    for p in image_refs:z.write(p,'配图/'+p.name)\n    for p in sorted((OUT/'矢量原图').glob('*.svg')):z.write(p,'矢量原图/'+p.name)")
exec(compile(converter,'typeset_v015','exec'))
def numerical_rows(t):return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert numerical_rows(old)==numerical_rows(text)
assert before=={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in oldfiles}
record={'version':'v015','previous_version':'v014','previous_files_unchanged':True,'all_original_numerical_assignments_preserved':True,'figures':30,'tables':7,'editable_SVG_figures':6,'changes':['Added the measured H9 main-peak separation (~9.8 Hz) as an independent scalar-coupling clue, supporting a joint C11-beta-OH assignment.','Kept C13 individually unresolved in the evidence-limited drawing and provided a separate literature-supported alpha-OH full model.','Redrew the chemical diagrams with shorter proportions, crossing gaps, smaller labels and consistent wedges.','Added a computed spatial model and editable SVG figures.','Reviewed HSQC/NOESY line-shape sensitivity and both compatible bridgehead cores privately; no claim of a unique independent C13 determination.'],'previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8').replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v015'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_立体核验与作图优化稿_v015.pdf')
exec(compile(render,'render_v015','exec'))
print('v014 preserved; v015 and SVG originals ready for final visual review.')
