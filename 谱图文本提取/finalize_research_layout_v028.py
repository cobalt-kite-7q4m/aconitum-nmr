from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v028'
source=OUT/'解谱作业_论文叙述与环系比较稿_v028.md';text=source.read_text(encoding='utf-8')
intro='为统一后面所有楔线与空间图，我们先选取图示的一种对映体作为分析参照，使 C18 和 H5 采用朝向观察者的实心楔形键。常规非手性核磁保留这一整分子镜像关系，后面的 α、β 归属均在所选参照中讨论相对构型。'
assert text.count(intro)==1;text=text.replace(intro+'\n\n','',1)
prefix='这里采用桥连体系的 [a.b.c] 记号：';assert text.count(prefix)==1;text=text.replace(prefix,intro+'\n\n'+prefix,1)
final=OUT/'解谱作业_论文叙述与环系比较稿_v028_定稿.md'
with final.open('x',encoding='utf-8') as f:f.write(text)
for p in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
from rdkit import Chem
parent_ref=Chem.MolFromMolBlock((DATA/'骨架排列核验_v026'/'采用骨架参考模型.mol').read_text(encoding='utf-8'),removeHs=False)
parent_new=Chem.MolFromMolBlock((DATA/'骨架排列核验_v026'/'加密采样'/'骨架排列_095.mol').read_text(encoding='utf-8'),removeHs=False)
conf=parent_new.GetConformer()
for i in range(parent_new.GetNumAtoms()):
    p=conf.GetAtomPosition(i);conf.SetAtomPosition(i,(-p.x,p.y,p.z))
for m in [parent_ref,parent_new]:
    Chem.AssignStereochemistryFrom3D(m,replaceExistingTags=True)
    for a in m.GetAtoms():
        if a.GetSymbol()=='N':a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
same=Chem.MolToSmiles(Chem.RemoveHs(parent_ref))==Chem.MolToSmiles(Chem.RemoveHs(parent_new))
assert same,'Chosen parent enantiomer must match the original full-model core.'
with (OUT/'共同对映体参照核验_v028.json').open('x',encoding='utf-8') as f:json.dump({'new_chosen_parent_matches_original_CIF_adapted_model_core':same,'method':'Canonical mapped isomeric SMILES after common 3D tag assignment; invertible amine chirality ignored.','C18_H5_solid_wedges':'independently asserted when drawing','figure_labels_opaque_rectangles':0},f,ensure_ascii=False,indent=2)
typesetter=(DATA/'typeset_research_manuscript_v027.py').read_text(encoding='utf-8').replace('v027','v028')
typesetter=typesetter.replace("md=OUT/'解谱作业_论文叙述与环系比较稿_v028.md'", "md=OUT/'解谱作业_论文叙述与环系比较稿_v028_定稿.md'")
exec(compile(typesetter,'typeset_research_manuscript_v028','exec'))
