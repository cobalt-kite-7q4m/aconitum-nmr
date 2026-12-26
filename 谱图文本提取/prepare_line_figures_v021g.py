from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'draw_chemical_schemes_v021f.py').read_text(encoding='utf-8').replace('化学线式图_v021f','化学线式图_v021g')
s=s.replace("        atom=m.GetAtomWithIdx(i);n=inv[i];x,y=coords(pos[n]);attrs=", "        atom=m.GetAtomWithIdx(i);n=inv[i]\n        if n=='H17':continue\n        x,y=coords(pos[n]);attrs=")
s=s.replace("        a,c=inv[b.GetBeginAtomIdx()],inv[b.GetEndAtomIdx()];key=frozenset((a,c))", "        a,c=inv[b.GetBeginAtomIdx()],inv[b.GetEndAtomIdx()]\n        if 'H17' in (a,c):continue\n        key=frozenset((a,c))")
needle="    if arcdata:\n        points,mid,kind=arcdata"
extra="""    if 'H17' in names:
        # H17 is a drawing annotation so the terminal CH2 retains two equivalent H atoms.
        x,y=coords(pos['H17']);x0,y0=coords(pos[17])
        ET.SubElement(page,'graphic',{'id':'480','GraphicType':'Line','BoundingBox':f'{x0:.4f} {y0:.4f} {x:.4f} {y:.4f}','color':'4'})
        t=ET.SubElement(page,'t',{'id':'481','p':f'{x:.4f} {y+3:.4f}','Justification':'Center'})
        ET.SubElement(t,'s',{'font':'3','size':'10','color':'4'}).text='H17'
    if arcdata:
        points,mid,kind=arcdata"""
assert needle in s
s=s.replace(needle,extra)
with (root/'draw_chemical_schemes_v021g.py').open('x',encoding='utf-8') as f:f.write(s)
print('Prepared an alkene-H annotation without introducing artificial alkene stereochemistry.')
