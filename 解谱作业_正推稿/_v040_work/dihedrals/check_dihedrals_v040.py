"""Extract vicinal H–C–C–H dihedrals from saved geometries without reoptimizing."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem.rdMolTransforms import GetDihedralDeg

root = Path(sys.argv[1]).resolve()
output = Path(sys.argv[2]).resolve()
source = root / "谱图文本提取"
core = source / "骨架排列核验_v026" / "加密采样"


def read(path):
    mol = Chem.MolFromMolBlock(path.read_text(encoding="utf-8"), removeHs=False)
    assert mol is not None
    idx = {a.GetAtomMapNum(): a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum()}
    return mol, idx


def relative_signs(mol, idx):
    xyz = mol.GetConformer().GetPositions()
    signs = {}
    for n in (4, 8, 9, 12):
        adjacent = sorted(mol.GetAtomWithIdx(idx[n]).GetNeighbors(), key=lambda a:a.GetAtomMapNum())
        assert len(adjacent)==4 and len({a.GetAtomMapNum() for a in adjacent})==4
        v = xyz[[a.GetIdx() for a in adjacent]]
        signs[n] = int(np.sign(np.linalg.det(v[:3] - v[3])))
    return tuple(signs[n]*signs[4] for n in (8, 9, 12))


def hydrogen(mol, idx, n):
    hs=[a.GetIdx() for a in mol.GetAtomWithIdx(idx[n]).GetNeighbors() if a.GetAtomicNum()==1]
    assert len(hs)==1
    return hs[0]


models={relative_signs(*read(core / f"骨架排列_{n:03}.mol")): label
        for n,label in ((95,"I"),(77,"III"))}
pairs=[(9,11),(11,12),(12,13)]
fields=[f"J_{a}_{b}" for a,b in pairs]
representatives=[]
ensemble=[]
for folder in sorted((source/"立体构型再核验_v015").glob("构象比较*")):
    family_data=json.loads(next(folder.glob("*.json")).read_text(encoding="utf-8"))
    for file in sorted(folder.glob("*.mol")):
        mol, idx=read(file)
        family=models[relative_signs(mol,idx)]
        phis=[GetDihedralDeg(mol.GetConformer(),hydrogen(mol,idx,a),idx[a],idx[b],
                              hydrogen(mol,idx,b)) for a,b in pairs]
        tags=file.stem.replace("CHI_TETRAHEDRAL_","").split("_")
        representatives.append([folder.name,family,*tags,*[round(x,2) for x in phis]])
        members=family_data["four_candidates"][file.stem]["conformers"]
        saved=[m for m in members if m["optimization_status"]==0 and "coupled_H_dihedral_deg" in m]
        if saved:
            bounds=[]
            for field in fields:
                vals=[abs(m["coupled_H_dihedral_deg"][field]) for m in saved]
                bounds.extend([round(min(vals),2),round(max(vals),2)])
            ensemble.append([folder.name,family,*tags,len(saved),*bounds])

for name,header,rows in [
    ("八份代表坐标",["目录","等价的去氧框架","C11文件标签","C13文件标签",*fields],representatives),
    ("已保存二面角的构象集合",["目录","等价的去氧框架","C11文件标签","C13文件标签","已收敛构象数",
        *[f"{f}_{bound}_绝对值" for f in fields for bound in ("min","max")]],ensemble)]:
    with (output / f"{name}_v040.tsv").open("w",encoding="utf-8",newline="") as out:
        writer=csv.writer(out,delimiter="\t")
        writer.writerow(header);writer.writerows(rows)
    print(name,rows)
