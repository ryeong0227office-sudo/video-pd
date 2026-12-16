"""Build a local four-season page, never upload."""
import argparse,html,json,re,shutil,subprocess
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument('film',type=Path)
p.add_argument('cover',type=Path)
p.add_argument('directory',type=Path)
choice=p.add_mutually_exclusive_group(required=True)
choice.add_argument('--copy',type=Path)
choice.add_argument('--hallasan',action='store_true')
p.add_argument('--disclosure',default='AI로 재현한 풍경')
p.add_argument('--release',action='store_true')
a=p.parse_args()
values=dict(title='한라산의 사계',place='제주 한라산',region='JEJU ISLAND / KOREA',brand='HALLASAN',closing='다음 계절에도, 우리 여기서 만나요.')
if a.copy:
 data=json.loads(a.copy.read_text(encoding='utf-8-sig'))
 if set(data)!=set(values) or not all(isinstance(v,str) and v.strip() for v in data.values()):raise ValueError('Supply title, place, region, brand, closing')
 values=data
meta=a.film.with_suffix('.json')
if meta.is_file() and json.loads(meta.read_text(encoding='utf-8-sig'))['place']!=values['place']:
 raise ValueError('Video and page locations differ')
if not a.disclosure.strip():raise ValueError('Missing source label')
values['disclosure']=a.disclosure
values['status']='40초 · 사계절 영상' if a.release else '검토용 시안'
source=Path(__file__).with_name('seasons.html').read_text(encoding='utf8')
page=re.sub(r'{{(\w+)}}',lambda m:html.escape(values[m[1]]),source)
f=a.film.resolve(strict=True)
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
if f.suffix.lower()!='.mp4' or {s['codec_name'] for s in streams}!={'aac','h264'} or any(abs(float(s['duration'])-40)>.1 for s in streams):raise ValueError('Requires 40s H264/AAC MP4')
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
with Image.open(a.cover) as im:
 cover=im.convert('RGB')
cover.info.clear()
a.directory.mkdir(exist_ok=False)
cover.save(a.directory/'cover.jpg',quality=94)
shutil.copyfile(f,a.directory/'film.mp4')
(a.directory/'index.html').write_text(page,encoding='utf8')
print('Local only:',a.directory)


