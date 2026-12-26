from pathlib import Path
import hashlib, json, re, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v009'
OUT = BASE / 'v010'
assert not OUT.exists()
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}

figure_file = ROOT / '谱图文本提取' / 'reader_new_figures_v010.py'
exec(compile(figure_file.read_text(encoding='utf-8'),str(figure_file),'exec'),{'__file__':str(figure_file)})
NEW = ROOT / '谱图文本提取' / '读者复核_v010' / '新增配图'
text = (PREVIOUS / '解谱作业_完整正推稿_v009.md').read_text(encoding='utf-8')
text = text.replace((PREVIOUS / '配图').as_posix(), '@OLD@')
sections = (ROOT / '谱图文本提取' / 'reader_sections_v010.md').read_text(encoding='utf-8')
section5,section6 = sections.split('@@SECTION6@@',1)
section5 = section5.replace('@@SECTION5@@','').strip()
section6 = section6.strip()
section5 = section5.replace('H–O 连接','[H]–[O] 连接').replace('B–D','[B]–[D]')
start = text.index('## 第五部分')
end = text.index('## 第七部分')
text = text[:start] + section5 + '\n\n' + section6 + '\n\n' + text[end:]

old_intro = text.split('\n\n')[1]
text = text.replace(old_intro, '题目中的未知物来自乌头属植物，分子式为 C24H35NO5。我们从分子式和一维谱入手，将样品碳氢信号与杂质分开，再把 DEPT、HSQC、积分和二维相关联系到同一组标签下。末端亚甲基、乙酸酯与 N-乙基首先给出局部片段，不饱和度和元素计数随后限定六环体系及三个羟基。我们由 COSY 展开氢链，在通用 C20 二萜骨架中比较桥接方案，再用题谱的长程相关与碳价态逐项核对完整连接，最后在刚性骨架中解释 NOESY 的空间联系。下面按照这一分析历程展开。',1)

method_end = 'COSY 给出了局部氢之间的耦合关系，HMBC 将这些氢与较远的碳联系起来，NOESY 的空间相关则单独记录，供后面的立体分析使用。'
text = text.replace(method_end, method_end + '\n\n整理时，我们把不同实验所回答的问题分别记录。HSQC 将氢与它直接连接的碳配对，COSY 联系相互耦合的氢，HMBC 主要检查沿两根、三根键传递的氢碳联系，NOESY 则记录空间接近的氢区。一条长程相关首先限制一个邻域，进一步的连接由整组相关与各碳能够承担的键数确定。分析中较弱的联系也进入比较，但它们只有与碳氢类型、链端位置和其他相关共同吻合时，才落实到具体连接。后面的骨架选择与价态检查正沿着这一顺序进行。',1)

old = '碳谱最高显示到约 180 ppm。我们按这道解谱题的信息完整性进行分析，即完成结构判断所需的关键谱学信息已在题面中给出。题目还明确标出了乙酸、丙酮和油等杂质，进一步支持这一前提。因此，我们排除了另有酮或醛羰基藏在显示范围之外的结构模型，随后集中分析图中约 171.61 ppm 的样品羰基及其连接。'
new = '碳谱最高显示到约 180 ppm。我们按这道解谱题的信息完整性进行分析，即完成结构判断所需的关键谱学信息已在题面中给出。按题面的杂质标注整理后，样品主碳信号共二十四组，与分子式的二十四个碳相符。题面条件和这份碳清单共同限定了后面的羰基分析：样品羰基对应图中的约 171.61 ppm 信号，我们据此排除额外酮或醛羰基，并追踪这个酰基羰基的连接。'
assert old in text
text = text.replace(old,new,1)

