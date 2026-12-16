'''Seasonal travel preview. Run in a fresh preview directory.'''
from pathlib import Path
import os
FONT=(Path(os.environ['WINDIR'])/'Fonts'/'malgunbd.ttf').as_posix()
if not Path(FONT).is_file(): raise FileNotFoundError(FONT)
FONT_FILTER=FONT.replace(':',r'\:')
import json,io,wave,re,tempfile
import numpy as np
from PIL import ImageFont
from PIL import Image,ImageDraw,ImageFilter
import random,math,subprocess as sp,sys
from math import sin,cos
random.seed(26)
W,H=1280,720

if len(sys.argv) not in (3,4):raise SystemExit('board1 board2 [settings.json]')
cfg=json.loads(Path(sys.argv[3]).read_text(encoding='utf-8-sig')) if len(sys.argv)==4 else {}
if isinstance(cfg,list):cfg={'labels':cfg,'place':cfg[0] if cfg else ''}
if set(cfg)-{'labels','place','clips','effects','fonts'}:raise ValueError('Unknown option')
if ('labels' in cfg) != ('place' in cfg) and cfg.get('place')!='제주 한라산':
 raise ValueError('Supply place and eight labels together')
if not isinstance(cfg.get('effects',True),bool):raise ValueError('effects must be boolean')
names=cfg.get('labels',['한라산의 사계','철쭉이 물들인 봄','숲이 깊어지는 여름','구름 사이로 빛나는 백록담','단풍 따라 걷는 가을','노을에 물드는 영실','눈꽃이 피는 겨울','다음 계절에도, 우리 여기서 만나요'])
place=cfg.get('place','제주 한라산')
if not isinstance(names,list) or len(names)!=8:raise ValueError('Need eight captions')
fonts=cfg.get('fonts',{})
if not isinstance(fonts,dict) or set(fonts)-set('12345678'):raise ValueError('Use caption slots 1-8')
paths=[FONT]*9
if fonts:
 import runpy
 helper=runpy.run_path(str(Path(__file__).resolve().parents[1]/'video-typography'/'compare.py'))
 for k,path in fonts.items():
  paths[int(k)-1]=helper['font_path'](path)
font_filters=[x.replace(':',r'\:') for x in paths]
for i,n in enumerate(names+[place]):
 size=76 if i==0 else 46 if i==8 else 58
 if not isinstance(n,str) or not n.strip() or not re.fullmatch('[가-힣a-zA-Z0-9 ·,.!?-]+',n) or ImageFont.truetype(paths[i],size).getlength(n)>1100:
  raise ValueError(f'Check caption or place {i+1}')
 if str(i+1) in fonts:
  helper['check'](paths[i],n,size)
clips=cfg.get('clips',{})
if not isinstance(clips,dict) or set(clips)-set('12345678'):raise ValueError('Clip indices 1 to 8')
for k,f in clips.items():
 path=Path(f).resolve(strict=True)
 if path.suffix.lower() not in ('.mp4','.mov','.webm'):raise ValueError('Local video required')
 clips[k]=str(path)
if Path('travel-eight.mp4').exists() or Path('travel-eight.json').exists():raise FileExistsError('Use empty preview folder')
print('Video slots',list(clips),'Other slots: stills, layered effects:',cfg.get('effects',True))
sr=44100
mix=np.zeros((40*sr,2))
def voice(start,n,v,span,soft=False):
 j=int(sr*start);t=np.arange(min(len(mix)-j,int(sr*span)))/sr
 u=2*np.pi*440*2**((n-69)/12)*t
 if soft:
  y=(np.sin(u)+np.sin(u*1.002)+.25*np.sin(2*u))*(1-np.exp(-t*2))*np.sin(np.pi*t/span)**1.2
 else:
  y=(np.sin(u)+.34*np.sin(2.001*u)*np.exp(-t*2)+.11*np.sin(3.006*u)*np.exp(-t*4))*(1-np.exp(-t*110))*np.exp(-t*1.5)*np.minimum(1,(span-t)*5)
 pan=.32+(n%8)*.05
 mix[j:j+len(y)]+=v*y[:,None]*np.array([pan,1-pan])
chords=[[38,50,57,61,64,66],[35,47,54,57,62,66],[31,43,50,54,59,62],[33,45,52,57,59,64],[30,42,49,54,57,61],[35,47,54,57,62,66],[31,43,50,54,59,62],[38,50,57,61,64,66]]
for k,c in enumerate(chords):
 for n in c[1:]:voice(5*k,n,.031 if k<2 else .057,6.2,True)
 for j,m in enumerate([0,2,3,5,4,2,3,4]):
  s=5*k+j*.625
  voice(s,c[m],.32 if j==0 else .14,3)
  if k in (2,3,4,5,6) and j in (0,4):voice(s,c[0]+12,.22,2)
 for j,n in enumerate([[76,74,69],[71,73,74],[78,76,74],[71,69,76],[73,76,78],[81,78,74],[71,69,66],[69,64,62]][k]):
  voice(k*5+[.625,1.875,3.125][j],n,.22,3.5)
