from pathlib import Path
import hashlib,json,re,shutil

ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿'
V1=BASE/'v001'
V2=BASE/'v002'
assert not V2.exists(),'This version already exists. Create a new version number instead of overwriting.'

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
originals=[BASE/'解谱作业第一部分和第二部分.md',BASE/'解谱作业第一部分和第二部分.pdf',BASE/'解谱作业前两部分_图文稿.zip',*sorted((BASE/'配图').glob('图*.png'))]
before={str(p.relative_to(BASE)):digest(p) for p in originals}
assert not V1.exists(),'Snapshot exists; do not overwrite it.'
V1.mkdir();(V1/'配图').mkdir()
for p in originals:
    dest=V1/p.relative_to(BASE)
    shutil.copy2(p,dest)
    assert digest(dest)==before[str(p.relative_to(BASE))]
(V1/'版本记录.json').write_text(json.dumps({'version':'v001','source_files_sha256':before,'note':'Preserved original draft and its figures without edits.'},ensure_ascii=False,indent=2),encoding='utf-8')

V2.mkdir();shutil.copytree(BASE/'配图',V2/'配图')
old=(BASE/'解谱作业第一部分和第二部分.md').read_text(encoding='utf-8')
revisions={
'题目中的未知物来自': '题目中的未知物来自乌头属植物，分子式为 C24H35NO5。分析从分子式、碳类型和碳氢对应关系开始，再逐步把相关信号组合成结构片段。这样，后续提出的骨架和取代位置都有可以追溯的谱学依据。本节先整理题目中的信息，随后推导末端亚甲基、乙酸酯和乙基等局部结构。',
'题目说明，从某种': '题目说明，从某种乌头属植物中分离得到一个生物碱，高分辨电喷雾质谱给出的分子式为 C24H35NO5，并提供了 IR、1H NMR、13C NMR、DEPT-135、HSQC、COSY、HMBC 和 NOESY。显著杂质已经标在谱图中，因此可以先将这些已知背景信号与样品的主要信号分别记录，再寻找主化合物内部一致的相关关系。',
'由分子式可以先计算': '由分子式可以先计算不饱和度。对于通常价态的中性含氮有机物，DBE = (2C + 2 + N − H)/2，因此本题的 DBE = (2×24 + 2 + 1 − 35)/2 = 8。这个结果限定了环和不饱和键的总数，具体怎样分配，要与后面的羰基、烯碳及骨架连接一起判断。分子式中的一个氮和五个氧则限定了杂原子的总量，它们的连接方式将随含杂原子片段的识别而逐步明确。',
'IR 中较值得关注': 'IR 中较值得关注的吸收位于约 3415、2930、1715、1669、1465、1375、1255、1077、1037 和 899 cm⁻¹。3415 cm⁻¹ 附近的吸收提示 O–H 或 N–H，具体类别及数量需要结合后面的碳氢归属和元素数目判断。1715 cm⁻¹ 附近的吸收支持羰基；1669 和 899 cm⁻¹ 附近的吸收可以为不饱和片段提供辅助线索。1255、1077 和 1037 cm⁻¹ 附近的吸收与含氧结构相容。IR 在这里提供官能团线索，核磁中的直接碳氢对应和长程相关则负责进一步说明它们怎样连接。',
'图1保留了': '图1为题目中的 IR 原图。羰基区和高波数区的吸收为后面的核磁分析提供了两组值得重点核对的官能团线索。',
'1H 谱中已经标出': '1H 谱中已标出的背景信号包括约 7.26 ppm 的 CHCl3、2.17 ppm 的丙酮、2.10 ppm 的乙酸、1.76 ppm 的水，以及约 1.25 ppm 的油和其他杂质。TMS 和另外几个标为杂质的高场信号也单独记录。13C 图中标出了约 77 ppm 的溶剂信号、29.83 ppm 的油和其他杂质。约 77 ppm 的强溶剂信号旁边还有样品碳峰，这一带需要借助 DEPT 和 HSQC 逐个区分。其余较弱信号先作为待归属项保留，再根据它们是否参与一致的相关网络决定归属。',
'题目内嵌的处理后': '题目内嵌的处理后数值谱可以用来放大这些细节。13C 图面显示到约 180 ppm，而数值谱实际覆盖至约 218.45 ppm。补查 180–218 ppm 区域后，该区主要表现为背景起伏。后续判断羰基类型时，可以将这一观察、实际覆盖范围和主要碳信号清单一起考虑。这样，讨论依据的是已核查的谱图范围及碳数，而不是图面截取方式本身。',
'图2把': '图2把 1H、13C 和 DEPT-135 放在一起比较，并补画了 180–218 ppm 的碳谱。碳谱总览采用适合观察样品峰的纵轴范围，溶剂强峰的完整高度超出了这个范围。',
'为了便于记录': '为了便于记录，下面按化学位移从高到低将主要碳信号暂记为 A 至 X。这些字母是谱峰标签，后续在骨架明确时再与结构编号对应。表中碳位移取自一维数值谱，氢位移主要采用 HSQC 的近似坐标。不同实验之间存在小幅坐标差，表内的 5.28、4.19 和 3.39 ppm 分别对应一维氢谱中的约 5.27、4.18 和 3.37 ppm。匹配时需要结合峰组位置和相关形状，把不同实验中的同一组信号对应起来。',
'DEPT-135 的负相位': 'DEPT-135 的负相位用于识别 CH2，正相位则需要进一步区分 CH 和 CH3。对于在 DEPT 和 HSQC 中均缺少明确对应的主碳峰，可以先记录为不带氢的候选，并结合碳谱峰、信号质量和其他相关检查。碳的化学位移有助于判断环境，具体碳氢类型仍以这些对应关系为依据。',
'这张表列出的是': '这张表列出了与 C24 条件相容的主要碳信号，微弱信号仍保留在完整的导出谱中。F、G 和 K、L 是下一步需要仔细区分的两组相邻碳：F、G 对应约 4.00 ppm 的合并氢区，K、L 则涉及一个正相位碳与一个负相位碳。碳类型和每个氢的归属可以分步完成；先记录已经辨出的类型，再用其他相关逐步分配重叠的氢信号。',
'约 50–51 ppm 的一维': '约 50–51 ppm 的一维碳谱可以辨出两个相邻主峰，DEPT 的相应区域有一正一负两个信号，支持此区包含一个 CH 或 CH3，以及一个 CH2。HSQC 在碳方向上将它们合并在较宽的坐标范围内，约 2.53、2.41 和 1.45 ppm 的三个氢位置都落在这个范围附近。这一现象说明，碳方向的合并相关中可以包含来自不同碳的氢。比较 DEPT 与碳谱时，还要参考相邻峰群的整体对应，处理两张谱之间的小幅位置差。',
'图3显示': '图3显示，两个相邻碳峰在 DEPT 中具有不同相位，HSQC 的碳坐标则仍然合并。局部碳类型已有可用信息，三个氢的分配可以在此基础上继续研究。',
'氢数判断需要积分': '氢数判断主要依据峰组面积。本次将较孤立的 5.13 ppm 信号归一化为 1.000，其他区间按相同比例比较；它作为一个氢参照的结构依据将在第二部分说明。0.72 ppm 的孤立信号相对面积约为 2.996，3.37 ppm 的信号约为 0.951，分别支持 3H 和 1H。这两个信号都主要表现为一条谱线，面积却相差约三倍，因此裂分外观和氢数需要分别记录。',
'图4比较': '图4比较了两个单峰外观的信号。0.72 ppm 的面积约为 3.37 ppm 的三倍，结合碳氢对应，分别可以解释为 3H 和 1H。',
'全部积分区间的结果': '全部积分区间的结果列在下面。表中保留浮点面积，整数氢数则结合结构证据判断。丙酮、乙酸、水和油会贡献部分区域的面积，密集区还涉及多组主化合物信号，所以这些区域先按总面积记录。当前的常规积分适合支持氢数判断；若要求严格定量，还需要结合各信号的弛豫条件和采集参数。',
'HSQC 的作用是': 'HSQC 把每一组氢与它直接连接的碳对应起来。约 5.31 和 5.13 ppm 的两个信号都指向 C，约 5.28 ppm 的另一组氢则指向 E。这三个位置在一维谱中很接近，通过碳坐标便可以区分它们所属的碳。约 4.00 ppm 的宽相关区同时邻近 F、G 两个碳，先将两者都保留为可能的贡献者，后续再利用 COSY 和 HMBC 分配其氢信号。',
'图5显示': '图5显示了 HSQC 的主要碳氢对应。右侧放大图中约 4.00 ppm 的相关较宽，F、G 两个碳的氢信号仍需结合其他谱进一步区分。',
'COSY、HMBC 和 NOESY': 'COSY、HMBC 和 NOESY 的信息分别记录。COSY 中，约 4.00 ppm 的氢区与约 2.90、1.65 ppm 的氢区有较明显相关，约 1.90 与 1.03 ppm 也存在相关，可以据此建立局部自旋系统。HMBC 中，A 与约 2.06、5.28 ppm 的氢相关，B 与约 5.31、5.13 ppm 的氢相关，适合先用于识别明确的局部片段。NOESY 中可以观察到约 5.31 与 5.13 ppm、约 4.00 与 3.37 ppm 等区域之间的相关；在平面连接及质子归属明确后，再用这些信息讨论相对立体关系。',
'课堂特别提醒': '二维谱的相关点还需要结合信号形状检查。HMBC 中的一键碳氢耦合残留可以在直接对应的位置两侧形成分裂信号。C 对应两个氢，因此约 112 ppm 碳行上的四个横向信号应先与 HSQC 的直接对应比较，检查是否符合这种残留模式。NOESY 中不同相位的点也需要与 COSY 比较，核查可能混入的相干信号。这些检查有助于从二维图中筛出真正适合用于连接和空间归属的相关。',
'图6左侧': '图6左侧的虚线标出 HSQC 中两个氢的大致位置，便于检查 HMBC 同一碳行上的横向分裂信号。右图显示同一局部区域内的不同相位；其意义需要结合脉冲序列和其他谱判断。',
'另一个需要保留的限制': '相关峰的可见性也会受到耦合大小、重叠和等高线阈值的影响。相邻氢的二面角可能使耦合很小，因而“相邻”与“出现清楚的 COSY 点”并非总能一一对应。HMBC 的长程转移同样依赖耦合条件。使用清楚的相关峰建立连接时，还应结合其他证据检查那些较弱或难以分辨的关系。经过这些整理，分子式、主要碳信号、碳类型、氢的直接对应及若干局部相关都已有记录，可以开始推导结构片段。',
'先考虑 B、C': '先考虑 B、C 两个不饱和碳。B 的化学位移约为 153.99 ppm，表现为一个不带氢的不饱和碳候选；C 约为 111.95 ppm，在 DEPT 中为负相位，在 HSQC 中分别关联约 5.31 和 5.13 ppm 的两个氢。因此，C 是一个带两个氢的不饱和碳。两个氢的 HMBC 又指向 B，这组信号共同支持末端亚甲基 >C=CH2：B 为取代端，C 为末端 CH2。IR 中约 1669 和 899 cm⁻¹ 的吸收也与这一片段相容。',
'这项判断是由': '这项判断来自几种互相制约的证据。112 ppm 的碳位移首先提示不饱和碳，DEPT 将其类型限定为 CH2，HSQC 将两个烯氢放到同一个碳上，HMBC 再把这组氢与 B 联系起来。若改用两个烯 CH 的模型，它会与直接碳氢对应冲突；若改用普通饱和 CH2 的模型，又需要同时解释这组碳氢位移及与 B 的相关。末端 C=CH2 能满足这些条件，因此可以作为后续骨架推导中的一个明确片段。',
'图7把': '图7并列展示了两个烯氢的氢谱、HSQC、DEPT 和对 B 的 HMBC。右下图采用约 154 ppm 碳行上的长程相关，与约 112 ppm 碳行上需要核查的一键耦合残留分别处理。',
'同一个 CH2 的两个': '同一个 CH2 的两个氢可以因磁环境不同而出现在不同位置。在本题中，5.31 和 5.13 ppm 分别代表 C 上的一个氢，所以较孤立的 5.13 ppm 信号有依据作为 1H 参照。约 5.27 ppm 的信号直接连接 E，是另一个碳上的氢。5.225–5.435 ppm 区域积分约为 1.993，可以解释为 C 的一个氢与 E 上的一个氢合计约 2H。这样，区域总氢数和每个碳的氢数便有了明确区分。',
'对于裂分，目前': '裂分与氢数分别记录。约 5.27 ppm 的信号可以记作 5.27（app dd，1H），app 表示表观双二重峰。5.31 和 5.13 ppm 的细裂分仍需进一步分辨，先分别记作 5.31（br s，1H）和 5.13（br s，1H），同时保留这一说明。这样的标注直接对应当前可见的峰形和已有的氢数依据；更精确的耦合参数可以在后续分辨充分时补充。',
'接下来考察 A、W': '接下来考察 A、W 和 E 的联系。A 位于 171.61 ppm，IR 在 1715 cm⁻¹ 附近也有羰基吸收，两项信息相互支持。W 位于 22.06 ppm，在 HSQC 中关联约 2.06 ppm 的氢，一维对应约 2.05 ppm 的单峰。这个碳氢位移组合符合乙酰甲基环境，并且该氢与 A 有明显 HMBC 相关。因此，可以先把 A、W 联系成 CH3–C(=O)– 片段。',
'仅凭“2 ppm': '2 ppm 附近还包含原题标出的乙酸，主峰与杂质需要分别对应。约 2.05 ppm 的主峰有自己的碳氢相关，并与 A 羰基发生长程相关；它与约 2.10 ppm 的乙酸信号位置也不同。2.00–2.13 ppm 整段面积约为 5.237，记录的是这一带多个信号的总面积。乙酰甲基按结构为 3H，其独立净面积仍需进一步分离，所以这里采用结构片段与相关证据来识别它。',
'更能确定酰化连接端': 'E 为酰化连接端提供了进一步证据。它的碳位移约为 75.26 ppm，对应氢约为 5.27 ppm，符合明显下移的含氧 CH。这个氢也与 A 羰基有 HMBC 相关。含氧 CH 经氧连接羰基，可以形成 H–C–O–C(=O) 的长程耦合路径。把这一关系与 A、W 的乙酰片段合在一起，便得到 CH–O–C(=O)–CH3，即连在含氧次甲基上的乙酸酯。',
'图8左侧': '图8左侧区分了约 2.05 ppm 的主峰与乙酸，中间和右侧分别显示约 2.06、5.28 ppm 的氢与 A 的相关。两个 HMBC 小图按各自的局部信号显示，等高线用于展示相关形状，氢数仍以积分和结构归属判断。',
'这一步的推进在于': '这一步将三个分散的信号组组合成了可以嵌入骨架的乙酸酯片段。A 限定羰基环境，W 及其相关支持乙酰甲基，E 的碳氢位移和对 A 的相关说明酰化连接端。三组信息同时约束同一个连接方式，乙酸酯因而比单独的位移类比有更充分的依据。当前将连接端暂记为 E，后续再根据完整骨架定位，并核对氧、氮的数目及价态。',
'最后考虑 X': '最后考虑 X 对应的高场信号。X 的碳位移约为 13.66 ppm，氢信号约为 1.05 ppm，呈三重峰外观。它与 U 所对应的 0.72 ppm 单峰有不同的耦合表现，更符合与 CH2 耦合的末端甲基。COSY 在约 1.05 与 2.4–2.6 ppm 的氢区之间出现一组明显相关，约 51 ppm 碳区则有两组较低场氢的 HSQC 相关，并具有 CH2 的 DEPT 表现。这些信息共同支持 CH3–CH2 这一乙基片段。',
'这里不能把整个': '2.4–2.6 ppm 区域仍包含其他氢。HSQC 在这一带显示约 57 ppm 的 I 碳相关，以及约 51 ppm 的碳相关；后者还与正相位碳、约 1.45 ppm 的氢一起落在较宽的合并范围内。因此，乙基的识别依靠三重峰、COSY、CH2 类型和 HSQC 的联合判断，各个重叠氢的最终分配则继续在后面的连接网络中核对。',
'图9显示': '图9显示，1.05 ppm 附近同时涉及约 14 和 32 ppm 的两个碳。下方 COSY 提供乙基自旋系统的证据，HSQC 则帮助区分 2.4–2.6 ppm 区域中来自不同碳的氢。',
'约 1.05 ppm 的区域': '约 1.05 ppm 的区域还与 S 上约 1.04 ppm 的氢重叠。S 是 CH2，另一组氢出现在约 1.90 ppm，两者之间存在 COSY 相关。因此，0.985–1.135 ppm 整区面积约 4.163，可以由一个甲基的 3H 加 S 上一个氢的 1H 来解释。这个分配同时满足碳类型、直接碳氢对应和区域面积；两部分各自的准确面积还需要独立拆分。记录时可以分别列出甲基和 CH2 氢，并注明重叠。',
'乙基的 CH2 碳位于': '乙基的 CH2 碳位于约 51 ppm，氢位于约 2.4–2.6 ppm，符合杂原子邻近的脂肪 CH2 环境。结合分子式中的氮、生物碱来源，以及它更接近胺类 N–CH2 的碳氢位移，可以优先归为 N–CH2–CH3。乙基自旋系统先限定了两个碳的连接，含氮环境的判断再说明其连接端。后续还要检查这一 CH2 与其余含氮碳的相关，并核对氮的价态，从而进一步确定氮的具体形式。',
'U 对应的 0.72': 'U 对应的 0.72 ppm 单峰单独记录。它的相对面积约为 3.00，HSQC 指向约 25.88 ppm 的碳，DEPT 为正相位，支持一个有别于乙基末端和乙酰甲基的 CH3。它周围的 HMBC 将在后续帮助确定甲基与骨架的连接，当前先保留这个甲基及其对应碳。',
'图10只画出': '图10汇总了目前得到的局部结构。末端亚甲基和乙酸酯有多项相互制约的证据，乙基具有明确的自旋系统支持，其含氮连接端则在后续完整结构中继续核对。',
'到这里，分析已经': '经过前两部分，谱图中的峰位和相关点已经组成了几组可用于构造结构的局部单元。末端 C=CH2 和乙酸酯羰基各贡献一个不饱和度，乙酸酯占用两个氧，乙基和乙酰基合计包含四个碳。下一步将把这些片段与二十四个碳、一个氮、五个氧和 DBE = 8 一起核对，再由碳氢类型、剩余不饱和度及片段连接逐步确定骨架和环数。',
}
blocks=old.split('\n\n');used=[];new_blocks=[]
for block in blocks:
    hit=[prefix for prefix in revisions if block.startswith(prefix)]
    assert len(hit)<=1,hit
    if hit:new_blocks.append(revisions[hit[0]]);used.append(hit[0])
    else:new_blocks.append(block)
