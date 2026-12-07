"""Stage a single date-keyed, source-reviewed daily package; never publish."""
import argparse,datetime as dt,hashlib,json
from pathlib import Path
from zoneinfo import ZoneInfo
from daily_content import stage
from daily_editorial_quality import check_presentation,check_review
from news_pipeline import ROOT,parse_date

def load_queue(path,now=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    day=now.astimezone(ZoneInfo("Asia/Seoul")).date().isoformat()
    d=json.loads(path.read_text(encoding="utf-8"))
    if set(d)!={"date_kst","source","editor","reviewed_at","review_note"}:raise ValueError("queue schema")
    if d["date_kst"]!=day or path.name!=day+".json":raise ValueError("queue day mismatch")
    if d["source"].get("fixture") is not False:raise ValueError("fixture blocked")
    source_date=parse_date(d["source"]["date"])
    if not dt.timedelta(0)<=now-source_date<=dt.timedelta(days=14):raise ValueError("source age")
    reviewed=parse_date(d["reviewed_at"])
    if not dt.timedelta(0)<=now-reviewed<=dt.timedelta(hours=24):raise ValueError("review time")
    if not isinstance(d["review_note"],str) or len(d["review_note"])<20:raise ValueError("source review note")
    check_presentation(d["source"],d["editor"].get("presentation"))
    check_review(d["editor"].get("editorial_review"))
    cid="news-"+hashlib.sha256(d["source"]["url"].encode()).hexdigest()[:16]
    for other in path.parent.glob("*.json"):
        if other==path:continue
        old=json.loads(other.read_text(encoding="utf-8"))
        if old.get("source",{}).get("url")==d["source"]["url"]:raise ValueError("queue source duplicate")
    return d,cid

def main():
    p=argparse.ArgumentParser();p.add_argument("queue",type=Path);p.add_argument("--out",type=Path,required=True);p.add_argument("--render-existing",action="store_true");a=p.parse_args()
    d,cid=load_queue(a.queue)
    report=stage(d["source"],d["editor"],a.out,day=d["date_kst"].replace("-","."),render_existing=a.render_existing)
    assert report["id"]==cid and report["publish"] is False
    print("DAILY_QUEUE_STAGED "+json.dumps({"id":cid,"date":d["date_kst"],"status":"REVIEW_REQUIRED","api_calls":0,"published":False,"site_candidate":not a.render_existing}))
if __name__=="__main__":main()
