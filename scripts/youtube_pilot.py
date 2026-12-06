"""Local OAuth pilot: review metadata, verify target channel, upload private only.
No credentials in GitHub, no scheduled upload, no retry on uncertain result.
"""
import argparse, hashlib, json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
STATE = (Path(os.environ.get("LOCALAPPDATA", str(Path.home()/".config"))) / "ai-lab").resolve()
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]
TOKEN = STATE/"youtube-token.json"
CHANNEL = STATE/"youtube-channel.json"

def private_write(path, data, exclusive=False):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    flags=os.O_WRONLY|os.O_CREAT|(os.O_EXCL if exclusive else os.O_TRUNC)
    fd=os.open(path, flags, 0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2); f.flush(); os.fsync(f.fileno())

def load_metadata(path):
    doc=json.loads(path.read_text(encoding="utf-8"))
    assert set(doc)=={"content_id","title","description","tags","categoryId","privacyStatus","selfDeclaredMadeForKids","containsSyntheticMedia","source"}
    if not re.fullmatch(r"[a-z0-9-]+",doc["content_id"]): raise ValueError("Bad content ID")
    if doc["privacyStatus"]!="private" or doc["selfDeclaredMadeForKids"] is not False or doc["containsSyntheticMedia"] is not True:
        raise ValueError("Pilot requires private and declared synthetic media")
    if not 1<=len(doc["title"])<=100 or len(doc["description"].encode("utf-8"))>5000:
        raise ValueError("Metadata limits")
    if doc["source"] not in doc["description"]: raise ValueError("Missing source")
    if not isinstance(doc["tags"],list) or not all(isinstance(x,str) for x in doc["tags"]): raise ValueError("Invalid tags")
    return doc

def payload(doc):
    return {"snippet":{k:doc[k] for k in ("title","description","tags","categoryId")},
            "status":{k:doc[k] for k in ("privacyStatus","selfDeclaredMadeForKids","containsSyntheticMedia")}}

def service(creds):
    from googleapiclient.discovery import build
    return build("youtube","v3",credentials=creds,cache_discovery=False)

def channel(api):
    rows=api.channels().list(part="id,snippet",mine=True,maxResults=50).execute(num_retries=0).get("items",[])
    if len(rows)!=1: raise ValueError("Exactly one authorized channel required")
    return {"id":rows[0]["id"],"title":rows[0]["snippet"]["title"]}

def authorize(client_file):
    from google_auth_oauthlib.flow import InstalledAppFlow
    if client_file.resolve().is_relative_to(ROOT): raise ValueError("Store OAuth client file outside repository")
    flow=InstalledAppFlow.from_client_secrets_file(str(client_file),SCOPES)
    creds=flow.run_local_server(host="localhost",port=0,access_type="offline",prompt="consent")
    if not creds.refresh_token or not creds.has_scopes(SCOPES): raise ValueError("Required OAuth grants missing")
    ch=channel(service(creds))
    print("Authorized channel:",ch["title"],ch["id"])
    if input("Store authorization for this channel? Enter YES: ")!="YES": return
    private_write(TOKEN,json.loads(creds.to_json()))
    private_write(CHANNEL,ch)
    print("Authorization stored locally. No upload performed.")

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def upload(metadata, video, expected_channel, confirm_private):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.http import MediaFileUpload
    doc=load_metadata(metadata)
    if not confirm_private: raise ValueError("Explicit --confirm-private required")
    if not video.is_file() or video.suffix.lower()!=".mp4" or not 0<video.stat().st_size<=100*1024*1024:
        raise ValueError("Reviewed MP4 required (pilot size limit 100 MiB)")
    if video.name!=doc["content_id"]+".mp4": raise ValueError("Video and content ID mismatch")
    if not TOKEN.exists() or not CHANNEL.exists(): raise ValueError("Run authorize first")
    saved=json.loads(CHANNEL.read_text(encoding="utf-8"))
    if expected_channel!=saved["id"]: raise ValueError("Channel ID does not match saved authorization")
    creds=Credentials.from_authorized_user_file(str(TOKEN),SCOPES)
    if not creds.valid: creds.refresh(Request())
    api=service(creds)
    actual=channel(api)
    if actual["id"]!=expected_channel: raise ValueError("Wrong authenticated channel")
    digest=sha256(video)
    receipt=STATE/"receipts"/(doc["content_id"]+".json")
    if receipt.exists(): raise ValueError("Prior or uncertain upload attempt; verify YouTube Studio before any retry")
    print(json.dumps({"channel":actual,"video":video.name,"sha256":digest,"metadata":payload(doc)},ensure_ascii=False,indent=2))
    if input("After watching the video and reviewing metadata, enter UPLOAD PRIVATE: ")!="UPLOAD PRIVATE":
        print("Cancelled. No upload."); return
    record={"status":"ATTEMPT_STARTED","content_id":doc["content_id"],"sha256":digest,"channel":actual["id"]}
    private_write(receipt,record,exclusive=True)
    try:
        response=api.videos().insert(part="snippet,status",body=payload(doc),
            media_body=MediaFileUpload(str(video),mimetype="video/mp4",resumable=False)).execute(num_retries=0)
        video_id=response.get("id")
        if not isinstance(video_id,str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}",video_id): raise ValueError("Missing video ID")
        record.update(status="UPLOAD_RETURNED",video_id=video_id,privacy=response.get("status",{}).get("privacyStatus"))
        private_write(receipt,record)
        if record["privacy"]!="private": raise ValueError("Unexpected privacy; inspect Studio")
        print("PRIVATE_UPLOAD_RETURNED https://www.youtube.com/watch?v="+video_id)
        print("Check processing and privacy in YouTube Studio before publishing.")
    except Exception:
        print("Upload result uncertain or failed. Do not retry; inspect YouTube Studio and local receipt.",file=sys.stderr)
        raise SystemExit(1)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("authorize");a.add_argument("--client-file",type=Path,required=True)
    a=sub.add_parser("preview");a.add_argument("--metadata",type=Path,required=True)
    a=sub.add_parser("upload");a.add_argument("--metadata",type=Path,required=True);a.add_argument("--video",type=Path,required=True);a.add_argument("--channel-id",required=True);a.add_argument("--confirm-private",action="store_true")
    args=p.parse_args()
    try:
        if args.cmd=="authorize": authorize(args.client_file)
        elif args.cmd=="preview": print(json.dumps(payload(load_metadata(args.metadata)),ensure_ascii=False,indent=2))
        else: upload(args.metadata,args.video,args.channel_id,args.confirm_private)
    except Exception as exc:
        # Do not print arbitrary OAuth/API error bodies or credentials.
        print("Pilot stopped: "+type(exc).__name__,file=sys.stderr)
        if isinstance(exc,ValueError) and not exc.__class__.__module__.startswith("google"): print(str(exc) if len(str(exc))<180 and "token" not in str(exc).lower() else "Check configuration.")
        sys.exit(1)
if __name__=="__main__": main()
