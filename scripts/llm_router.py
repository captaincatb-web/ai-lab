"""Free-tier pilot. Local durable ledger; never send private inputs or enable paid service."""
import argparse, hashlib, json, math, os, sqlite3, time, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
REG=json.loads((ROOT/"config/llm-registry.json").read_text())
MODELS={m["id"]:m for m in REG["models"]}
ORDERS={"analysis":["openai/gpt-oss-120b","gemini-4-hydrogen"],"coding":["openai/gpt-oss-120b","qwen/qwen3.8-27b","gemini-3.8-flash"],"general":["gemini-3.5-flash-lite","openai/gpt-oss-20b","gemini-3.1-flash-lite"],"routine":["gemma-4-31b-it","gemma-4-26b-a4b-it","gemini-3.5-flash-lite","openai/gpt-oss-20b"]}
BASE="https://generativelanguage.googleapis.com/v1beta"
PROMPT="Return exactly the number 42 and no other text. What is 6 times 7?"
MAX_OUT=512
def db(path):
    c=sqlite3.connect(path,timeout=15,isolation_level=None)
    c.execute("CREATE TABLE IF NOT EXISTS calls (task TEXT, model TEXT, scope TEXT, ts REAL, status TEXT, inp INTEGER, out INTEGER, elapsed REAL, headers TEXT, PRIMARY KEY(task,model))")
    c.execute("CREATE TABLE IF NOT EXISTS blocks (scope TEXT PRIMARY KEY, until REAL)")
    return c

def day_start(m,now):
    # Rolling 24h for Groq until provider reset semantics verified; conservative.
    if m["provider"]=="groq": return now-86400
    d=dt.datetime.fromtimestamp(now,ZoneInfo("America/Los_Angeles"))
    return d.replace(hour=0,minute=0,second=0,microsecond=0).timestamp()

def reserve(c,m,task,inp,out,now):
    c.execute("BEGIN IMMEDIATE")
    try:
        if c.execute("SELECT 1 FROM calls WHERE task=?",(task,)).fetchone(): return False
        if c.execute("SELECT 1 FROM blocks WHERE scope=? AND until>?",(m["scope"],now)).fetchone(): return False
        # Aggregate conservatively by provider scope across models when shared quotas unknown.
        for start,req,tok in [(now-60,m["rpm"],m["tpm"]),(day_start(m,now),m["rpd"],m["tpd"])]:
            count,used=c.execute("SELECT COUNT(*), COALESCE(SUM(inp"+("+out" if m["provider"]=="groq" else "")+"),0) FROM calls WHERE scope=? AND ts>?",(m["scope"],start)).fetchone()
            if count+1>math.floor(req*REG["threshold"]): return False
            if tok and used+inp+(out if m["provider"]=="groq" else 0)>math.floor(tok*REG["threshold"]): return False
        c.execute("INSERT INTO calls VALUES(?,?,?,?,?,?,?,?,?)",(task,m["id"],m["scope"],now,"pending",inp,out,0,"{}"))
        c.commit();return True
    finally:
        if c.in_transaction:c.rollback()

def finish(c,m,task,status,inp,out,elapsed,headers):
    c.execute("UPDATE calls SET status=?,inp=?,out=?,elapsed=?,headers=? WHERE task=? AND model=?",(status,inp,out,elapsed,json.dumps(headers),task,m["id"]))

def safe_headers(h):
    result={}
    for k,v in h.items():
        if k.lower() in {"retry-after","x-ratelimit-limit-requests","x-ratelimit-limit-tokens","x-ratelimit-remaining-requests","x-ratelimit-remaining-tokens","x-ratelimit-reset-requests","x-ratelimit-reset-tokens"} and len(v)<40 and all(ch in "0123456789.smh:d " for ch in v):result[k.lower()]=v
    return result

def discover_gemini(key):
    import httpx
    data={};page=None
    for _ in range(10):
        params={"pageSize":100}
        if page:params["pageToken"]=page
        r=httpx.get(BASE+"/models",headers={"x-goog-api-key":key},params=params,timeout=25,follow_redirects=False)
        r.raise_for_status()
        obj=r.json()
        for m in obj.get("models",[]):
            data[m["name"].removeprefix("models/")]={"methods":m.get("supportedGenerationMethods",[]),"inputTokenLimit":m.get("inputTokenLimit"),"outputTokenLimit":m.get("outputTokenLimit")}
        page=obj.get("nextPageToken")
        if not page:return data
    raise ValueError("Incomplete model list")

def call_flash_lite_native(key,prompt,max_out):
    import httpx
    r=httpx.post(BASE+"/models/gemini-3.5-flash-lite:generateContent",
        headers={"x-goog-api-key":key},
        json={"contents":[{"parts":[{"text":prompt}]}],
              "generationConfig":{"maxOutputTokens":max_out,"temperature":0}},
        timeout=50,follow_redirects=False)
    r.raise_for_status()
    d=r.json()
    u=d["usageMetadata"]
    candidate=(d.get("candidates") or [{}])[0]
    answer="".join(part.get("text","") for part in candidate.get("content",{}).get("parts",[])
                   if not part.get("thought"))
    return answer,u["promptTokenCount"],u.get("candidatesTokenCount",0),{
        **safe_headers(r.headers),"http_status":r.status_code,"api_method":"generateContent"}