for delay in [.19,.37,.56]:
 d=int(sr*delay);mix[d:]+=.14*mix[:-d,::-1]
buf=io.BytesIO()
with wave.open(buf,'wb') as w:
 w.setparams((2,2,sr,0,'NONE',''));w.writeframes((mix/abs(mix).max()*25300).astype('<i2').tobytes())
audio=tempfile.NamedTemporaryFile(suffix='.wav',delete=False)
audio.write(buf.getvalue())
audio.close()
import atexit
atexit.register(Path(audio.name).unlink,missing_ok=True)
imgs=[]
for f in sys.argv[1:3]:
 im=Image.open(f).convert('RGB');w,h=im.width//2,im.height//2
 for x,y in [(0,0),(w,0),(0,h),(w,h)]:imgs.append(im.crop((x+4,y+4,x+w-4,y+h-4)).resize((W,H),Image.Resampling.LANCZOS))
vf=[]
for i,s in enumerate(names):

 x='(w-tw)/2' if i in (0,7) else '84'
 vf.append(f"drawtext=fontfile='{font_filters[i]}':text='{s}':fontsize={76 if i==0 else 58}:x={x}:y=540:fontcolor=white:shadowcolor=black:shadowx=2:shadowy=3:alpha='clip((t-{5*i+0.25})*2,0,1)*clip(({5*i+4.8}-t)*2,0,1)'")
vf.append(f"drawtext=fontfile='{FONT_FILTER}':text='{place}':fontsize=46:x=(w-tw)/2:y=450:fontcolor=0xffdfa0:shadowcolor=black:shadowx=2:shadowy=2:alpha='clip((t-35.15)*2,0,1)'")
vf+=[f"drawtext=fontfile='{FONT_FILTER}':text='AI 재현':fontsize=22:x=w-tw-44:y=36:fontcolor=white:shadowx=1:shadowy=1","fade=in:d=0.6","fade=out:st=39:d=1"]
p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-i',audio.name,'-map','0:v','-map','1:a','-vf',','.join(vf),'-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','afade=in:d=1.5,afade=out:st=37.5:d=2.5','-movflags','+faststart','travel-eight.mp4'],stdin=sp.PIPE)
R=random.random
for i,b in enumerate(imgs):
 if str(i+1) in clips:
  with sp.Popen(['ffmpeg','-v','error','-i',clips[str(i+1)],'-vf','fps=30,scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720','-frames:v','150','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE) as r:
   for j in range(150):
    frame=r.stdout.read(W*H*3)
    if len(frame)!=W*H*3:raise ValueError(f'Clip {i+1} requires five seconds')
    p.stdin.write(frame)
   if r.wait():raise ValueError('Clip decode error')
  last=Image.frombytes('RGB',(W,H),frame)
  continue
 particles=[(R()*1440,R()*850,R()*6.28,.25+.75*R()**2) for _ in range([28,16,26,0,32,12,520,160][i])]
 for j in range(150):
  t=j/30

  im=b.copy();d=ImageDraw.Draw(im,'RGBA')
  for x,y,q,z in (particles if cfg.get('effects',True) else []):
   a=t*(1.5+z)+q
   X=(x+z*(t*58+33*sin(a)))%1440-80
   Y=(y+z*(t*(88 if i!=2 else 28)+12*sin(a+q)))%850-65
   if i>=6 or i==2:
    r=z*(2.7 if i==6 else 1.7)
    d.ellipse((X-r,Y-r,X+r,Y+r),fill=(255,235,160,int(155*z)) if i==2 else (234,244,255,int(180*z)))
   else:
    r=z*(10 if i<2 else 14);u=r*cos(a);v=r*sin(a);k=.44*cos(2*a)
    c=(255,126+int(10*q),185) if i<2 else (195+int(q*8),65+int(q*14),16)
    d.polygon([(X-u,Y-v),(X+k*v,Y-k*u),(X+u,Y+v),(X-k*v,Y+k*u)],fill=c+(int(212*z),))
  if i==2 and cfg.get('effects',True):
   for side in [0,1]:
    for l in range(5):
     root=side*W; yy=410+l*70
     for m in range(18):
      f=m/17;xx=root+(1-2*side)*(175+62*sin(l*4)+9*sin(t*2+l))*f
      y0=yy-140*f+90*f*f+9*f*sin(t*2+l+f)
      if m:d.line((prev,(xx,y0)),fill=(55,71,26,230),width=2)
      prev=(xx,y0)
      for sign in [-1,1]:
       L=(1.1-f)*46;dx=L*(1-2*side)*.65;dy=L*sign
       d.polygon([(xx,y0),(xx+dx*.25-4,y0+dy*.48),(xx+dx,y0+dy),(xx+dx*.5+4,y0+dy*.37)],fill=(24+m,51+m*2,14+m,225))
  if j<12 and i and str(i) not in clips:im=Image.blend(last,im,(j+1)/12)
  if j==149:last=im
  p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait():raise SystemExit('Encoder failed')
with open('travel-eight.json','x',encoding='utf8') as meta:
 json.dump(dict(place=place,labels=names,video_slots=list(clips)),meta,ensure_ascii=False)

