from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'draw_chemical_schemes_v021g.py').read_text(encoding='utf-8').replace('化学线式图_v021g','化学线式图_v021h')
s=s.replace("edges=None,mode='numbers'):","edges=None,mode='numbers',planar=False):")
s=s.replace("        style=styles.get(frozenset((a,b)))", "        style=None if planar else styles.get(frozenset((a,b)))")
s=s.replace("diagram(axes[0],numbered=True,mode='letters');diagram(axes[1],numbered=True)","diagram(axes[0],numbered=True,mode='letters',planar=True);diagram(axes[1],numbered=True,planar=True)")
s=s.replace("diagram(ax,edges=edges,numbered=True,mode='letters')", "diagram(ax,edges=edges,numbered=True,mode='letters',planar=True)")
s=s.replace("if atom.GetSymbol() in ['O','N','H']:", "if atom.GetSymbol() in ['O','N','H'] or n==18 and route and route[0]==18:")
old="            label=atom.GetSymbol() if atom.GetSymbol()!='H' else 'H'+str(n)[1:]"
new="""            label=atom.GetSymbol() if atom.GetSymbol()!='H' else 'H'+str(n)[1:]
            if n in ('O11','O13','O15'):label='HO' if n=='O11' else 'OH'
            if n==18:label='CH3'"""
assert old in s
s=s.replace(old,new)
needle="    if 'H17' in names:\n        # H17"
extra="""    for n in (route if route else range(1,25)):
        x,y=coords(np.array(pos[n])+np.array(offset[n]))
        t=ET.SubElement(page,'t',{'id':str(600+n),'p':f'{x:.4f} {y+2:.4f}','Justification':'Center'})
        ET.SubElement(t,'s',{'font':'3','size':'6.5'}).text=str(n)
    if 'H17' in names:
        # H17"""
assert needle in s
s=s.replace(needle,extra)
with (root/'draw_chemical_schemes_v021h.py').open('x',encoding='utf-8') as f:f.write(s)
print('Prepared separate planar assembly figures and numbered native structural drawings.')
