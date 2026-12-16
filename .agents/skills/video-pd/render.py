import sys,json,subprocess as sp,math,re,wave,io
from pathlib import Path
import os
FONT=(Path(os.environ['WINDIR'])/'Fonts'/'malgunbd.ttf').as_posix()
if not Path(FONT).is_file(): raise FileNotFoundError(FONT)
FONT_FILTER=FONT.replace(':',r'\:')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
b=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
dates=b['dates']; lines=b['scenes']; slug=b['slug']
if not re.fullmatch('[a-z0-9-]+',slug) or b['subject'] not in ('rain','class') or len(lines)!=3:raise ValueError('brief')
hold=len(set(dates.values()))>1
if hold:
 print('HOLD',dates)
 if any(d and d in str(lines)+b['label'] for d in dates.values()) or re.search(r'\d+\s*[월./-]\s*\d+',str(lines)+b['label']):raise ValueError('conflicting date in captions')
# Original 24-beat cue. Keep the rhythm identical for all visual tests.
sr=44100; wav=np.zeros(sr*15)
def note(t,n,amp,decay):
 i=round(sr*t);x=np.arange(min(len(wav)-i,int(sr*decay*5)))/sr
 z=2*np.pi*440*2**((n-69)/12)*x
 wav[i:i+len(x)]+=amp*(1-np.exp(-x*220))*np.exp(-x/decay)*(np.sin(z)+.16*np.sin(z*2.005)+.07*np.sin(z*3))