label_end = '我们进一步利用 HSQC 和积分区分后两种类型，并记录每个碳直接连接的氢。'
text = text.replace(label_end,label_end + '\n\nA 至 X 是本稿为二十四组碳信号采用的标签，后面写成 [E]–[T]–[Q] 时，三个字母都代表碳的位置。氮原子在这种连接式中写为“氮”，因此 [H]、[N]、[O] 也各自代表一个碳标签。标准的 C1、C2 等骨架编号在连接图确定后统一加入。碳表中部分官能团和重叠区的完整归属，是经过后续追踪再回填的结果；正文仍按它们实际建立的次序展开。',1)

figure4caption = '图4给出了两个单峰外观信号的面积比较。0.72 ppm 的峰代表三个氢，3.37 ppm 的峰代表一个氢，这一区别直接来自积分与碳氢归属。'
notation = '''我们统一采用“化学位移（裂分，氢数）”记录各组信号。例如，5.27（app dd，1H）中的 5.27 是以 ppm 表示的化学位移，dd 描述两组耦合形成的双二重峰外观，1H 表示整组信号代表一个氢。s、d、t 分别表示单峰、二重峰和三重峰，m 表示多重峰或重叠峰；br 表示峰较宽，app 表示表观裂分。谱线上出现几条细线与这组信号代表几个氢，是两个分别记录的问题。

![氢信号记法中位置、裂分和氢数的区别](@NEW@/图23_氢信号记法的三个含义.png)

图23以本题 5.27 ppm 信号为例，分别解释位置、裂分和氢数。dd 的若干条谱线共同组成同一个 CH 上氢的信号，氢数仍为 1H。'''
text = text.replace(figure4caption,figure4caption+'\n\n'+notation,1)
area_end = '下面的表保留了这些原始面积与相应解释，使后面的分项归属有统一的积分依据。'
text = text.replace(area_end,area_end+'\n\n这些相对面积采用同一个参照比例，但实验读数会受基线、积分边界、峰宽与重叠影响。例如，0.951 与 1.036 都结合相应 CH 类型记为 1H；1.855 结合两组正相位含氧碳和合并 HSQC，记为两组氢合计约 2H。我们保留实际小数，再给出结构支持的整数归属。含乙酸、水、丙酮或油的区域同时保留杂质的面积，所以全表面积的简单相加并不作为样品 35H 的证明。',1)

ethyl_old = '乙基 CH2 的碳位移约为 51 ppm，氢位于约 2.4–2.6 ppm，表现出胺氮邻近的碳氢环境。将这组位移与分子式中的一个氮、生物碱来源合在一起，我们把该片段归为 N–CH2–CH3。乙基内部的连接由 COSY、HSQC 和 DEPT 给出，N-乙基的归属则综合了这些连接信息与含氮环境。这一步将氮纳入了局部片段，后面的骨架分析继续追踪氮与其余碳的连接。'
ethyl_new = '乙基 CH2 的碳位移约为 51 ppm，氢位于约 2.4–2.6 ppm，表现出胺氮邻近的碳氢环境。将这组位移与分子式中的一个氮、生物碱来源合在一起，我们首先把该片段安排为 N–CH2–CH3。乙基内部的连接已经由 COSY、HSQC 和 DEPT 建立；它连接氮这一点，则在第三部分继续用乙基 CH2 与另外两组含氮碳之间的长程联系核对。局部位移提供归属方向，后续跨氮的成组相关将这一安排接回骨架。'
assert ethyl_old in text
text = text.replace(ethyl_old,ethyl_new,1)
six_end = '分析到这里已从官能团识别推进到骨架范围的确定；下一部分将沿着现有的 COSY 和 HMBC 连接，定位二十个骨架碳、其余三个氧及氮的成键位置。'
text = text.replace(six_end,six_end+'\n\n这里的“六环”包括含氮环，表示六个独立的闭合关系；每个环的大小和共享哪些原子，要到完整连接建立后再逐个检查。两个双键分别贡献一个不饱和度，而不饱和度中的其余六项由环承担。这一计数同时保留了环数与环大小的区别。',1)

