"""YouTube safe-area animated renderer; fixture and reviewed candidate only. No publishing."""
import argparse,json,math,re,subprocess,tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from render_shorts import probe,duration,run
from urllib.parse import urlsplit

W,H,FPS=1080,1920,30
SAFE=(60,130,900,1220)
FONT="/usr/share/fonts/truetype/nanum/NanumGothic"
def fit(d,text,rect,maximum=76,minimum=32,bold=True,spacing=12):
    x,y,r,b=rect
    for size in range(maximum,minimum-1,-2):
        f=ImageFont.truetype(FONT+("Bold" if bold else "")+".ttf",size)
        lines=[]
        for part in text.split("\n"):
            line=""
            for ch in part:
                if line and d.textlength(line+ch,font=f)>r-x-4:
                    lines.append(line.rstrip());line=ch.lstrip()
                else:line+=ch
            lines.append(line.rstrip())
        msg="\n".join(lines)
        box=d.multiline_textbbox((x,y),msg,font=f,spacing=spacing)
        if box[0]>=x and box[2]<=r and box[3]<=b:
            return msg,f,box
    raise ValueError("text outside safe box")
def put(d,text,rect,size,color,minimum=32,bold=True):
    msg,f,box=fit(d,text,rect,size,minimum,bold)
    d.multiline_text(rect[:2],msg,font=f,fill=color,spacing=12)
    if not (SAFE[0]<=box[0]<=box[2]<=SAFE[2] and SAFE[1]<=box[1]<=box[3]<=SAFE[3]):
        raise ValueError("unsafe text")
def put_key(d,text,rect,maximum,color):
    # Avoid an orphan syllable on a second line: the headline/key must fit one line.
    x,y,r,b=rect
    for size in range(maximum,51,-2):
        f=ImageFont.truetype(FONT+"Bold.ttf",size)
        box=d.textbbox((x,y),text,font=f)
        if box[0]>=x and box[2]<=r and box[3]<=b and "\n" not in text:
            d.text((x,y),text,font=f,fill=color)
            if not (SAFE[0]<=box[0]<=box[2]<=SAFE[2] and SAFE[1]<=box[1]<=box[3]<=SAFE[3]):raise ValueError("unsafe key")
            return
    raise ValueError("main key must be shorter")

def split_cues(text,max_chars=20):
    # Preserve all spoken words and punctuation; split on word boundaries only.
    words=text.split()
    result=[];line=""
    for word in words:
        if len(word)>max_chars:raise ValueError("caption word too long")
        candidate=(line+" "+word).strip()
        if line and len(candidate)>max_chars:
            result.append(line);line=word
        else:line=candidate
    if line:result.append(line)
    if " ".join(result)!=" ".join(words):raise ValueError("caption text lost")
    return result

def put_caption(d,text):
    # One line, no arbitrary syllable break; readable minimum font.
    for size in range(54,37,-2):
        f=ImageFont.truetype(FONT+"Bold.ttf",size)
        box=d.textbbox((86,1000),text,font=f)
        if box[0]>=86 and box[2]<=878 and box[3]<=1110:
            d.text((86,1000),text,font=f,fill="#f4f8ff");return
    raise ValueError("caption too wide; shorten phrase")

