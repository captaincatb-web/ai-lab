"""Deterministic editorial guard. Semantic clarity requires an AI review as well."""
import re
FIELDS={"headline","key","caption","voice"}
REVIEW_CHECKS={"source_accuracy","plain_korean","first_three_seconds","one_message_per_scene","no_redundancy","audience_relevance"}
def check_presentation(s,p):
    if not isinstance(p,list) or not 3<=len(p)<=5:raise ValueError("presentation: 3-5 scenes")
    nums=set(re.findall(r"\d+(?:[.,]\d+)?"," ".join([s["title"],*s["facts"]])))
    for scene in p:
        if not isinstance(scene,dict) or set(scene)!=FIELDS:raise ValueError("presentation fields")
        for k,limit in {"headline":22,"key":18,"caption":28,"voice":105}.items():
            v=scene[k]
            if not isinstance(v,str) or not v.strip() or len(v)>limit or re.search(r"https?://|[<>]",v):raise ValueError("presentation "+k)
            if k!="key" and len(re.findall("[가-힣]",v))<2:raise ValueError("Korean "+k)
            if not set(re.findall(r"\d+(?:[.,]\d+)?",v)).issubset(nums):raise ValueError("unsupported number")
        a,b,c=(scene[k].replace(" ","").rstrip(".") for k in ("headline","key","caption"))
        if len({a,b,c})!=3:raise ValueError("repeated screen text")
        if any(x.startswith(("핵심사실","공식발표확인")) for x in (a,b,c)):raise ValueError("generic placeholder")
        if "적격" in scene["headline"]+scene["key"]+scene["caption"]+scene["voice"]:raise ValueError("unexplained eligibility jargon")
    return p
def check_review(r):
    if not isinstance(r,dict) or set(r)!={"reviewer","verdict","checks","note"}:raise ValueError("review fields")
    if r["reviewer"]!="AI_EDITORIAL_REVIEW" or r["verdict"]!="PASS":raise ValueError("review rejected")
    if not isinstance(r["checks"],dict) or set(r["checks"])!=REVIEW_CHECKS or not all(v is True for v in r["checks"].values()):raise ValueError("review checks")
    if not isinstance(r["note"],str) or len(r["note"].strip())<30:raise ValueError("review evidence")
    return r
