from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'draw_chemical_schemes_v021h.py').read_text(encoding='utf-8').replace('化学线式图_v021h','化学线式图_v021i')
s=s.replace("rad=1.2 if a==18 else min", "rad=1.7 if a==18 else -.65 if {a,b}=={'H15','H7'} else min")
s=s.replace("middle=curve(rad)[25]", "middle=np.array([0,1.48]) if kind=='J' else curve(rad)[25]")
s=s.replace("ax.set_ylim(-2.75,4.05)", "ax.set_ylim(-2.95,4.05)")
with (root/'draw_chemical_schemes_v021i.py').open('x',encoding='utf-8') as f:f.write(s)
print('Prepared clearer correlation annotations without covering carbon numbers or oxygen bonds.')
