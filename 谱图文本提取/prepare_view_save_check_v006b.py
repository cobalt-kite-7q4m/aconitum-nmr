from pathlib import Path
root=Path(__file__).resolve().parent
text=(root/'verify_view_save_v006.cjs').read_text(encoding='utf-8').replace("'保存功能检查'","'保存功能检查_复核2'")
text=text.replace("const line=output.split('\\n')[0];","const line=output.split('\\n')[0].trim();")
with (root/'verify_view_save_v006b.cjs').open('x',encoding='utf-8') as f:f.write(text)
print('Prepared another verification run with Windows line-ending handling.')
