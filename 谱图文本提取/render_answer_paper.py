from pathlib import Path
print('Starting PDF visual inspection.',flush=True)
import pypdfium2 as pdfium
print('PDF renderer imported.',flush=True)
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'谱图文本提取'/'答案核对'
pdf=pdfium.PdfDocument(str(ROOT/'参考SI'/'2026来自乌头摆根部的两种新二萜类生物碱.pdf'))
print('PDF opened.',flush=True)
for i in [1,2,3,4]:
    print(f'Rendering page {i+1}.',flush=True)
    page=pdf[i]
    bitmap=page.render(scale=1.5)
    bitmap.to_pil().save(OUT/f'论文第{i+1}页.png')
    bitmap.close()
    page.close()
pdf.close()
print('Rendered paper pages 2–5 for full-page inspection.')