def call(m,prompt,max_out):
    if m["provider"]=="groq":
        from groq import Groq
        key=os.environ["GROQ_API_KEY"]
        kw=dict(model=m["id"],messages=[{"role":"user","content":prompt}],max_completion_tokens=max_out,temperature=0)
        from synthetic_news_router import NEWS_PROMPT_B,NEWS_PROMPT_C,NEWS_PROMPT_D
        if prompt in {NEWS_PROMPT_B,NEWS_PROMPT_C,NEWS_PROMPT_D}:kw["response_format"]={"type":"json_object"}
        if "gpt-oss" in m["id"]:kw["reasoning_effort"]="low"
        raw=Groq(api_key=key,max_retries=0,timeout=35).chat.completions.with_raw_response.create(**kw)
        r=raw.parse()
        return r.choices[0].message.content or "",r.usage.prompt_tokens,r.usage.completion_tokens,{**safe_headers(raw.headers),"http_status":200}
    import httpx
    key=os.environ["GEMINI_API_KEY"]
    if m["id"]=="gemini-3.5-flash-lite":
        return call_flash_lite_native(key,prompt,max_out)
    r=httpx.post(BASE+"/openai/chat/completions",headers={"Authorization":"Bearer "+key},json={"model":m["id"],"messages":[{"role":"user","content":prompt}],"max_tokens":max_out,"temperature":0},timeout=35,follow_redirects=False)
    r.raise_for_status();d=r.json();u=d["usage"]
    return d["choices"][0]["message"]["content"] or "",u["prompt_tokens"],u["completion_tokens"],safe_headers(r.headers)

def execute(c,m,task,prompt,transport=call,now=None,max_out=MAX_OUT):
    now=time.time() if now is None else now
    # Only bounded synthetic public prompts allowed in this pilot, generous byte-based reserve.
    from synthetic_news_router import NEWS_PROMPT,NEWS_PROMPT_B,NEWS_PROMPT_C,NEWS_PROMPT_D,check_news_reason
    if prompt not in {PROMPT,NEWS_PROMPT,NEWS_PROMPT_B,NEWS_PROMPT_C,NEWS_PROMPT_D}:raise ValueError("Pilot only supports fixed synthetic prompts")
    inp=len(prompt.encode())+128
    if not reserve(c,m,task,inp,max_out,now):return {"model":m["id"],"status":"deferred"}
    t=time.monotonic()
    try:
        answer,i,o,h=transport(m,prompt,max_out)
        if not isinstance(i,int) or not isinstance(o,int) or min(i,o)<0:raise ValueError("Invalid usage")
        reason=("ok" if answer.strip()=="42" else "arithmetic_answer") if prompt==PROMPT else check_news_reason(answer,prompt)
        h={**h,"validation":reason}
        status="ok" if reason=="ok" else "quality_fail"
        finish(c,m,task,status,i,o,round(time.monotonic()-t,3),h)
    except Exception as e:
        response=getattr(e,"response",None)
        status_code=getattr(e,"status_code",None) or getattr(response,"status_code",None)
        h=safe_headers(response.headers) if response is not None else {}
        status="http_"+str(status_code) if status_code else "uncertain"
        # No blind retries, honor provider-wide cooldown. Unknown delivery remains blocked.
        if status_code in (429,503):
            try:delay=max(60,float(h.get("retry-after","60")))
            except ValueError:delay=3600
            c.execute("INSERT INTO blocks VALUES(?,?) ON CONFLICT(scope) DO UPDATE SET until=max(until,excluded.until)",(m["scope"],now+delay))
        finish(c,m,task,status,inp,max_out,round(time.monotonic()-t,3),h)
    return {"model":m["id"],"status":status}

def route(c,task_type,task,eligible,transport=call,now=None,*,max_out=MAX_OUT,prompt=PROMPT):
    for name in ORDERS[task_type]:
        if name not in eligible:continue
        result=execute(c,MODELS[name],task,prompt,transport,now,max_out=max_out)
        # Different provider may be used only on later admission, not after an ambiguous call.
        if result["status"]!="deferred":return result
    return {"status":"waiting"}

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["groq","gemini"]);p.add_argument("--ledger",default="llm-pilot.sqlite");a=p.parse_args()
    provider=a.mode;keyname="GROQ_API_KEY" if provider=="groq" else "GEMINI_API_KEY"
    if not os.environ.get(keyname):print("BLOCKED_MISSING_"+keyname);return
    if os.environ.get(provider.upper()+"_FREE_CONFIRMED")!="true":print("BLOCKED_FREE_TIER_CONFIRMATION");return
    if os.environ.get("GITHUB_RUN_ATTEMPT","1")!="1":raise ValueError("Reruns disabled")
    c=db(a.ledger);available={}
    if provider=="gemini":
        try:available=discover_gemini(os.environ[keyname])
        except Exception as e:print("DISCOVERY_FAILED "+type(e).__name__);return
        print("MODEL_DISCOVERY "+json.dumps({m["id"]:available.get(m["id"]) for m in MODELS.values() if m["provider"]==provider}))
    selected=[m for m in MODELS.values() if m["provider"]==provider and m["kind"]=="chat"]
    # Gemini first test limited to 3 candidates with confirmed free allowance; other IDs discovery only.
    if provider=="gemini":selected=[m for m in selected if m["id"] in {"gemini-4-hydrogen","gemini-3.5-flash-lite","gemma-4-31b-it"} and "generateContent" in available.get(m["id"],{}).get("methods",[])]
    for m in selected:
        result=execute(c,m,"smoke:"+m["id"],PROMPT);print("SMOKE "+json.dumps(result))
        if result["status"] in ("http_429","http_503","uncertain"):break
    for r in c.execute("SELECT model,status,inp,out,elapsed,headers FROM calls ORDER BY ts"):
        print("USAGE "+json.dumps(dict(zip(["model","status","input","output","seconds","headers"],r))))
if __name__=="__main__":main()
