"""Emit public, metadata-only request envelopes. Never reads keys or calls models."""
import argparse,hashlib,json,os,re
from pathlib import Path
ROUTES={"groq-smoke":"groq","llm-free-test-20261206":"both","llm-router-pilot":"both","news-pilot":"groq","news-pipeline":"groq"}
def canonical(d):return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def envelope(route,run,revision,mode):
    if route not in ROUTES or not re.fullmatch(r"[0-9]+",run) or not re.fullmatch(r"[a-f0-9]{40}",revision) or mode not in {"fixture","request"}:raise ValueError("invalid route identity")
    p={"schema":1,"origin":"captaincatb-web/ai-lab","route":route,"provider_hint":ROUTES[route],"run_id":run,"revision":revision,"mode":mode,"publication":False}
    p["request_id"]=hashlib.sha256(canonical(p).encode()).hexdigest()
    return p
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--route",choices=[*ROUTES,"all"],required=True);ap.add_argument("--mode",choices=["fixture","request"],required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    if os.environ.get("GITHUB_REPOSITORY","").lower()!="captaincatb-web/ai-lab" or os.environ.get("GITHUB_RUN_ATTEMPT")!="1":raise ValueError("origin/attempt")
    if a.route=="all" and a.mode!="fixture":raise ValueError("fixture only")
    if a.mode=="request" and (os.environ.get("GITHUB_REF")!="refs/heads/main" or os.environ.get("GITHUB_ACTOR")!="captaincatb-web"):raise ValueError("owner main only")
    routes=list(ROUTES) if a.route=="all" else [a.route]
    payload=[envelope(r,os.environ["GITHUB_RUN_ID"],os.environ["GITHUB_SHA"],a.mode) for r in routes]
    with a.output.open("x",encoding="utf-8") as f:json.dump(payload,f,ensure_ascii=False,indent=2)
    print("API_HANDOFF_PREPARED",len(payload),"provider_calls=0")
if __name__=="__main__":main()
