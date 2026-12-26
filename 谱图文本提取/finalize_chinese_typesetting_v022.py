from pathlib import Path
DATA=Path(__file__).resolve().parent
source=(DATA/'typeset_manuscript_v022_final.py').read_text(encoding='utf-8')
needle='from PIL import Image as PILImage'
addition="""from PIL import Image as PILImage
import reportlab.platypus.paragraph as paragraph_module
import reportlab.lib.textsplit as textsplit_module
# Include Chinese fullwidth punctuation in the installed renderer's line-start rules.
paragraph_module.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
textsplit_module.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
"""
assert needle in source;source=source.replace(needle,addition,1)
source=source.replace('_定稿.pdf','_正式稿.pdf').replace('排版核验_定稿','排版核验_正式稿').replace('排版检查记录_v022_定稿.json','排版检查记录_v022_正式稿.json')
with (DATA/'typeset_manuscript_v022_formal.py').open('x',encoding='utf-8') as f:f.write(source)
source=(DATA/'verify_manuscript_v022_final.py').read_text(encoding='utf-8').replace('_定稿.pdf','_正式稿.pdf').replace('排版核验_定稿','排版核验_正式稿').replace('交付核验_v022_定稿.json','交付核验_v022_正式稿.json')
with (DATA/'verify_manuscript_v022_formal.py').open('x',encoding='utf-8') as f:f.write(source)
print('Prepared Chinese punctuation refinement as a separate saved PDF.')
