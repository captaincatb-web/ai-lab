"""Approved artifact, cloud-only private upload. Never prints credentials or video IDs."""
import argparse, hashlib, json, os, re, sys, zipfile
from pathlib import Path
from youtube_pilot import SCOPES, channel, service, load_metadata, payload, sha256

ID="news-4f74d0be62886077"
CHANNEL="UCE8RDFdm2pDrl_NDnenSH0A"
ZIP_SHA="1b479ce8af86633a01154cb07fbda4f23132ee777f3c4a38b837972e72845c58"
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"production"/(ID+".youtube.json")
APPROVAL=ROOT/"production/youtube-cloud-approval.json"
VIDEO=Path("cloud-video")/(ID+".mp4")

def approval():
    expected={"content_id":ID,"artifact_id":15972113940,"archive_sha256":ZIP_SHA,"channel_id":CHANNEL,"privacy":"private","approved":True}
    if json.loads(APPROVAL.read_text(encoding="utf-8"))!=expected:
        raise ValueError("Approval mismatch")
    return load_metadata(META)

def prepare():
    approval()
    archive=Path("review.zip")
    if sha256(archive)!=ZIP_SHA: raise ValueError("Archive digest mismatch")
    VIDEO.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        members=[m for m in z.infolist() if m.filename==ID+".mp4"]
        if len(members)!=1 or not 0<members[0].file_size<=100*1024*1024: raise ValueError("Invalid artifact")
        VIDEO.write_bytes(z.read(members[0]))
    print("ARTIFACT_VERIFIED")

def authenticate():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    data=json.loads(os.environ["YOUTUBE_OAUTH_JSON"])
    required={"client_id","client_secret","refresh_token"}
    if set(data)!=required or not all(isinstance(data[k],str) and data[k] and "\n" not in data[k] and "\r" not in data[k] for k in required):
        raise ValueError("Invalid credential format")
    for k in required: print("::add-mask::"+data[k],flush=True)
    creds=Credentials(token=None,refresh_token=data["refresh_token"],client_id=data["client_id"],client_secret=data["client_secret"],token_uri="https://oauth2.googleapis.com/token",scopes=SCOPES)
    creds.refresh(Request())
    if not creds.token: raise ValueError("Missing access token")
    print("::add-mask::"+creds.token,flush=True)
    api=service(creds)
    if channel(api)["id"]!=CHANNEL: raise ValueError("Wrong channel")
    return api

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["prepare","check","upload"])
    a=p.parse_args()
    if a.mode=="prepare": prepare();return
    doc=approval()
    if os.environ.get("GITHUB_RUN_ATTEMPT")!="1": raise ValueError("Reruns are blocked")
    if not VIDEO.is_file(): raise ValueError("Missing verified video")
    api=authenticate()
    if a.mode=="check": print("CHANNEL_VERIFIED");return
    from googleapiclient.http import MediaFileUpload
    if os.environ.get("UPLOAD_RESERVED")!="true": raise ValueError("Missing reservation")
    response=api.videos().insert(part="snippet,status",body=payload(doc),notifySubscribers=False,media_body=MediaFileUpload(str(VIDEO),mimetype="video/mp4",resumable=False)).execute(num_retries=0)
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}",str(response.get("id",""))) or response.get("status",{}).get("privacyStatus")!="private":
        raise ValueError("Uncertain upload result")
    print("PRIVATE_UPLOAD_RETURNED; inspect YouTube Studio for processing and video.")

if __name__=="__main__":
    try: main()
    except Exception as exc:
        print("Cloud pilot stopped: "+type(exc).__name__+"; do not retry an attempted upload before checking Studio.",file=sys.stderr)
        sys.exit(1)
