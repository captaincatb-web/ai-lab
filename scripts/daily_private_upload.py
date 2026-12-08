"""Daily private uploader, independent of the old fixed-artifact pilot.
No public publishing. Durable create-only GitHub receipt precedes one API attempt.
A failed/uncertain reservation or upload must never be retried automatically.
"""
import argparse,base64,json,os,re,subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from daily_upload_preflight import preflight
from youtube_pilot import load_metadata,payload
from youtube_cloud import authenticate,CHANNEL

REPO="captaincatb-web/ai-lab"

class ReceiptStore:
    def __init__(self,repo=REPO):
        if repo!=REPO:raise ValueError("repository mismatch")
        self.repo=repo
    def _put(self,cid,record,sha=None):
        if re.fullmatch(r"news-[a-f0-9]{16}",cid): path=f"production/receipts/{cid}.json"
        elif re.fullmatch(r"day-[0-9]{4}-[0-9]{2}-[0-9]{2}",cid): path=f"production/private-upload-days/{cid}.json"
        else: raise ValueError("invalid reservation key")
        encoded=base64.b64encode(json.dumps(record,ensure_ascii=False).encode()).decode()
        cmd=["gh","api","--method","PUT",f"repos/{self.repo}/contents/{path}",
             "-f","message=Daily private upload receipt: "+record["status"],"-f","branch=main","-f","content="+encoded]
        if sha:cmd+=["-f","sha="+sha]
        result=subprocess.run(cmd,check=True,capture_output=True,text=True)
        blob=json.loads(result.stdout)["content"]["sha"]
        if not re.fullmatch(r"[a-f0-9]{40}",blob):raise ValueError("receipt SHA")
        return blob
    def reserve(self,cid,record):
        # No prior blob SHA: GitHub must reject if the receipt already exists.
        return self._put(cid,record)
    def finish(self,cid,record,sha):
        return self._put(cid,record,sha)
def target_and_no_duplicate(api,metadata,day):
    channels=api.channels().list(part="contentDetails",mine=True).execute(num_retries=0)["items"]
    if len(channels)!=1 or channels[0]["id"]!=CHANNEL:raise ValueError("target channel mismatch")
    playlist=channels[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    token=None
    for _ in range(4):
        page=api.playlistItems().list(part="snippet,contentDetails",playlistId=playlist,maxResults=50,pageToken=token).execute(num_retries=0)
        for item in page["items"]:
            sn=item["snippet"]
            for stamp in (sn["publishedAt"],item["contentDetails"].get("videoPublishedAt")):
                if stamp and datetime.fromisoformat(stamp.replace("Z","+00:00")).astimezone(ZoneInfo("Asia/Seoul")).date()>=day:
                    raise ValueError("same-day video exists")
            desc=sn.get("description","")
            if sn["title"]==metadata["title"] or metadata["content_id"] in desc or metadata["source"].rstrip("/") in desc:
                raise ValueError("matching video exists")
        token=page.get("nextPageToken")
        if not token:return
    raise ValueError("duplicate search incomplete")

def private_readback(api,vid,metadata):
    rows=api.videos().list(part="snippet,status",id=vid).execute(num_retries=0)["items"]
    return len(rows)==1 and rows[0].get("id")==vid and rows[0]["snippet"]["channelId"]==CHANNEL and rows[0]["snippet"]["title"]==metadata["title"] and rows[0]["status"]["privacyStatus"]=="private" and rows[0]["status"].get("uploadStatus") not in {"failed","rejected","deleted"}

def send_once(info,metadata,media,reserve,send,finish,run_id,readback=None,*,reserve_day=None,day=None):
    if info.get("privacy")!="private" or metadata.get("privacyStatus")!="private":raise ValueError("private only")
    cid=info["id"]
    if cid!=metadata["content_id"]:raise ValueError("content ID mismatch")
    record={"status":"ATTEMPT_RESERVED","content_id":cid,"run_id":run_id,"video_sha256":info["video_sha256"]}
    if reserve_day is not None:
        if not day or not reserve_day("day-"+day.isoformat(),dict(record,date_kst=day.isoformat())):
            raise ValueError("daily reservation not established")
    receipt=reserve(cid,record)
    if not receipt:raise ValueError("reservation not established")
    response=send(metadata,media)
    vid=response.get("id","")
    if not isinstance(vid,str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}",vid) or response.get("status",{}).get("privacyStatus")!="private":
        raise ValueError("uncertain result; inspect Studio")
    # Do not expose video ID in public repository. The reserved receipt blocks replay
    # even if the completion write fails.
    if readback is not None and not readback(vid,metadata):
        raise ValueError("private readback unconfirmed; inspect Studio")
    record=dict(record,status="UPLOAD_VERIFIED" if readback is not None else "UPLOAD_RETURNED",privacy="private")
    finish(cid,record,receipt)
    return record
def live(package,approval_path):
    if os.getenv("GITHUB_REF")!="refs/heads/main" or os.getenv("GITHUB_RUN_ATTEMPT")!="1" or os.getenv("AI_LAB_PRIVATE_UPLOAD_ENABLED")!="true" or os.getenv("GITHUB_REPOSITORY")!=REPO:
        raise ValueError("private daily upload not enabled")
    info=preflight(package,approval_path,CHANNEL)
    meta=load_metadata(package/"youtube.json")
    video=package/(info["id"]+".mp4")
    from googleapiclient.http import MediaFileUpload
    kst=ZoneInfo("Asia/Seoul")
    day=datetime.now(kst).date()
    article=json.loads((package/"article.json").read_text(encoding="utf-8"))
    if article.get("published")!=day.strftime("%Y.%m.%d"):raise ValueError("package date mismatch")
    api=authenticate()
    target_and_no_duplicate(api,meta,day)
    store=ReceiptStore()
    def send(m,p):
        # Re-check exact bytes after authentication and reservation.
        from youtube_pilot import sha256
        if sha256(p)!=info["video_sha256"] or datetime.now(kst).date()!=day:raise ValueError("video or date changed")
        body=payload(m)
        body["snippet"]["description"]+="\n\n제작 ID: "+info["id"]
        return api.videos().insert(part="snippet,status",body=body,notifySubscribers=False,
            media_body=MediaFileUpload(str(p),mimetype="video/mp4",resumable=False)).execute(num_retries=0)
    return send_once(info,meta,video,store.reserve,send,store.finish,os.environ["GITHUB_RUN_ID"],readback=lambda vid,m: private_readback(api,vid,m),reserve_day=store.reserve,day=day)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("package",type=Path);p.add_argument("approval",type=Path)
    p.add_argument("--upload-private",action="store_true");a=p.parse_args()
    try:
        if a.upload_private: print(json.dumps(live(a.package,a.approval)))
        else: print(json.dumps(preflight(a.package,a.approval,CHANNEL)))
    except Exception as e:
        print("DAILY_PRIVATE_STOP "+type(e).__name__+"; if reserved, inspect Studio before any intervention")
        raise SystemExit(1)