def frame(s,i,n,t,seconds,prior,total,host,fixture=False,overlay=False):
    im=Image.new("RGB",(W,H),"#0b1523");d=ImageDraw.Draw(im)
    for x in range(0,W,90):d.line((x,0,x,H),fill="#101e30")
    for y in range(0,H,90):d.line((0,y,W,y),fill="#101e30")
    mint="#57e3c1";blue="#82b4ff";white="#f4f8ff"
    accent=[mint,blue,mint,blue,mint][i%5]
    put(d,"AI LAB  /  TODAY BRIEF",(64,132,890,188),40,white,32)
    d.rounded_rectangle((64,192,896,208),8,fill="#26384e")
    right=64+int(832*min(1,(prior+t)/total))
    if right>64:d.rectangle((64,192,right,208),fill=mint)
    if fixture:put(d,"가상 시험 · 발행 금지",(64,218,896,262),32,"#f9b76b",28)
    else:put(d,f"AI NEWS  /  {i+1:02d}",(64,218,896,262),34,"#91a5bf",30)
    p=min(1,max(0,t/.65));ease=1-(1-p)**3
    y=300+int(36*(1-ease))
    if "caption" in s:
        put(d,s["title"],(64,y+18,896,y+180),66,white,42)
        key=s["subtitle"]
        put_key(d,key,(64,y+200,896,825),200 if len(key)<=8 else 112,accent)
        d.line((64,850,896,850),fill="#37506c",width=2)
    else:
        d.rounded_rectangle((64,y,896,840),28,fill="#14263a",outline="#2b465f",width=2)
        d.rectangle((64,y,73,840),fill=accent)
        put(d,s["title"],(94,y+42,870,y+240),86,white,38)
        d.line((94,y+248,866,y+248),fill="#37506c",width=2)
        put(d,s["subtitle"],(94,y+278,870,818),60,accent,34)
    put(d,"SOURCE  "+host,(64,902,896,942),32,"#9fb2c8",26,False)
    d.rounded_rectangle((64,952,896,1120),20,fill="#192c42")
    d.rectangle((64,952,73,1120),fill=accent)
    # Scene-level narration cue, not claimed as word-level alignment.
    put_caption(d,s.get("spoken_cue",s.get("caption",s["voice"])))
    put(d,f"BRIEF  {i+1}/{n}",(64,1152,890,1208),32,mint,28)
    if overlay:
        mask=Image.new("RGBA",(W,H));m=ImageDraw.Draw(mask)
        m.rectangle((0,0,W,129),fill=(255,80,80,75))
        m.rectangle((901,130,W,H),fill=(255,80,80,75))
        m.rectangle((0,1221,W,H),fill=(255,80,80,75))
        m.rectangle(SAFE,outline=(80,255,170,255),width=4)
        im=Image.alpha_composite(im.convert("RGBA"),mask).convert("RGB")
    return im

def trim_edges(src,dst):
    # Remove only leading/trailing silence, never interior pauses or words.
    analysis=subprocess.run(["ffmpeg","-hide_banner","-i",str(src),"-af","silencedetect=n=-45dB:d=0.12","-f","null","-"],capture_output=True,text=True,check=True).stderr
    starts=[float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)",analysis)]
    ends=[float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)",analysis)]
    length=duration(src)
    begin=max(0,ends[0]-.035) if starts and ends and starts[0]<.03 else 0
    end=min(length,starts[-1]+.045) if starts and ends and ends[-1]>=length-.06 else length
    if end-begin<.5:raise ValueError("empty speech")
    run("ffmpeg","-v","error","-y","-i",src,"-ss",f"{begin:.6f}","-t",f"{end-begin:.6f}","-c:a","pcm_s16le",dst)

