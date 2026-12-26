from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'export_task_cif_acceptance_v001.py').read_text(encoding='utf-8')
s=s.replace('v001','v002').replace('row[2:5]','list(row)[2:5]').replace("content=['#\\#CIF_1.1'", "content=[r'#\\#CIF_1.1'")
with (root/'export_task_cif_acceptance_v002.py').open('x',encoding='utf-8') as f:f.write(s)
print('Prepared a separate CIF preview revision; the first export is preserved.')
