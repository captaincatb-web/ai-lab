"""Render a reviewed storyboard to a narrated vertical MP4; no publishing."""
import argparse, json, math, subprocess, re, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from supertonic import TTS

def run(*args):
    subprocess.run(list(map(str,args)),check=True)
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(path)],text=True))
def duration(path):
    return float(probe(path)["format"]["duration"])
def draw_text(d, text, x, y, size, color, bold=True, width=840, spacing=20):
    fontpath="/usr/share/fonts/truetype/nanum/NanumGothic"+("Bold" if bold else "")+".ttf"
    while size>=30:
        font=ImageFont.truetype(fontpath,size)
        lines=[]
        for paragraph in text.split("\n"):
            line=""
            for word in paragraph.split():
                candidate=(line+" "+word).strip()
                if line and d.textlength(candidate,font=font)>width:
                    lines.append(line);line=word
                else: line=candidate
            lines.append(line)
        if len(lines)<=4 and all(d.textlength(a,font=font)<=width for a in lines): break
        size-=2
    d.multiline_text((x,y),"\n".join(lines),font=font,fill=color,spacing=spacing)
def render_frame(s, idx, count, out):
    im=Image.new("RGB",(1080,1920),"#101e20")
    d=ImageDraw.Draw(im)
    for x in range(0,1080,80): d.line((x,0,x,1920),fill="#172b2c")
    for y in range(0,1920,80): d.line((0,y,1080,y),fill="#172b2c")
    d.rounded_rectangle((72,130,295,210),radius=22,fill="#cbedad")
    draw_text(d,"AI LAB",96,151,44,"#102820",width=180)
    draw_text(d,f"TECH BRIEF / {idx+1:02d}",72,280,34,"#b5c8c0",False)
    d.line((72,350,1008,350),fill="#526963",width=2)
    draw_text(d,s["title"],72,440,92,"#f2f6ed",width=900)
    d.rounded_rectangle((72,840,1008,1290),radius=36,fill="#203c39",outline="#54776a",width=2)
    draw_text(d,s["subtitle"],115,905,58,"#e2f2d7",width=840)
    for k in range(count):
        x=72+int(k*936/count)
        d.rounded_rectangle((x,1350,x+int(936/count)-12,1366),radius=7,fill="#cbedad" if k<=idx else "#425a55")
    draw_text(d,"공식 발표 기반 · AI LAB 편집",72,1465,34,"#b5c8c0",False)
    draw_text(d,"AI LAB에서 원문과 핵심 뉴스 확인",72,1560,34,"#e0eddb",False)
    im.save(out)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("storyboard",type=Path)
    p.add_argument("--out",type=Path,default=Path("video-output"))
    p.add_argument("--model-dir",type=Path,required=True)
    p.add_argument("--voice",choices=["M1","F1"],default="M1")
    a=p.parse_args()
    doc=json.loads(a.storyboard.read_text(encoding="utf-8"))
    if doc["status"]!="reviewed_script_only" or not 1<=len(doc["scenes"])<=6: raise ValueError("Reviewed storyboard required")
    if not re.fullmatch(r"[a-z0-9-]+",doc["id"]): raise ValueError("Invalid ID")
    a.out.mkdir(parents=True,exist_ok=True)
    engine=TTS(model="supertonic-3",model_dir=str(a.model_dir),auto_download=False)
    style=engine.get_voice_style(voice_name=a.voice)
    timings=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for i,s in enumerate(doc["scenes"]):
            if not all(isinstance(s[k],str) and 0<len(s[k])<=240 for k in ("title","subtitle","voice")): raise ValueError("Invalid scene")
            text=s["voice"].replace("NIST","니스트").replace("AI LAB","에이아이 랩").replace("AI","에이아이")
            wav,_=engine.synthesize(text=text,voice_style=style,lang="ko",speed=1.05)
            raw=root/f"{i}.wav"
            engine.save_audio(wav,str(raw))
            dur=duration(raw)
            if not 0.5<=dur<=25: raise ValueError("Unexpected voice duration")
            seconds=max(float(s["seconds"]),math.ceil((dur+0.4)*30)/30)
            if seconds>25: raise ValueError("Scene too long")
            timings.append({"scene":i+1,"voice_seconds":round(dur,2),"scene_seconds":round(seconds,2)})
            img=root/f"{i}.png";render_frame(s,i,len(doc["scenes"]),img)
            run("ffmpeg","-v","error","-y","-loop","1","-framerate","30","-i",img,"-i",raw,
                "-vf","scale=1080:1920,setsar=1","-af","apad,loudnorm=I=-16:TP=-1.5:LRA=11",
                "-t",f"{seconds:.6f}","-c:v","libx264","-preset","fast","-crf","22","-pix_fmt","yuv420p",
                "-threads","2","-c:a","aac","-b:a","128k","-ar","48000","-ac","1",root/f"{i}.mp4")
        listing=root/"concat.txt"
        listing.write_text("".join(f"file '{i}.mp4'\n" for i in range(len(doc["scenes"]))),encoding="utf-8")
        video=a.out/f"{doc['id']}.mp4"
        run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",listing,"-c","copy","-movflags","+faststart",video)
    info=probe(video)
    v=next(x for x in info["streams"] if x["codec_type"]=="video")
    audio=next(x for x in info["streams"] if x["codec_type"]=="audio")
    total=float(info["format"]["duration"])
    if (v["width"],v["height"])!=(1080,1920) or audio["codec_name"]!="aac" or not 10<=total<=60: raise ValueError("Final media validation failed")
    report={"id":doc["id"],"duration":total,"width":v["width"],"height":v["height"],"video_codec":v["codec_name"],"audio_codec":audio["codec_name"],"voice":a.voice,"engine":"supertonic-3","scenes":timings,"status":"REVIEW_REQUIRED","source":doc["source"]}
    (a.out/"render-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("VIDEO_RENDER_PASS "+json.dumps(report,ensure_ascii=False))
if __name__=="__main__": main()