text = text.replace('下文连接式中，方括号内的字母继续代表碳谱标签，氮原子另写为“氮”；因此，碳标签 H、N、O 与氢、氮、氧元素符号有明确区分。','',1)
hydrogen_end = '氢数和氧数在这里同时闭合：32 个碳上氢加 3 个羟基氢，合计 35H；2 个酯氧加 3 个羟基氧，合计 5O。'
text = text.replace(hydrogen_end,hydrogen_end+'\n\n这个 32H 来自碳键连接的逐项计数，三个 OH 则由氢差额、氧数和叔胺连接共同确定。OH 上的氢会发生交换，峰形和位置还受含水及测定条件影响，所以三个羟基的数目与一维谱中能清楚分出的宽峰数分别记录。积分表中的 2.700–2.845 ppm 宽信号仍按区域保留，当前没有给它指定某一个 OH 的编号。三个 OH 的位置随后由三个含氧 CH 在骨架中的连接确定。',1)
text = text.replace('这一结果还排除了 N-oxide 模型。','在已经确定的碳氢类型和叔胺连接下，这一计数还排除了 N-oxide 模型。',1)

chain_start = text.index('第三段氢链从 N 上约 1.65 ppm 的氢')
chain_end = text.index('![重叠含氧氢在氢链两端的相关]',chain_start)
chain_text = '''第三段集中在约 4.00 ppm 的两个含氧氢周围。这个合并区与 N 上约 1.65 ppm 的氢、P 上约 2.90 ppm 的氢，以及 S 上约 1.90 ppm 的氢区分别有 COSY 联系。S 是 31.78 ppm 的 CH2，另外一个氢位于约 1.04 ppm，两个同碳氢之间也有明显相关。这些观察把含氧合并区与链的 CH 端、中心 CH 和 CH2 端联系起来。

F、G 两组碳均为带一个氢并连接一个 OH 的含氧 CH，各自在饱和骨架中承担两个碳键。我们因此在含氧链框架中安排两个这样的位点：靠 N 一端记为甲，靠 S 一端记为乙，中间由 P 连接，得到 [N]–含氧位点甲–[P]–含氧位点乙–[S]。约 1.65 ppm 一端的相关较明显，约 1.90 ppm 一端的相关较弱，P 的 2.90 ppm 氢则对合并含氧区有明显联系。整段还接受第五部分的桥头连接与双键位置核对。

在这个阶段，我们保留 F、G 作为两个近邻碳的峰位标签，甲、乙表示链上的两个含氧位置。原图给出的是整体相关，两个峰位与两个链上位置的具体配对放入完整骨架中归属。这样，两个 OH 位点及它们在候选氢链中的位置得到记录，而谱峰的重叠程度也在后续分析中持续保留。

'''
text = text[:chain_start]+chain_text+text[chain_end:]
text = text.replace('图13将三段氢链所用的 COSY 区域与碳标签并列展示。[E]–[T]–[Q] 和 [K]–[V]–[O] 分别连接两侧的脂肪碳，[N]–[G]–[P]–[F]–[S] 则构成含氧碳较集中的一段。', '图13将局部连接方案与对应 COSY 并列展示。前两段为 [E]–[T]–[Q] 和 [K]–[V]–[O]；第三段以甲、乙表示两个含氧 CH 在候选链中的位置，F、G 的具体峰位配对在完整骨架中归属。',1)
text = text.replace('三处观察连同 HSQC、HMBC 共同完成了这段氢链的归属。','三处观察连同两个含氧 CH 的类型，为这一含氧链提供整体约束；它们随后进入桥头连接与完整骨架的核对。',1)
text = text.replace('三段氢链一共安排了十一组骨架碳：E、T、Q；K、V、O；N、G、P、F、S。','这三段连接方案一共安排了十一组骨架碳：E、T、Q；K、V、O；N、两组含氧 CH、P、S。',1)

