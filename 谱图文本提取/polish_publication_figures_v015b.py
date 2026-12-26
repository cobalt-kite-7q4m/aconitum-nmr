from pathlib import Path
ROOT=Path(__file__).resolve().parent
source=(ROOT/'publication_figures_v015.py').read_text(encoding='utf-8').replace('期刊式配图_v015','期刊式配图_v015b')
source=source.replace('9:(.12,-.12)','9:(-.20,.06)').replace('16:(.12,-.02)','16:(.18,-.18)')
source=source.replace("ax.set_ylim(-2.35,4.18 if chemical else 3.68)","ax.set_ylim(-2.60 if chemical else -2.35,4.18 if chemical else 3.68)")
source=source.replace("ax.text(0,-2.24,foot","ax.text(0,-2.48,foot")
source=source.replace("[(1,(-.2,.2)),(5,", "[(1,(-.12,-.24)),(5,")
source=source.replace("(20,(-.3,-.12))", "(20,(-.68,-.03))")
old="""    for start,end,at in [(p,mid,a),(mid,q,b)]:ax.plot([start[0],end[0]],[start[1],end[1]],lw=5.0 if m.GetAtomWithIdx(at).GetSymbol()!='H' else 2.8,color=colours[m.GetAtomWithIdx(at).GetSymbol()],solid_capstyle='round',zorder=projected[at,2]+10)"""
new="""    double=bond0.GetBondType()==Chem.BondType.DOUBLE
    vec=q-p;normal=np.array([-vec[1],vec[0]])/max(np.linalg.norm(vec),1e-6)
    for delta in ([-.035,.035] if double else [0]):
        for start,end,at in [(p+normal*delta,mid+normal*delta,a),(mid+normal*delta,q+normal*delta,b)]:
            ax.plot([start[0],end[0]],[start[1],end[1]],lw=3.0 if double else 5.0 if m.GetAtomWithIdx(at).GetSymbol()!='H' else 2.8,color=colours[m.GetAtomWithIdx(at).GetSymbol()],solid_capstyle='round',zorder=projected[at,2]+10)"""
assert old in source;source=source.replace(old,new)
target=ROOT/'publication_figures_v015b.py';assert not target.exists()
with target.open('x',encoding='utf-8') as f:f.write(source)
exec(compile(source,str(target),'exec'),{'__file__':str(target)})
