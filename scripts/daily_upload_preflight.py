"""Generalized private YouTube approval preflight. Does not call YouTube.
The upload function remains disabled until durable reservation and live review are wired.
"""
import argparse, hashlib, json, re
from pathlib import Path
from youtube_pilot import load_metadata,sha256

def preflight(package,approval_path,expected_channel):
    meta=load_metadata(package/"youtube.json");cid=meta["content_id"]
    if not re.fullmatch(r"news-[a-f0-9]{16}",cid):raise ValueError("invalid content ID")
    review=json.loads((package/"review.json").read_text())
    if review.get("fixture") is not False or review.get("status")!="REVIEW_REQUIRED" or review.get("id")!=cid:raise ValueError("fixture/invalid candidate")
    video=package/(cid+".mp4")
    if not video.is_file() or not 0<video.stat().st_size<=100*1024*1024:raise ValueError("invalid MP4")
    approved=json.loads(approval_path.read_text())
    required={"content_id","channel_id","privacy","semantic_review","visual_audio_review","approved","sha256"}
    if set(approved)!=required or approved["content_id"]!=cid or approved["channel_id"]!=expected_channel or approved["privacy"]!="private" or any(approved[k] is not True for k in ("semantic_review","visual_audio_review","approved")):raise ValueError("approval mismatch")
    paths=["article.json","youtube.json","storyboard.json","review.json","render-report.json","media-qa.json",video.name]
    if approved["sha256"]!={p:sha256(package/p) for p in paths}:raise ValueError("digest mismatch")
    render=json.loads((package/"render-report.json").read_text())
    if render.get("id")!=cid or render.get("fixture") is not False or render.get("audio")!="supertonic-3":raise ValueError("audio/render review missing")
    media=json.loads((package/"media-qa.json").read_text(encoding="utf-8"))
    storyboard=json.loads((package/"storyboard.json").read_text(encoding="utf-8"))
    if (media.get("status")!="TECHNICAL_PASS" or media.get("publish") is not False
        or media.get("narration_text_match") is not True or storyboard.get("id")!=cid
        or media.get("scene_count")!=len(storyboard.get("scenes",[])) or media.get("scene_count")!=5):
        raise ValueError("technical media review missing")
    return {"id":cid,"channel":expected_channel,"privacy":"private","video_sha256":sha256(video),"status":"PREFLIGHT_ONLY"}

def upload(*args,**kwargs):
    raise RuntimeError("BLOCKED: durable cross-runner reservation and approved live test required")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("package",type=Path);p.add_argument("approval",type=Path);p.add_argument("--channel",required=True);a=p.parse_args()
    print(json.dumps(preflight(a.package,a.approval,a.channel)))
