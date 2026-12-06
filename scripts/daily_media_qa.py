"""Technical post-render checks. Does not claim semantic or aesthetic judgment."""
import argparse, json, re, subprocess
from pathlib import Path
from render_shorts import probe

def measure(video):
    cmd=["ffmpeg","-hide_banner","-i",str(video),"-af","silencedetect=n=-35dB:d=0.35,volumedetect","-f","null","-"]
    raw=subprocess.run(cmd,capture_output=True,text=True,check=True).stderr
    silences=[float(x) for x in re.findall(r"silence_duration:\s*([0-9.]+)",raw)]
    peak=re.search(r"max_volume:\s*(-?[0-9.]+) dB",raw)
    mean=re.search(r"mean_volume:\s*(-?[0-9.]+) dB",raw)
    if not peak or not mean:raise ValueError("audio missing")
    return {"max_silence_at_minus35dB":max(silences,default=0),"peak_dBFS":float(peak[1]),"mean_dBFS":float(mean[1])}

def failures(m):
    return [k for k,bad in (("silence",m["max_silence_at_minus35dB"]>0.65),("peak",m["peak_dBFS"]>-.5),("mean",not -30<=m["mean_dBFS"]<=-10)) if bad]

def check(package):
    story=json.loads((package/"storyboard.json").read_text())
    report=json.loads((package/"render-report.json").read_text())
    video=package/(story["id"]+".mp4")
    info=probe(video)
    v=next(x for x in info["streams"] if x["codec_type"]=="video")
    a=next(x for x in info["streams"] if x["codec_type"]=="audio")
    length=float(info["format"]["duration"])
    if (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],a["codec_name"])!=(1080,1920,"30/1","h264","aac"):raise ValueError("media format")
    if not 10<=length<=60 or report["id"]!=story["id"] or report["safe_zone"]!=[60,130,900,1220]:raise ValueError("media report")
    if len(report["scenes"])!=len(story["scenes"]) or not all((package/f"safe-overlay-{i+1}.png").exists() for i in range(len(story["scenes"]))):raise ValueError("scene QA missing")
    metrics=measure(video)
    issues=failures(metrics)
    diagnostic={**metrics,"failures":issues,"thresholds":{"max_silence_seconds":0.65,"max_peak_dBFS":-0.5,"mean_dBFS_range":[-30,-10]}}
    (package/"audio-qa-diagnostic.json").write_text(json.dumps(diagnostic,indent=2))
    print("AUDIO_QA_MEASURED "+json.dumps(diagnostic),flush=True)
    if issues:raise ValueError("audio QA threshold: "+",".join(issues))
    cues=report.get("cues",[])
    if not cues or not (package/"captions.srt").is_file():raise ValueError("narration captions missing")
    for i,s in enumerate(story["scenes"]):
        parts=[c["text"] for c in cues if c["scene"]==i]
        if " ".join(parts)!=" ".join(s["voice"].split()) or any(len(p)>20 or "\n" in p for p in parts):raise ValueError("caption mismatch")
    for a,b in zip(cues,cues[1:]):
        if abs(a["end_seconds"]-b["start_seconds"])>0.001:raise ValueError("caption gap")
    result={"caption_count":len(cues),"narration_text_match":True,"status":"TECHNICAL_PASS","duration_seconds":length,**metrics,"scene_count":len(story["scenes"]),"semantic_review":"separate required","visual_review":"separate required","publish":False}
    (package/"media-qa.json").write_text(json.dumps(result,indent=2))
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("package",type=Path);a=p.parse_args()
    print("MEDIA_QA "+json.dumps(check(a.package)))
