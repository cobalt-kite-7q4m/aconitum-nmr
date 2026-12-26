from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for name in ['build_noe_atlas','build_noe_viewer','verify_noe_viewer']:
    suffix='.cjs' if name.startswith('verify') else '.py'
    source=(DATA/(name+'_v010'+suffix)).read_text(encoding='utf-8')
    source=source.replace('NOE立体配图_v010a','NOE立体配图_v011').replace('v010','v011')
    if name=='build_noe_atlas':
        source=source.replace('from matplotlib import font_manager','from matplotlib import font_manager\nimport matplotlib.patheffects as pe')
        source=source.replace("col=BLUE if strong else color(a if (t0+t1)/2<.5 else c)","col=BLUE if strong else ({'C':'#99a6b2','N':'#82adca','O':'#d69298','H':GOLD}[atoms[a if (t0+t1)/2<.5 else c]['element']] if case else palette[atoms[a if (t0+t1)/2<.5 else c]['element']])")
        source=source.replace('ax.add_patch(arc)','arc.set_path_effects([pe.Stroke(linewidth=2.6,foreground="white"),pe.Normal()]);ax.add_patch(arc)')
    if name=='build_noe_viewer':
        source=source.replace("change('color=mix(palette[obj.element],','color=mix(sceneColor(obj),')", "change('color=mix(palette[obj.element],','color=mix(sceneColor(obj),')\nchange('O:.115,H:.055','O:.115,H:.075')")
    with (DATA/(name+'_v011'+suffix)).open('x',encoding='utf-8') as f:f.write(source)
with (DATA/'noe_scene_extension_v011.js').open('x',encoding='utf-8') as f:f.write((DATA/'noe_scene_extension_v010.js').read_text(encoding='utf-8'))
print('Prepared the next revision; preceding files are preserved.')
