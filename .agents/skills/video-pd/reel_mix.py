"""Center a landscape film on a blurred reel canvas. Optional synced foley."""
import argparse, subprocess, json
from pathlib import Path

def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)]))["streams"]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("preview",type=Path)
    p.add_argument("--foley",type=Path)
    p.add_argument("--gain",type=float,default=.42)
    a=p.parse_args()
    if a.preview.exists() or a.preview.suffix.lower()!=".mp4" or not 0<=a.gain<=1:
        p.error("Choose a new MP4 path and gain between 0 and 1")
    streams=probe(a.source)
    v=next(s for s in streams if s["codec_type"]=="video")
    if v["width"]<=v["height"]:
        p.error("Use a landscape source, not a finished reel")
    dur=float(v["duration"])
    has_audio=any(s["codec_type"]=="audio" for s in streams)
    cmd=["ffmpeg","-v","error","-n","-i",str(a.source)]
    vf=("[0:v:0]split[a][b];[a]scale=180:320:force_original_aspect_ratio=increase,crop=180:320,"
        "gblur=sigma=14:steps=3,eq=brightness=-0.06:saturation=0.78,drawbox=color=black@0.35:t=fill,"
        "scale=1080:1920,setsar=1[bg];[b]scale=1080:-2:flags=lanczos,setsar=1[fg];"
        "[bg][fg]overlay=0:(H-h)/2,format=yuv420p[out]")
    audio=["-map","0:a:0?"]
    if a.foley:
        cmd+=["-i",str(a.foley)]
        vf+=f";[1:a:0]volume={a.gain},apad,atrim=duration={dur}[fx]"
        audio=["-map","[fx]"]
        if has_audio:
            vf+=";[0:a:0]volume=0.92[m];[m][fx]amix=inputs=2:normalize=0,alimiter=limit=0.94:level=0:latency=1[mix]"
            audio=["-map","[mix]"]
    subprocess.run(cmd+["-filter_complex",vf,"-map","[out]",*audio,"-map_metadata","-1","-t",str(dur),
                   "-c:a","aac","-b:a","192k","-c:v","libx264","-threads","4","-preset","veryfast",
                   "-crf","17","-movflags","+faststart",str(a.preview)],check=True)
    result=probe(a.preview)
    if any(abs(float(t["duration"])-dur)>.1 for t in result):
        raise ValueError("Check stream durations")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(a.preview),"-f","null","-"],check=True)
    print("Decoded",dur,"seconds")
if __name__=="__main__":
    main()