table_end = 'C23、C24 是本稿为乙酸酯羰基与甲基采用的编号。'
text = text.replace(table_end,table_end+'\n\n归属表承接的是完整连接模型。F、G 的两组峰位与 C11、C13 的位置配对，M、J 的近邻季碳与 C10、C8 的配对，都与相应重叠区的整组分析一起记录。表中的 OH 朝向采用第六部分说明的相对构型模型；三个交换性 OH 氢只计入总氢数，未填写各自尚未分辨的氢位移。各 CH2 的 a、b 若用于讨论，只是区分同碳的两个氢，具体朝向仍取决于空间归属。',1)
summary_start = text.index('整个分析由分子式开始，经碳氢整理确定局部片段')
summary_end = text.index('## 参考资料与记号说明',summary_start)
text = text[:summary_start]+'''整个分析由分子式开始，经碳氢整理确定局部片段，再通过元素计数、局部自旋系统和基本骨架比较，将 HMBC 区域相关与碳价态共同落实到完整连接。NOESY 随后在这一骨架中给出空间解释，完整分子式、六条独立环路和二十四个碳的归属又与前面的观察逐项核对。最终结构采用 N-乙基、C1–OAc 和 C11、C13、C15 三个 OH 的 denudatine 型六环框架，相对朝向写为 1α–OAc、11β–OH、13α–OH、15β–OH；重叠含氧区的整体构型配对保留了第六部分所说明的依据层次。

完成上述整理后，我们将结构名称与文件夹中已有的正确讨论结果作最后核对，该完整结构对应 Pendulumine H［2］。名称核对放在连接与谱峰分析之后，本稿的积分、主碳位移与裂分外观均采用题谱整理值。

'''+text[summary_end:]
ref_end = '用于基本骨架的桥接区别、名称和标准编号；本稿的样品位移、积分及相关图均取自题目谱图。'
text = text.replace(ref_end,'用于第五部分的基本骨架比较、桥接区别与标准编号；本稿的样品位移、积分及相关图均取自题目谱图。\n\n［2］文件夹中的既有正确讨论与“Pendulumine H：结合正确答案后的氢数与归属解析”整理材料。用于全文完成后的名称及完整结构复核。',1)

# Resolve all image sources first, then number figures in reading order.
text = text.replace('@OLD@',(PREVIOUS/'配图').as_posix()).replace('@NEW@',NEW.as_posix())
matches=list(re.finditer(r'^!\[([^\]]*)\]\(([^)]+)\)',text,flags=re.M))
assert len(matches)==27,len(matches)
mapping={}
for order,match in enumerate(matches,1):
    original=Path(match.group(2))
    old_number=int(re.match(r'图(\d+)_',original.name).group(1))
    assert old_number not in mapping
    mapping[old_number]=order
OUT.mkdir();(OUT/'配图').mkdir()
lines=[]
for line in text.splitlines():
    match=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if match:
        original=Path(match.group(2))
        old_number=int(re.match(r'图(\d+)_',original.name).group(1))
        if old_number in [13,21]:original=NEW/original.name
        assert original.exists(),original
        name=re.sub(r'^图\d+_',f'图{mapping[old_number]:02d}_',original.name)
        target=OUT/'配图'/name
        assert not target.exists()
        shutil.copy2(original,target)
        lines.append(f'![{match.group(1)}]({target.as_posix()})')
    else:
        lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(mapping.get(int(m.group(1)),int(m.group(1)))),line))
text='\n'.join(lines)+'\n'
assert '@OLD@' not in text and '@NEW@' not in text
with (OUT/'解谱作业_读者复核修订稿_v010.md').open('x',encoding='utf-8') as file:file.write(text)

