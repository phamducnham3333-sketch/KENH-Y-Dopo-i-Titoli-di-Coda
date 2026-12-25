"""Run python -m engine.fanta_review from repository root. Static frames only."""
import json,re,subprocess,io,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from . import fanta_bocuc as B, vacanze as V
from .v3 import background,WHITE,CREAM,INK,GOLD
P=Path('episodes/fantaghiro')
O=Path('ban-nhap/fantaghiro/khung-duyet-2')
O.mkdir(parents=True,exist_ok=True)
L=Image.Resampling.LANCZOS
full='2 8 22 27 34 43 48 70 80b 131 162'.split()
top_zoom=set('6b 18 31 106 107 126 152'.split())
trim={
 '14a':(24,27,25,29),'131':(11,0,0,4),'132':(11,0,0,4),
 '137b':(0,0,15,0),'4a':(5,5,5,5),'89':(5,5,5,5),
 '120a':(6,6,6,6),'125':(5,2,4,2),'136a':(26,0,2,0),
 '157':(0,0,7,0),'159':(0,0,0,5)
}
changed=set('2 8 30 57 66a 86 104 115 138 27 32 34 88 22 80b 94a 139 43 7 91 48 64 84 97 157 134 70'.split()) | top_zoom | set(trim)
def put(im,p,x,y):
 im.paste(p,(round(x-p.width/2),round(y-p.height/2)))
def fit(p,w,h,cy=.34,cx=.5):
 return ImageOps.fit(p,(w,h),L,centering=(cx,cy))
