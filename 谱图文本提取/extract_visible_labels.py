from pathlib import Path
import json
import struct

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'MestReNova文本导出'
stems=['01_1H','02_13C','03_DEPT135','04_HSQC','05_COSY','06_NOESY','07_HMBC']
all_text={}
for number,stem in enumerate(stems,2):
    data=(ROOT/'原Word内嵌谱图'/f'image{number}.emf').read_bytes()
    texts=[]
    offset=0
    while offset+8<=len(data):
        kind,size=struct.unpack_from('<II',data,offset)
        if size<8 or offset+size>len(data): raise ValueError('Invalid EMF record')
        record=data[offset:offset+size]
        if kind in (83,84) and size>=76:
            x,y=struct.unpack_from('<ii',record,36)
            count,start=struct.unpack_from('<II',record,44)
            width=2 if kind==84 else 1
            raw=record[start:start+count*width]
            text=raw.decode('utf-16le' if kind==84 else 'cp1252')
            if text.strip():texts.append({'text':text,'reference_x':x,'reference_y':y})
        offset+=size
        if kind==14:break
    grouped=[]
    for row in texts:
        if grouped and len(row['text'])==1 and grouped[-1].get('single_char_run') and row['reference_x']==grouped[-1]['reference_x'] and 0<grouped[-1]['last_y']-row['reference_y']<35:
            grouped[-1]['text']+=row['text']
            grouped[-1]['last_y']=row['reference_y']
        else:
            grouped.append(dict(row, single_char_run=len(row['text'])==1,last_y=row['reference_y']))
    all_text[stem]={'raw_records':texts,'readable_groups':grouped}
    (OUT/f'{stem}_Word图中文字.txt').write_text('\n'.join(x['text'] for x in grouped)+'\n',encoding='utf-8')
(OUT/'Word图中文字及位置.json').write_text(json.dumps(all_text,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({stem:[x['text'] for x in ts['readable_groups'] if any(k in x['text'] for k in ['CHCl','CDCl','Impurity','Oil','Acetone','AcOH','Water','TMS'])] for stem,ts in all_text.items()},ensure_ascii=False,indent=2))