assert set(used)==set(revisions),(set(revisions)-set(used))
new='\n\n'.join(new_blocks)
new=new.replace((BASE/'配图').as_posix()+'/',(V2/'配图').as_posix()+'/')
name='解谱作业第一部分和第二部分_v002.md'
with (V2/name).open('x',encoding='utf-8') as f:f.write(new)

# Reuse the verified typesetting code, redirecting every output to the new version.
converter=(ROOT/'谱图文本提取'/'build_homework_pdf.py').read_text(encoding='utf-8')
converter=converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v002'")
converter=converter.replace('解谱作业第一部分和第二部分.md',name).replace('解谱作业第一部分和第二部分.pdf','解谱作业第一部分和第二部分_v002.pdf').replace('解谱作业前两部分_图文稿.zip','解谱作业前两部分_图文稿_v002.zip')
converter=converter.replace("shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')",'')
converter=converter.replace("MD.write_text(text,encoding='utf-8')",'')
converter=converter.replace('    return value\n','    value=value.replace("<sub>","<font size=\"8\"><sub>").replace("</sub>","</sub></font>")\n    return value\n')
# Use a plain replacement below to avoid constructing invalid nested Python quotes.
converter=converter.replace('value=value.replace("<sub>","<font size="8"><sub>")','value=value.replace("<sub>","<font size=8><sub>")')
exec(compile(converter,'typeset_v002','exec'))

after={str(p.relative_to(BASE)):digest(p) for p in originals}
assert before==after,'An earlier draft was changed.'
style={'version':'v002','previous_version':'v001','previous_files_unchanged':True,
       'revised_prose_blocks':len(used),'cannot_word_count_before':old.count('不能'),'cannot_word_count_after':new.count('不能'),
       'source':'The chemistry and observation tables are preserved; prose and captions are revised for a natural academic style.',
       'original_hashes':before}
(V2/'版本记录.json').write_text(json.dumps(style,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(style,ensure_ascii=False,indent=2))
