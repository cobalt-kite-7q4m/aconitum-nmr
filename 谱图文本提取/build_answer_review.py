from pathlib import Path
from collections import Counter
import csv, json, zipfile
import pypdfium2 as pdfium
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'谱图文本提取'/'答案核对'
PAPER=ROOT/'参考SI'/'2026来自乌头摆根部的两种新二萜类生物碱.pdf'
SI=ROOT/'参考SI'/'来自乌头摆根部的两种新二萜类生物碱SI（找到了）.docx'

# Extract the published structure of compound 2, without redrawing its connectivity or stereochemistry.
pdf=pdfium.PdfDocument(str(PAPER))
page=pdf[3]
bitmap=page.render(scale=3.0)
full=bitmap.to_pil()
w,h=full.size
full.crop((int(w*.405),int(h*.058),int(w*.617),int(h*.217))).save(OUT/'Pendulumine_H_论文结构.png')
bitmap.close();page.close();pdf.close()

# Values below are transcribed from the visible Table 1, compound 2 column (PDF page 2).
# They are literature assignments, not newly fitted measurements from the task spectrum.
carbon_rows=[
 ('C1',75.3,'CH','H1','5.27（dd，J=10.8、6.7 Hz，1H）'),
 ('C2',26.3,'CH2','H2a / H2b','2.45（m，1H）；2.01（m，1H）'),
 ('C3',38.2,'CH2','H3a / H3b','1.57（ddd，J=13.4、4.9、2.6 Hz，1H）；1.33（dd，J=5.2、1.7 Hz，1H）'),
 ('C4',34.1,'C','—','不带氢'),
 ('C5',51.0,'CH','H5','1.44（d，J=7.7 Hz，1H）'),
 ('C6',23.5,'CH2','H6a / H6b','2.17（dd，J=8.6、4.7 Hz，1H）；1.36（m，1H）'),
 ('C7',44.3,'CH','H7','2.03（d，J=5.3 Hz，1H）'),
 ('C8',51.5,'C','—','不带氢'),
 ('C9',44.8,'CH','H9','1.65（d，J=9.8 Hz，1H）'),
 ('C10',50.2,'C','—','不带氢'),
 ('C11',67.9,'CH','H11','4.01（d，J=8.8 Hz，1H）'),
 ('C12',44.2,'CH','H12','2.90（dd，J=8.8、3.7 Hz，1H）'),
 ('C13',69.0,'CH','H13','3.98（d，J=5.3 Hz，1H）'),
 ('C14',31.8,'CH2','H14a / H14b','1.89（d，J=12.5 Hz，1H）；1.03（m，1H）'),
 ('C15',76.7,'CH','H15','4.18（d，J=7.3 Hz，1H）'),
 ('C16',154.0,'C','—','不带氢，双键取代端'),
 ('C17',112.7,'CH2','两个 H17','5.31（s，1H）；5.13（s，1H）'),
 ('C18',25.9,'CH3','H3-18','0.72（s，3H）'),
 ('C19',57.3,'CH2','H19a / H19b','2.48（m，1H）；2.22（dd，J=11.3、2.4 Hz，1H）'),
 ('C20',66.5,'CH','H20','3.37（s，1H）'),
 ('C21',50.9,'CH2','H21a / H21b','2.57（m，1H）；2.40（m，1H）'),
 ('C22',13.7,'CH3','H3-22','1.05（t，J=7.1 Hz，3H）'),
 ('1-OAc 羰基',171.6,'C','—','不带氢'),
 ('1-OAc 甲基',22.1,'CH3','乙酰甲基','2.05（s，3H）'),
]
counts=Counter(r[2] for r in carbon_rows)
assert counts=={'CH3':3,'CH2':7,'CH':9,'C':5}
assert len(carbon_rows)==24
carbon_h=sum({'CH3':3,'CH2':2,'CH':1,'C':0}[r[2]] for r in carbon_rows)
assert carbon_h==32
with (OUT/'Pendulumine_H_完整碳氢归属表.tsv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter='\t')
    writer.writerow(['文献碳编号','文献δC_ppm','结构碳类型','氢编号','文献δH_裂分_J_氢数','来源与限制'])
    for r in carbon_rows:
        writer.writerow([*r,'原文Table 1的Compound 2列；文献归属，不是重新测定的J；C17的112.7与正文/原谱约112不一致' if r[0]=='C17' else '原文Table 1的Compound 2列；文献归属，不是本次重新测定的J'])
(OUT/'Pendulumine_H_完整碳氢归属表.json').write_text(json.dumps({'source':'Table 1, compound 2, PDF page 2','carbon_rows':[dict(zip(['carbon','C_ppm_reported','type','H_labels','H_notation_reported'],r)) for r in carbon_rows],'carbon_type_counts':dict(counts),'carbon_bound_H':32,'OH_H_from_published_structure':3,'total_H':35,'independently_resolved_35H_integral':False},ensure_ascii=False,indent=2),encoding='utf-8')

# Verify that the byte-identical SI image is captioned as the IR spectrum of compound 2.
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
with zipfile.ZipFile(SI) as z:
    rels={r.attrib['Id']:r.attrib['Target'] for r in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
    body=list(ET.fromstring(z.read('word/document.xml')).find('w:body',ns))
    contexts=[]
    for i,item in enumerate(body):
        for blip in item.findall('.//a:blip',ns):
            target=rels.get(blip.attrib.get('{'+ns['r']+'}embed',''),'')
            if target.endswith('image10.png'):
                context=[''.join(t.text or '' for t in child.findall('.//w:t',ns)) for child in body[max(0,i-1):i+3]]
                contexts.append({'media':target,'adjacent_paragraph_text':context})
    assert any('IR spectrum of compound 2' in ' '.join(c['adjacent_paragraph_text']) for c in contexts)
(OUT/'一致IR图的SI标题核对.json').write_text(json.dumps(contexts,ensure_ascii=False,indent=2),encoding='utf-8')

lines=['| 碳编号 | 文献 δC | 类型 | 文献氢标注 |','|---|---:|---|---|']
for c,cs,t,hl,hn in carbon_rows: lines.append(f'| {c} | {cs:g} | {t} | {hl}：{hn} |')
table='\n'.join(lines)
structure=(OUT/'Pendulumine_H_论文结构.png').as_posix()
paper_link=PAPER.as_posix()
si_link=SI.as_posix()
history=(ROOT/'新建文件夹'/'乌头生物碱_C24H35NO5_检索与解谱记录.md').as_posix()

report=f'''# Pendulumine H：结合正确答案后的氢数与归属解析

**题目对应 Yang 等人在 Fitoterapia 2026, 190, 107152 报道的 Compound 2，正式名称为 Pendulumine H，属于 denudatine 型 C₂₀ 二萜生物碱。** 本文把已经找到的答案与之前从原生谱独立核验的积分对应起来。现在可以闭合结构上的 35H 氢数账；这不等于已经把所有重叠区的实验面积独立拆完。

## 1．答案为什么成立

完整讨论的最后阶段找到了直接来源，而不是停在早期 napelline/turpelline 的类比。此次重新从两个 Word 中取出原图核查：原题 IR 的图像与答案 SI 的 Figure S10（Compound 2 的 IR）**逐字节一致**，SHA-256 同为 `0e0064924d179fc5ded2d98e8213e84e57ebbc7bde2e5f971630842c74461a7a`。核查对象是 IR 原图；其他 NMR 图没有声称具有相同文件哈希。

主文第 3 页的 2.3.2 节明确给出名称 Pendulumine H；第 2 页 Table 1 提供 Compound 2 的完整碳氢归属，第 4 页 Figure 1 给出结构，第 5 页正文解释 COSY、HMBC、NOESY。分子式、主要化学位移和官能团与题目相符。

![原论文 Figure 1 中的 Compound 2：Pendulumine H]({structure})

这张图直接摘自论文，保留原有连接与立体表示。先前“1-O-acetyl-12-epi-turpelline”“乙酰化 Pendulumine I”或 N-oxide 的说法属于检索过程中的候选，不能作为此题的最终名称。**同篇 Compound 3 才是 Pendulumine I；它与 Compound 2 的骨架类别不同。**

## 2．35 个氢怎样数出来

| 碳类型 | 碳的个数 | 每个碳带几个氢 | 氢数 |
|---|---:|---:|---:|
| CH₃，甲基 | 3 | 3 | 9 |
| CH₂，亚甲基 | 7 | 2 | 14 |
| CH，次甲基 | 9 | 1 | 9 |
| 不带氢的碳，包括羰基等 | 5 | 0 | 0 |
| **碳上氢合计** | **24 个碳** | | **32H** |
| 三个 OH 的氢 | | | **3H** |
| **全分子** | | | **35H** |

即 **3×3 + 7×2 + 9×1 + 3 = 35**。

结构有一个 N-乙基叔胺，不含 N–H。五个氧分配为 C1 上乙酸酯的两个氧，以及 C11、C13、C15 上三个 OH 的氧；它不是 N-oxide。此结论来自已经确定的文献结构，不能说仅凭一次模糊 DEPT 计数就排除了所有可能的 N-oxide 异构体。

三个 OH 在结构上贡献 3H，但它们的信号可受交换、含水和实验条件影响。当前不把三个 OH 分别强行配到某三条宽峰，也不把 2.76 的面积直接写成某个特定 OH 的 1H。

## 3．完整的“位置（裂分，氢数）”答案表

**以下数值和 J 是作者在 Table 1 中报告的归属，测定条件为 CDCl₃、¹H 400 MHz。它们不是本次把全部重叠峰重新拟合后独立测得的参数。** 原图不能充分分辨的地方，现在有直接答案可作编号解释；来源仍需分清。

{table}

CH₂ 行中的两项各为 1H，整行合计 2H。不要因为同一行是 CH₂，就把两项各写成 2H。三组甲基分别是 H₃-18、N-乙基末端 H₃-22、乙酰甲基，各为 3H。表中碳上的氢总和为 32H；OH 没有填写未核实的化学位移和裂分。

## 4．这如何更新之前的积分分析

| 之前的问题 | 正确答案提供的解释 | 仍需保留的实验边界 |
|---|---|---|
| 5.3 ppm 附近两个 1H 重叠 | 5.31 是 C17 上的一个烯氢；5.27 是 H1，C1 上带 OAc | 这两个不同信号所在区面积约 1.99，不能合写成单一 2H 基团。 |
| 5.13 的 1H 参照 | C17 上另一个烯氢，与 5.31 同属一个 CH₂ | 参照 1.000 是归一化定义；结构归属支持以一个氢作参照。 |
| 约 4.00 是不是两个氢 | 文献分别给 H11：4.01（d，1H）；H13：3.98（d，1H） | 原题 HSQC 在这里未清楚分开，区域面积约 1.85；结构支持 2H，不把独立积分说成已经精确达到 2。 |
| 2.90 原先保守写 m | 作者归为 H12：2.90（dd，1H），J=8.8、3.7 Hz | 原生曲线有 dd 的线索；详细 dd/J 现在注明采用文献值。 |
| 3.37 为什么单峰只有 1H | H20，是含氮桥环境中的 CH | 它不是甲基；约 66.5 ppm 的碳不需要因此再安排一个氧。 |
| 2.05 的甲基是否 3H | C1 上乙酸酯的 –COCH₃，文献报告 s、3H | 全部 2.00–2.13 区域还含 H2、H7 等主信号和乙酸，不能把总面积 5.24 全分给甲基。 |
| 1.05 附近约 4H 的来源 | N-乙基末端 H₃-22 为 3H；H14b 约 1.03 为 1H | 3+1 现在有明确结构归属；原先拆峰的独立面积仍不稳定。 |
| 50–51 ppm 正负峰挤在一起 | C5 为 CH，C21 为 CH₂；附近还有无氢碳 C8/C10 | 文献使类型与编号清楚；原题低分辨 HSQC 仍不能凭一个坐标唯一区分这几个碳。 |
| 2.17 与丙酮重叠 | Table 1 中 H6a 也报告在 2.17，1H | 原题同处标了丙酮，不能把整段面积都算给 H6a；定位需要二维相关与答案表。 |

所以，之前逐信号较稳妥核验的 **9H 是部分结果，不是对全分子总氢数的判断**。现在有答案，能给全部带氢碳安排理论氢数及文献标注，但仍不把文献归属冒充为每条峰的独立定量验证。

## 5．怎样读作者的解谱思路

**先找片段。** 末端 C=CH₂、骨架甲基、N-乙基和乙酸酯能解释碳数分配：20 个骨架碳，加乙基的 2 个碳，再加乙酰基的 2 个碳，共 24 个碳。

**再用 COSY 连局部氢链。** 作者报告 H1–H2–H3、H5–H6–H7、H9–H11–H12–H13–H14 三组片段。这些编号是最终结构上的位置，不是由某个化学位移单独猜出来的。

**用 HMBC 放取代基。** H1（5.27）与乙酸酯羰基（171.6）相关，定位 C1-OAc；H13 与 C11、C16 的相关，以及 H11 与 C9、C16、C20 的相关，帮助确认含氧片段的连接。结合碳氢类型，三个 OH 位于 C11、C13、C15。

**最后看 NOESY 的相对立体关系。** 作者据 H1/H9/H5、H15/H7/H14、H11/H20、H13/H17 等相关提出相对构型。此处引用的是作者解释；没有声称我们又从原题每个重叠交叉峰独立重建了全部立体关系。该论文的单晶实验针对 Compound 3，不能挪给 Compound 2 作自身单晶证据。

## 6．原文里有几处不一致，读答案时要避开

1. **正文把 5.27 写成 H17b，但 Table 1 把 5.27 归为 H1，把两个 H17 写为 5.31、5.13。** 题目 HSQC 支持后者：5.27/约 5.28 对应约 75 ppm 的碳；5.31、5.13 对应同一个约 112 ppm 的碳。因此不沿用正文这处烯氢标注。
2. 正文将 0.72 甲基的碳写为 35.8，而 Table 1 为 25.9；题目数值碳谱与 HSQC 支持约 25.9，采用表格这一项。
3. 正文乙酰甲基为 2.08/C22.7，Table 1 为 2.05/C22.1；题目一维主峰约 2.052，支持使用表格的 2.05。
4. C17 在 Table 1 印为 112.7，正文约为 112.0；题目原生一维碳峰约 111.95、HSQC 约 111.98。完整抄录表保留文献的 112.7，但进行原谱匹配时按约 112 ppm 处理，不把这项差异藏起来。

这些局部差异不改变 IR 来源匹配、Pendulumine H 的身份，以及结构的 32 个碳上氢加 3 个 OH 的计数。答案表有用，仍应与原始谱相互核对。

## 7．文件与出处

- [原始论文：Table 1、Figure 1 与结构解析]({paper_link})
- [答案 SI：Compound 2 的原始谱图]({si_link})
- [完整检索与讨论记录：最后阶段已找到 Compound 2]({history})
- 本目录的 Pendulumine_H_完整碳氢归属表.tsv/json：24 个碳及全部 32 个碳上氢的文献归属。
- 原题与答案SI图像逐字节比对.json：IR 原图相同文件内容的核查记录。
- 一致IR图的SI标题核对.json：核查该图在 SI 中确属 Compound 2，而不是别的化合物。

原先的积分和基线敏感性分析继续保留作为独立核验记录。本篇是有正确答案资料后的更新，不覆盖原作者的讨论、论文、SI 或题目 Word。
'''
REPORT=OUT/'Pendulumine_H_答案版氢数解析.md'
REPORT.write_text(report,encoding='utf-8')

# Keep the previous report's provenance while steering its reader to the answer-based update.
previous=ROOT/'谱图文本提取'/'综合个数分析'/'氢数与裂分综合解析.md'
old=previous.read_text(encoding='utf-8')
notice=f'> **新资料更新：** 已核对本地正确答案，目标物为 Pendulumine H（Compound 2）。完整文献归属和 35H 结构计数见 [答案版解析]({REPORT.as_posix()})。下文保留当时仅使用题目谱图的独立核验过程，其中候选与未定项请结合答案版阅读。\n\n'
if not old.startswith('> **新资料更新：**'):
    previous.write_text(notice+old,encoding='utf-8')

print(json.dumps({'report':str(REPORT),'counts':dict(counts),'carbon_H':carbon_h,'OH_H':3,'total_H':35,'SI_IR_caption_check':contexts,'literature_C_H_rows':len(carbon_rows)},ensure_ascii=False,indent=2))