writer=(ROOT/'谱图文本提取'/'save_homework_v008.py').read_text(encoding='utf-8')
setup=writer[writer.index('converter = (ROOT'):writer.index("exec(compile(converter, 'typeset_v008', 'exec'))")]
setup=setup.replace("/'v008'","/'v010'").replace('解谱作业_完整正推稿_v008.md','解谱作业_读者复核修订稿_v010.md').replace('解谱作业_完整正推稿_v008.pdf','解谱作业_读者复核修订稿_v010.pdf').replace('解谱作业_完整图文稿_v008.zip','解谱作业_读者复核图文稿_v010.zip')
exec(compile(setup,'converter_setup_v010','exec'))
converter=converter.replace("('C24','C<sub>24</sub>'),('C20','C<sub>20</sub>')","('unused_subscript_marker','unused_subscript_marker')")
converter=converter.replace('widths=[64,49,50,198,WIDTH-361]','widths=[74,68,50,188,WIDTH-380]')
converter=converter.replace("elif rows[0][0]=='核对项目':", "elif rows[0][0]=='被检查的碳':\n            widths=[88,253,WIDTH-341]\n        elif rows[0][0]=='核对项目':")
converter=converter.replace("('TOPPADDING',(0,0),(-1,-1),5)","('TOPPADDING',(0,0),(-1,-1),7 if rows[0][0]=='编号与碳标签' else 5)")
converter=converter.replace("('BOTTOMPADDING',(0,0),(-1,-1),5)","('BOTTOMPADDING',(0,0),(-1,-1),7 if rows[0][0]=='编号与碳标签' else 5)")
converter=converter.replace('range(1,23)','range(1,28)').replace('len(image_refs)==22','len(image_refs)==27').replace('table_count==5','table_count==6')
converter=converter.replace("title='乌头属生物碱的谱图解析 完整正推稿'","title='乌头属生物碱的谱图解析 读者复核修订稿'")
exec(compile(converter,'typeset_v010','exec'))

after={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before==after
issues=[
 {'problem':'读者在第一张大表前还不清楚 A-X 与化学元素符号的区别。','revision':'将标签说明前移，并补充位置、裂分、氢数三个记号含义的配图。'},
 {'problem':'积分的小数与整数氢数之间的判断、交换性 OH 的计数还不够清楚。','revision':'说明同一比例的归一化、碳氢类型核对、重叠与杂质面积，并将 OH 数目和宽峰条数分别记录。'},
 {'problem':'部分含氮归属从位移直接跳到结论。','revision':'将 N-乙基的初步安排与后续跨氮成组相关的核对相联系。'},
 {'problem':'第五部分的完整连接省略了候选框架，H 对 V 的单条 HMBC 也没有独自区分氢链两端。','revision':'在合适阶段引入通用基本骨架比较，用环数、两处 CH2、桥头邻域和价态逐项筛选；新增桥键与价态图。'},
 {'problem':'读者看到六环结论，却难以从完整图中辨认六个独立闭合关系。','revision':'新增逐步合并图及六条独立环路图，并以 35-30+1 的邻接计数核对。'},
 {'problem':'4.00 ppm 的区域峰被写成了 H11/H13 各自独立分辨的证明，部分 NOESY 区域还叠加其他氢。','revision':'将集合相关与完整空间模型的配对分开，改画含氧合并区示意，明确 C15、C11、C13 的联合归属层次。'},
 {'problem':'过早的 F/G 标记使读者容易把完整模型的配对当成 COSY 的直接拆峰。','revision':'在含氧链阶段使用位点甲、乙，最终表中再记录 F/G 与骨架位置的模型配对。'},
]
with (OUT/'读者复核与修改记录.json').open('x',encoding='utf-8') as file:
    json.dump({'version':'v010','issues_and_revisions':issues,'figure_number_mapping':mapping,'previous_version':'v009','previous_files_unchanged':True,'previous_version_sha256':before},file,ensure_ascii=False,indent=2)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8')
render=render.replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v010'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_读者复核修订稿_v010.pdf')
exec(compile(render,'render_v010','exec'))
print('Reader revision v010 created; v009 preserved byte-for-byte.')
