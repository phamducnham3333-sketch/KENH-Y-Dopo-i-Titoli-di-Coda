import csv,json,re
from pathlib import Path
P=Path(__file__).parent
def secs(x):
 m,s=x.split(':')
 return int(m)*60+float(s)
def save(f,x):
 (P/f).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
rows=list(csv.DictReader((P/'bang_dung.csv').open(encoding='utf-8-sig')))
a=[]
for i,r in enumerate(rows,1):
 n=r['canh']; k=r['bo_cuc'].split()[0]; t=r['chu_tren_hinh']
 files=[('images/'+f if not f.startswith('../') else f) for f in r['file_anh'].split(' + ') if f]
 s=dict(row=i,id=n,start=secs(r['tu']),end=secs(r['den']),layout={'15':'map','11':'timeline','12':'note','5':'split','6':'split','1':'split','2':'portrait_text','13':'portrait_text','4':'portrait_text','7':'quote','8/9':'portrait_text'}.get(k,'shots'),style=k,text=t,text_at=r['chu_hien_tu'],note=r['ghi_chu'])
 if s['layout'] in ('shots','split'):s['shots']=[dict(image=f) for f in files]
 elif files:s['image']=files[0]
 if n=='1a':s['shots'][0]['people']=['Alessandra Martines']
 if n=='4a':s['shots'][0]['mute']=True
 if n=='163':s['end']=929.5151
 if k=='13':s['grayscale']=True
 if k=='10':s.update(layout='counter',target=18 if n=='109' else 6.5,label=t)
 a.append(s)
assert len(a)==185 and sum(bool(s['text']) for s in a)==63
save('storyboard.json',dict(episode='fantaghiro',audio='audio_local/voice.mp3',end=a[-1]['end'],assets_dir='.',design='design.json',scenes=a))
save('design.json',dict(episode='fantaghiro',version=3,hook='A3',first_side='right',motion_seed=1991,crossfade_sec=0,caption_default='solid-bottom-left',motif='35 ANNI DOPO',reuse_ok={'1a/163':'Mở và kết','1b/2':'A3','111/112':'Giữ 112a','131/132':'Giữ 132','143/144':'Giữ liền','1b/152':'Cận mặt theo bảng','102/113':'Hai vùng cắt theo bảng'}))
