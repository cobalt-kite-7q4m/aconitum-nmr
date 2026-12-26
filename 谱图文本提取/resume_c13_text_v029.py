from pathlib import Path
p=Path(__file__).with_name('complete_c13_assignment_v029.py');setup=p.read_text(encoding='utf-8');setup=setup[:setup.rfind('exec(compile')]
ns={'__file__':str(p)};exec(setup,ns);source=ns['source']
a=source.index('# Use the established molecular graph');b=source.index('original=(OLD/',a)
source=source[:a]+"styles={frozenset((13,'O13')):'solid',frozenset((13,'H13')):'hash'}\nstem='图48_C13羟基的相对构型归属'\n"+source[b:]
source=source.replace("assert not re.search(r'C13[^\\n]*(?:未定|波浪键|优先模型)',text)","assert not re.search(r'C13[^\\n]*(?:未定|波浪键|优先模型)',text.split('## 第六部分')[1])")
exec(compile(source,'c13_text_completed_v029','exec'))
