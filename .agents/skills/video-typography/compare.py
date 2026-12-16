"""Compare local fonts using the same FFmpeg drawtext settings as the travel editor."""
import argparse,subprocess as sp,io,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

def font_path(value):
    f=Path(value).resolve(strict=True)
    if f.suffix.lower() not in ('.ttf','.otf','.ttc') or not f.is_file() or not re.fullmatch(r'[A-Za-z]:/[a-zA-Z0-9가-힣_ .()/\-]+',f.as_posix()):
        raise ValueError('Use a local font with a simple filename')
    return f.as_posix()

def check(value,title,size):
    face=ImageFont.truetype(font_path(value),size)
    missing=bytes(face.getmask(chr(0x10ffff)))
    for c in set(title)-{' '}:
        mask=bytes(face.getmask(c))
        if not any(mask) or mask==missing:
            raise ValueError('Unsupported glyph '+c)
    return face

def main():
    a=argparse.ArgumentParser()
    a.add_argument('frame')
    a.add_argument('text')
    a.add_argument('fonts',nargs='+')
    a.add_argument('--size',type=int,default=58)
    a.add_argument('--x',default='84')
    a.add_argument('--y',type=int,default=540)
    opt=a.parse_args()
    if not 1<=len(opt.fonts)<=6 or not opt.text.strip() or not re.fullmatch('[가-힣a-zA-Z0-9 ·,.!?-]+',opt.text):a.error('Provide 1–6 fonts and one simple caption')
    im=Image.open(opt.frame).convert('RGB')
    w,h=im.size
    if (w,h)!=(1280,720):a.error('Supply an uncaptioned 1280x720 frame')
    frames=Image.new('RGB',(640,402*len(opt.fonts)),'#102123')
    draw=ImageDraw.Draw(frames)
    buffer=io.BytesIO()
    im.save(buffer,format='PNG')
    for j,file in enumerate(opt.fonts):
        face=check(file,opt.text,opt.size)
        width=face.getlength(opt.text)
        x=(w-width)/2 if opt.x=='center' else int(opt.x)
        if x<0 or x+width+4>w or opt.y<0 or opt.y+face.getbbox(opt.text)[3]+4>h:raise ValueError('Caption clipped: '+file)
        pos='(w-tw)/2' if opt.x=='center' else str(int(x))
        font=font_path(file).replace(':',r'\:')
        filt=f"drawtext=fontfile='{font}':text='{opt.text}':fontsize={opt.size}:x={pos}:y={opt.y}:fontcolor=white:shadowcolor=black:shadowx=2:shadowy=3"
        out=sp.check_output(['ffmpeg','-v','error','-i','pipe:0','-vf',filt,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],input=buffer.getvalue())
        frame=Image.frombytes('RGB',(w,h),out)
        frames.paste(frame.resize((640,360),Image.Resampling.LANCZOS),(0,j*402+42))
        draw.text((16,j*402+9),f'{j+1:02}   {face.getname()[0]}   /   {opt.size}px',fill='white',font=ImageFont.truetype('malgun.ttf',16))
    with open('font-preview.jpg','xb') as f:frames.save(f,format='JPEG',quality=96)
if __name__=='__main__':main()