def load(f,s):
 if f.endswith('.mp4'):
  data=subprocess.check_output(['ffmpeg','-v','error','-ss','1','-i',str(P/f),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
  p=Image.open(io.BytesIO(data))
 else:p=Image.open(P/f)
 p=ImageOps.exif_transpose(p).convert('RGB')
 m=re.search(r'Cắt trước ([^:]+): .*?= ([0-9.,]+)',s['note'])
 if m and m[1]==Path(f).name:p=p.crop(tuple(round(x*d) for x,d in zip(map(float,m[2].split(',')),p.size*2)))
 if s['id'] in trim:p=ImageOps.crop(p,trim[s['id']])
 return p
def framed(p,w,h,scale=10):
 z=min(w/p.width,h/p.height,scale)
 return ImageOps.expand(p.resize(tuple(round(d*z) for d in p.size),L),14,CREAM)
def geo(im,n,phase=1):
 # Natural Earth public domain land, equirectangular
 d=ImageDraw.Draw(im)
 def xy(x,y):return round(960+(x-10)*49),round(540+(45-y)*70)
 for feature in json.loads((P/'ne_110m_land.geojson').read_text())['features']:
  ring=feature['geometry']['coordinates'][0]
  if any(-11<x<31 and 36<y<54 for x,y in ring):d.polygon([xy(*pt) for pt in ring],CREAM)
 places=[(16.6,38.9,'Calabria',1),(7.22,50.33,'Mayen',-1)] if n=='70' else [(7.45,46.95,'Svizzera',1),(2.35,48.86,'Parigi',-1),(12.5,41.9,'Roma',-1)]
 points=[xy(x,y) for x,y,*_ in places]
 path=[points[0]]
 for i,(a,b) in enumerate(zip(points,points[1:])):
  f=max(0,min(1,phase*(len(points)-1)-i))
  if f:path.append(tuple(round(x+(y-x)*f) for x,y in zip(a,b)))
 if len(path)>1:
  d.line(path,INK,18);d.line(path,GOLD,10)
 for a,b in zip(points,points[1:]):
  import math
  u,v=b[0]-a[0],b[1]-a[1]
  length=math.hypot(u,v)
  u,v=u/length,v/length
  for sign in ([1,-1] if n=='70' else [1]):
   if phase<1:continue
   x,y=(a[0]+b[0])/2+sign*u*(length*.33 if n=="70" else 44),(a[1]+b[1])/2+sign*v*(length*.33 if n=="70" else 44)
   for z,c in [(29,INK),(21,GOLD)]:
    d.polygon([(x+sign*u*z,y+sign*v*z)]+[(x-sign*u*z+j*v*z*.72,y-sign*v*z-j*u*z*.72) for j in [-1,1]],c)
 for (x,y),(_,_,t,sign) in zip(points,places):
  d.ellipse((x-22,y-22,x+22,y+22),GOLD,INK,6)
  w=V.metrics(t,56,0)[2]+52
  a=x+sign*(40+w/2)
  d.rectangle((a-w/2,y-49,a+w/2,y+49),INK)
  V.write(im,(a,y),t,56,0,WHITE,'mm')
def render(s,progress=0,phase=1):
 n=s['id'];k=s['style'];t=s['text']
 im=background().copy();d=ImageDraw.Draw(im)
 pics=[load(r['image'],s) for r in s.get('shots',[s]) if 'image' in r]
 p=pics[0] if pics else None
 def line(t,y,z=100,c=WHITE,w=800,x=960,limit=1680):
  while V.metrics(t,z,w)[2]>limit and z>44:z-=2
  V.write(im,(x,y),t,z,w,c,'mm')
 if n in ('139','80b'):k='8/9'
 if n=='152':p=p.crop((round(.20*p.width),0,round(.94*p.width),round(.74*p.height)))
 if n=='86':p=p.crop((int(.15*p.width),int(.11*p.height),int(.61*p.width),int(.89*p.height)))
 if n=='129':p=p.crop((int(.19*p.width),0,int(.94*p.width),int(.71*p.height)))
 if n=='56':
  put(im,ImageOps.contain(p,(1920,1080),L),960,540)
 elif k in ('3','14','Video','7'):
  im=fit(p,1920,1080,.62 if n=='116' else 1 if n=='114b' else 0 if n in '1a 163 13 18 25 31 50 51 52b 54 61 81 106 111 112a 118 145 146 14b 19b 20 26 126 137a 140 155 96a 92 89 159'.split() else .34)
  if n=='14b':im=p.resize((1920,1080),L,box=(0,0,p.width,p.width*.587))
  if n in top_zoom:
   z=1+(.03 if n in ("6b","14b") else .04)*progress
   w,h=1920/z,1080/z
   im=im.resize((1920,1080),L,box=(960-w/2,0,960+w/2,h))
  if n=='157':
   width=V.metrics(t,62,-1)[2]+80
   ImageDraw.Draw(im).rectangle((90,866,90+width,1000),INK)
   V.write(im,(130,933),t,62,-1,WHITE,'lm')
  elif k=='7':B.draw_quote_bottom(im,t)
  elif t:B.draw_label(im,t,1810-B.label_box(t)[1] if n=='116' else 90,890)
 elif k=='4b':put(im,p.resize((round(1080*p.width/p.height),1080),L),960,540)
 elif n=='134':
  from PIL import ImageFilter
  q=framed(p,1450,870,2.8)
  mask=Image.new('L',p.size)
  ImageDraw.Draw(mask).polygon([(17,0),(199,0),(218,42),(218,235),(171,299),(17,299),(0,279),(0,17)],255)
  for box,sample in [((0,0,25,30),(22,17)),((185,0,219,56),(190,30)),((0,270,25,300),(22,280)),((155,220,219,300),(175,266))]:
   m=ImageOps.invert(mask.crop(box)).filter(ImageFilter.GaussianBlur(1.1))
   p.paste(p.getpixel(sample),box,m)
  q=framed(p,1450,870,2.8)
  put(im,q,960,540)
 elif k=='4c':put(im,framed(p,1450,870,2.8),960,540)
 elif k=='1':
  im.paste(fit(pics[1],1056,1080),(864,0))
  q=framed(p,712,602).convert('RGBA').rotate(5,Image.Resampling.BICUBIC,expand=True)
  im.paste(q,(430-q.width//2,350-q.height//2),q)
  parts=('Che fine ha','fatto Fantaghirò?')
  assert ' '.join(parts)==t
  size=next(z for z in range(140,43,-1) if max(V.metrics(r,z,800)[2] for r in parts)<=770)
  for y,r,c in zip((750,750+round(size*1.32)),parts,(WHITE,GOLD)):
   V.write(im,(47,y),r,size,800,c,'lt')
 elif k in ('2','13','4','8/9'):
  if k=='13':p=ImageOps.autocontrast(ImageOps.grayscale(p),cutoff=1).convert('RGB')
  swap=n in ('22','80b','94a','139')
  im.paste(fit(p,960,1080,0 if n in ('148','22','129','80b') else .34,.66 if n=='139' else .5),(0 if swap else 960,0))
  lines=None
  if k=='2':
   title,role,name=t.split(' · ')
   year=1992 if n=='57' else 1993 if n in ('104','115') else 1991
   lines=[(title,48,0,CREAM)]+[(r,104,900,GOLD) for r in B.wrap_all(role,104,900,815)]+[('__bar__',44,0,GOLD)]+[(r,72,700,CREAM) for r in B.balanced(name,72,700,810)]+[(f'Canale 5 · {year}',46,0,CREAM)]
  if k=='13':
   name,_,years=t.partition(' · ')
   lines=[(r,84,800,WHITE) for r in B.balanced(name,84,800,785)]+[('__bar__',44,0,GOLD)]+([(years,72,700,CREAM)] if years else [])
  left=960 if swap else 0
  B.side_text(im,t,left,left+960,lines)
 elif k in ('5','6'):
  w,h={'27':(800,900),'32':(860,550),'34':(860,496),'88':(860,686)}[n]
  y={'27':90,'32':126,'34':216,'88':123}[n]
  for j,x in enumerate((500,1420)):
   photo=fit(pics[j],w-24,h-24,0,.61 if n=='27' and not j else .5)
   put(im,ImageOps.expand(photo,12,CREAM),x,y+h//2)
   if t:
    label=t.split(' · ')[0].split(' / ')[j]
    V.write(im,(x,y+h+79),label,64,0,WHITE,'ms')
  if n=='32':line('1977',899,72,GOLD)
 elif k=='15':geo(im,n,phase)
 elif k=='10':
  a,b,c=('Più di','6,5 MILIONI','di spettatori · 22 dicembre 1991') if n=='10' else ('circa','18 MILIONI','di franchi svizzeri · la denuncia')
  if phase<1:
   b=(f"{6.5*phase:.1f}".replace(".",",") if n=="10" else str(round(18*phase)))+" MILIONI"
  line(a,297,78);line(b,521,208,GOLD,900);line(c,758,72,CREAM,0)
 elif n=='74':
  line(t,151,85)
  for x in (450,960,1470):d.line((x,422,960,808),GOLD,8)
  for x,y,u in [(450,422,'sorella'),(960,422,'sorella'),(1470,422,'sorella'),(960,808,'Mario')]:
   d.ellipse((x-144,y-144,x+144,y+144),INK,GOLD,7);line(u,y,57,GOLD if u=='Mario' else WHITE,800,x)
 elif n=='36':
  line('dicembre 1991',540,90,WHITE,800,473,800);line('marzo 1992',540,90,GOLD,800,1447,790)
  d.line((890,540,1030,540),GOLD,10);d.polygon([(1050,540),(1008,511),(1008,569)],GOLD)
 elif n in ('135','154'):
  line('E il secondo sogno?',463,122)
  if n=='154' and phase>=1:line('diventare suora',640,115,GOLD)
 elif n=='43':
  q,a=t.split(' — ')
  for y,r in zip((392,519),V.wrap(q,88,-1,1450)):V.write(im,(960,y),r,88,-1,WHITE,'ms')
  line('— '+a,670,64,GOLD,0)
 elif n in ('48','64','84','97'):
  for j,r in enumerate(V.wrap(t,88,-1,1380)):line(r,474+j*132,88,GOLD if j else WHITE,-1)
 elif n=='28':
  line('ISCRIVETEVI',455,144,GOLD);line('Dopo i Titoli di Coda',657,83)
 else:
  rows=V.wrap(t,104,800,1630)
  for j,r in enumerate(rows):line(r,540+(j-(len(rows)-1)/2)*143,104,GOLD if j else WHITE)
 return im
def ts(s):return f'{int(s//60):02}:{s%60:04.1f}'
scenes=json.loads((P/'storyboard.json').read_text())['scenes']
if __name__=='__main__':
 for s in scenes:
  if s['id'] in full:render(s).save(O/f"canh-{s['id']}.jpg",quality=96,subsampling=0)
 scenes=[s for s in scenes if s['id'] in changed]
 assert len(scenes)==len(changed)
 for i in range(0,len(scenes),12):
  page=i//12+1
  if sys.argv[1:] and str(page) not in sys.argv[1:]:continue
  board=Image.new('RGB',(1968,1712),INK)
  for j,s in enumerate(scenes[i:i+12]):
   n=s['id'];im=render(s,1)
   x=8+j%3*656;y=8+j//3*428
   board.paste(im.resize((640,360),L),(x,y))
   V.write(board,(x+12,y+388),n,32,0,GOLD,'lm')
   V.write(board,(x+625,y+388),ts(s['start'])+' – '+ts(s['end']),28,0,CREAM,'rm')
  board.save(O/f'bang-{page:02}.jpg',quality=94)
  board.resize((780,679),L).save(f'/tmp/b{page}.jpg',quality=90)
