from pathlib import Path
root=Path(__file__).resolve().parent
for source,target in [('refine_cif_display_v004.py','refine_cif_display_v005.py'),
                      ('verify_cif_display_v004.cjs','verify_cif_display_v005.cjs'),
                      ('verify_rotated_cif_v004.py','verify_rotated_cif_v005.py')]:
    text=(root/source).read_text(encoding='utf-8').replace('v004','v005')
    if target.endswith('.cjs'):
        text=text.replace("e=>errors.push(e.message)","e=>{errors.push(e.message);console.error(e.message);}")
        text=text.replace(".visibleAtoms===30);",".visibleAtoms===30,null,{timeout:5000});")
    with (root/target).open('x',encoding='utf-8') as f:f.write(text)
template=(root/'molecular_display_v004_template.html').read_text(encoding='utf-8')
old="const a=color.replace('#','').match(/.{2}/g).map(v=>parseInt(v,16));"
new="const a=color.startsWith('#')?color.slice(1).match(/.{2}/g).map(v=>parseInt(v,16)):color.match(/\\d+/g).slice(0,3).map(Number);"
assert old in template
template=template.replace(old,new)
with (root/'molecular_display_v005_template.html').open('x',encoding='utf-8') as f:f.write(template)
print('Prepared a separate browser-compatible shading revision.')