for j,n in enumerate([76,79,83,81,79,74,72,76,79,83,81,79,76,74,71,74,72,76,79,84,83,79,76,72]):
 t=j*.625;note(t,n,.18,.32)
 if j%2==0:note(t,[48,45,41,43,48,41][j//4],.19,.58)
 if j in (0,6,16):note(t,n+12,.08,.65)
 if j%4==2:note(t+.3125,n+7,.05,.1)
wav[-sr:] *=np.linspace(1,0,sr)
music=io.BytesIO()
with wave.open(music,'wb') as w:
 w.setparams((1,2,sr,0,'NONE',''));w.writeframes((wav*24000).astype('<i2').tobytes())
@lru_cache(None)
def font(n):return ImageFont.truetype(FONT,n)
def text(x,y,s,n,c,limit=444):
 while font(n).getlength(s)>limit:n-=1
 if n<18:raise ValueError('caption too long')
 d.text((x,y),s,font=font(n),fill=c,anchor='mm',stroke_width=int(n>=48),stroke_fill=c)
def box(x,y,w,h,c,r=0):d.rounded_rectangle((x,y,x+w,y+h),r,c)
def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
def umbrella(x,y,r,c,c2,rod):
 w=int(r*.065)+1
 d.line((x,y-.84*r,x,y+r*.53),rod,w)
 d.arc((x-.37*r,y+.32*r,x+w/2,y+.72*r),0,180,rod,w)
 for a,col in [(1,c),(.62,c2),(.26,c)]:d.pieslice((x-r*a,y-r*.8,x+r*a,y+r*.8),180,360,col)
 for a in range(5):
  xx=x-r+a*.4*r
  d.pieslice((xx,y-.095*r,xx+.4*r,y+.095*r),180,360,col_bg)
def render(mode):
 global d,col_bg
 target=Path(slug+'-'+mode+'.mp4')
 if target.exists():raise FileExistsError(target)
 p=sp.Popen(['ffmpeg','-n','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','24','-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-f','mpegts','pipe:1'],stdin=sp.PIPE,stdout=sp.PIPE)
 from threading import Thread
 video=io.BytesIO()
 def get():video.write(p.stdout.read())
 th=Thread(target=get);th.start()
 for i in range(360):
  t=i/24;k=int(i>=90)+int(i>=240);u=t-[0,3.75,10][k]
  f=1-max(0,1-u/.48)**3;beat=(t/.625)%1
  paper='#fff4db';navy='#112846';red='#ec5836';lime='#dafe43'
  bg,fg,hi={'A':(navy,paper,'#ffc362'),'B':[(lime,'#141821','#141821'),('#151626',lime,paper),('#5035c4',paper,lime)][k],'C':('#fcedcf','#49323a','#96372a')}[mode]
  im=Image.new('RGB',(540,960),bg);d=ImageDraw.Draw(im)
  if mode=='A':
   box(0,0,540,960,'#102642')
   box(270,0,270,960,'#1b405c')
   disc(270,460,182,'#295876')
   d.pieslice((88,278,452,642),90,270,'#183352')
   for j in range(50):
    yy=265+(j*197+t*290)%360;xx=(j*103-yy*.12)%540
    d.line((xx,yy,xx-4,yy+16),'#5d8898',2)
   col_bg='#214562'
   umbrella(270,469+6*math.sin(t*2),146*(.35+.65*f) if not k else 146,hi,'#ee8051',paper)
   d.line((270,176,270,269),hi,2)
  if mode=='B':
   for j in range(6):
    x=25+j*92;yy=349+45*math.sin(j+t*3)
    d.line((x,yy,x+44,yy-95),hi,8)
   col_bg=bg
   umbrella(270,410,108+12*(1-beat)**4,fg,('#536925' if not k else '#8b79ed'),fg)
  if mode=='C':
   box(72,209,396,393,'#794533',170);box(81,218,378,373,'#839ba5',165)
   disc(318,340,72,'#ffdc8b')
   for j in range(7):
    x=85+j*52;y=406+(j*49)%70
    box(x,y,50,586-y,'#526975')
    for a in range(2):box(x+9+a*20,y+18,10,20,'#ffd394')
   for j in range(34):
    x=128+(j*79)%290;y=280+(j*173+t*187)%265
    d.line((x,y,x-5,y+18),'#dae2dd',2)
   box(56,580,428,19,'#794533',7)
   col_bg='#526975';umbrella(265+17*math.sin(t*.87),465+6*math.sin(t*2),152,red,'#aa382f','#392c35')
   for j in range(3):disc(87+j*19,590,8,'#d49847')
  if b['subject']=='rain' and k:
   # A handoff crosses the desk boundary. Reverse its path for returns.
   im.paste(bg,(0,183,540,637 if mode!='B' else 530))
   low=484 if mode=='B' else 566
   z=min(1,max(0,(u-.48)/1.65));z=z*z*(3-2*z)
   if k==2:z=1-z
   xx=145+248*z;yy=low-107-66*math.sin(math.pi*z)
   col_bg=bg
   if mode=='C':
    box(46,204,448,low-200,'#94b3b7',116)
    disc(363,293,48,'#ffdd98')
    col_bg='#94b3b7'
   if mode=='A':
    box(270,183,270,low-147,'#1b405c')
   box(40,low-24,210,78,hi,10)
   text(145,low+13,'1층 안내',26,bg)
   sign=1 if k==1 else -1
   end=386+sign*49
   d.line((386-sign*49,low+8,end,low+8),fg,7)
   d.polygon([(end,low-10),(end,low+26),(end+sign*23,low+8)],fill=fg)
   umbrella(xx,yy,88,red if mode=='C' else hi,'#ff9142',fg)
  if b['subject']=='class':
   im.paste(navy,(0,0,540,960));fg=paper;hi=lime
   box(55,250,430,275,paper,22);text(270,304,'교육포털',30,navy)
   box(82,355,376,63,'#cee2da',14);text(270,386,'과정명 입력' if not k else '엑셀 기초'[:max(1,int(min(1,u/1.6)*5))],32,navy)
   box(158,437,224,65,navy if k<2 else '#125440',13);text(270,469,'신청' if k==2 else '검색',28,paper)
  text(270,108,b['label'],26,fg)
  for j in range(3):box(75+133*j,156,122,5,hi if j<=k else '#898881',2)
  top=565 if mode=='B' else 654
  text(270,top,lines[k][0],34,fg)
  text(270,top+81+round(16*(1-f)),lines[k][1],74 if mode=='B' else 54,hi,436)
  if hold:text(270,790,'신청 마감일 확인 필요',25,hi)
  text(270,849,'검토용 시안   /   가상 예시',19,fg)
  for tick in (90,240):
   if abs(i-tick)<8:
    x=int(540*math.sin((i-tick)*math.pi/16))
    box(x,0,540,960,{'A':'#ee8051','B':'#fb7a42','C':'#cb684c'}[mode])
  p.stdin.write(im.tobytes())
 p.stdin.close();th.join()
 if p.wait():raise RuntimeError('render')
 # MP4 mux without intermediate media files
 import tempfile
 with tempfile.TemporaryDirectory(dir='.') as tmp:
  v=Path(tmp)/'clip.ts';v.write_bytes(video.getvalue())
  sp.run(['ffmpeg','-loglevel','error','-n','-i',str(v),'-i','pipe:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(target)],input=music.getvalue(),check=True)
for mode in ('ABC' if b['subject']=='rain' else 'B'):render(mode)