def main():
    p=argparse.ArgumentParser();p.add_argument("package",type=Path);p.add_argument("--model-dir",type=Path,required=True);p.add_argument("--voice",choices=["M1","F1"],default="M1");a=p.parse_args()
    doc=json.loads((a.package/"storyboard.json").read_text())
    fixture=doc["status"]=="fixture"
    if doc["status"] not in ("fixture","candidate","reviewed_script_only") or not re.fullmatch(r"news-[a-f0-9]{16}",doc["id"]):raise ValueError("storyboard")
    scenes=doc["scenes"]
    if not 1<=len(scenes)<=6:raise ValueError("scene count")
    host=urlsplit(doc["source"]).hostname
    if host not in ("openai.com","blog.google","www.openai.com","www.blog.google"):raise ValueError("source")
    from supertonic import TTS
    engine=TTS(model="supertonic-3",model_dir=str(a.model_dir),auto_download=False)
    style=engine.get_voice_style(voice_name=a.voice)
    cues=[];scene_reports=[]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for i,s in enumerate(scenes):
            if any(not isinstance(s[k],str) or not 1<=len(s[k])<=240 for k in ("title","subtitle","voice")):raise ValueError("scene")
            parts=split_cues(s["voice"])
            if not parts:raise ValueError("empty narration")
            scene_reports.append({"scene":i+1,"voice_seconds":0,"scene_seconds":0,"cue_count":len(parts)})
            for part in parts:
                k=len(cues)
                voice=part.replace("AI LAB","에이아이 랩").replace("NIST","니스트").replace("AI","에이아이").replace("GPT","지피티")
                wav,_=engine.synthesize(text=voice,voice_style=style,lang="ko",speed=1.05)
                raw=root/f"{k}-raw.wav";audio=root/f"{k}.wav"
                engine.save_audio(wav,str(raw));trim_edges(raw,audio);dur=duration(audio)
                if not .5<=dur<=25:raise ValueError("voice duration")
                count=math.ceil((dur+.04)*FPS)
                cues.append({"scene":i,"text":part,"frames":count,"voice_seconds":dur})
                scene_reports[i]["voice_seconds"]+=dur
                scene_reports[i]["scene_seconds"]+=count/FPS
        total=sum(c["frames"] for c in cues)/FPS
        if not 10<=total<=60:raise ValueError("video duration")
        prior=0;scene_prior=0;last_scene=-1
        for k,cue in enumerate(cues):
            i=cue["scene"];s=dict(scenes[i],spoken_cue=cue["text"])
            count=cue["frames"];seconds=count/FPS
            if i!=last_scene:scene_prior=0;last_scene=i
            cue["start_seconds"]=prior;cue["end_seconds"]=prior+seconds
            if scene_prior==0:
                frame(s,i,len(scenes),.7,seconds,prior,total,host,fixture,True).save(a.package/f"safe-overlay-{i+1}.png")
            cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","pipe:0","-i",str(root/f"{k}.wav"),"-af","loudnorm=I=-18:TP=-2:LRA=11,alimiter=limit=0.75:level=false,apad","-t",f"{seconds:.6f}","-c:v","libx264","-preset","ultrafast","-crf","23","-pix_fmt","yuv420p","-threads","2","-c:a","aac","-ar","48000","-ac","1",str(root/f"{k}.mp4")]
            proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
            try:
                for f in range(count):
                    # The graphic only animates at scene start, not every subtitle change.
                    elapsed=scene_prior+f/FPS
                    proc.stdin.write(frame(s,i,len(scenes),elapsed,seconds,prior-scene_prior,total,host,fixture).tobytes())
                proc.stdin.close()
                if proc.wait()!=0:raise RuntimeError("ffmpeg render failed")
            finally:
                if proc.poll() is None:proc.kill();proc.wait()
            prior+=seconds;scene_prior+=seconds
        listing=root/"concat.txt";listing.write_text("".join(f"file '{k}.mp4'\n" for k in range(len(cues))))
        video=a.package/(doc["id"]+".mp4")
        run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",listing,"-c","copy","-movflags","+faststart",video)
    def stamp(x):
        ms=round(x*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000)
        return f"{h:02}:{m:02}:{sec:02},{ms:03}"
    (a.package/"captions.srt").write_text("\n\n".join(f"{k+1}\n{stamp(c['start_seconds'])} --> {stamp(c['end_seconds'])}\n{c['text']}" for k,c in enumerate(cues))+"\n",encoding="utf-8")
    info=probe(video);v=next(x for x in info["streams"] if x["codec_type"]=="video");audio=next(x for x in info["streams"] if x["codec_type"]=="audio")
    actual=float(info["format"]["duration"])
    if (v["width"],v["height"])!=(W,H) or audio["codec_name"]!="aac" or not 10<=actual<=60:raise ValueError("media invalid")
    report={"id":doc["id"],"fixture":fixture,"audio":"supertonic-3","width":W,"height":H,"fps":FPS,"duration":actual,"safe_zone":SAFE,"profile":"youtube","sync":"phrase-level synthesized audio and exact narration captions","status":"FIXTURE_NOT_FOR_PUBLISH" if fixture else "REVIEW_REQUIRED","scenes":scene_reports,"cues":cues}
    (a.package/"render-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print("SAFE_RENDER_PASS "+json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main()
