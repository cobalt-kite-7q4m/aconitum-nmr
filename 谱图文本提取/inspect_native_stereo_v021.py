from pathlib import Path
import json
root=Path(__file__).resolve().parent
s=(root/'draw_chemical_schemes_v021f.py').read_text(encoding='utf-8')
s=s[:s.index('for name,active,route,kind in specs:')]
s=s.replace(';assert not OUT.exists()','')
s=s.replace('FIG.mkdir(parents=True);NATIVE.mkdir()','')
exec(compile(s,'drawing_helpers','exec'))
for nums in ([18,5],[13,17]):
    m,names,pos,styles,expected=build(nums)
    path=next(NATIVE.glob('图27*.cdxml')) if nums[0]==18 else next(NATIVE.glob('图37*.cdxml'))
    p=Chem.MolsFromCDXML(path.read_text(encoding='utf-8'))[0]
    r=Chem.RemoveHs(full)
    for a in r.GetAtoms():a.SetAtomMapNum(0)
    out={'active':nums,'styles':[(list(k),v) for k,v in styles.items()],
         'm':Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=False),
         'p':Chem.MolToSmiles(Chem.RemoveHs(p),isomericSmiles=False),
         'r':Chem.MolToSmiles(r,isomericSmiles=False),
         'm_stereo':Chem.MolToSmiles(Chem.RemoveHs(m)),
         'p_stereo':Chem.MolToSmiles(p),
         'r_stereo':Chem.MolToSmiles(r),
         'm_matches':r.GetSubstructMatches(Chem.RemoveHs(m),useChirality=True),
         'p_matches':r.GetSubstructMatches(p,useChirality=True)}
    print(json.dumps(out,ensure_ascii=True))
