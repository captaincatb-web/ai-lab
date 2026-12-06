"""Fixed synthetic fixture. No live RSS, private data, publication, or upload."""
import argparse
import datetime as dt
import json
import os
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from news_pipeline import parse_feed, select, validate

FACTS=("시범 서비스는 도서관 세 곳에서 운영됩니다.",
       "운영 기간은 이 주일입니다.",
       "참여하는 시민에게 이용료를 받지 않습니다.")
SOURCE_TITLE="가상 다온시 도서관 안내 검색 시범 운영"
URL="https://openai.com/synthetic-router-fixture-not-a-real-article/"
RSS=f"""<rss><channel><item><title>{SOURCE_TITLE}</title><link>{URL}</link><pubDate>Sun, 06 Dec 2026 04:00:00 GMT</pubDate><description>{' '.join(FACTS)}</description></item></channel></rss>""".encode()
FIXED_NOW=dt.datetime(2026,12,6,7,tzinfo=dt.timezone.utc)
SOURCE=select(parse_feed(RSS,"Synthetic fixture only",FIXED_NOW),set())
NEWS_PROMPT="""다음은 실제 뉴스가 아닌 가상 시험 자료다. 외부 검색 없이 한국어 JSON 객체 하나만 작성하라.
출력 형식: title, summary, facts(문장 세 개), practical, caution, shorts(hook, scenes: 정확히 세 개의 caption/voice/visual 객체, cta).
facts에는 아래 사실 세 문장을 그대로 복사하고, title 또는 summary에 '가상'을 포함하라.
모든 문구는 한국어로, 자막·visual·hook·cta에는 한글 다섯 글자 이상, 나머지 문장에는 한글 여덟 글자 이상 쓴다.
새 날짜·숫자·사실, URL, HTML, 코드 블록 금지. 제안은 가정으로 표시한다.
""" + SOURCE["title"] + "\n" + "\n".join(FACTS)

FACTS_B=("시범 서비스는 주민센터 두 곳에서 운영됩니다.",
         "신청을 받는 기간은 한 주일입니다.",
         "시범 기간에는 참여 비용을 받지 않습니다.")
RSS_B=f"""<rss><channel><item><title>가상 솔빛시 주민센터 대기 안내 시범 운영</title><link>https://openai.com/synthetic-router-fixture-b-not-a-real-article/</link><pubDate>Sun, 06 Dec 2026 04:05:00 GMT</pubDate><description>{' '.join(FACTS_B)}</description></item></channel></rss>""".encode()
SOURCE_B=select(parse_feed(RSS_B,"Synthetic fixture only",FIXED_NOW),set())
NEWS_PROMPT_B=NEWS_PROMPT.split(SOURCE["title"],1)[0]+SOURCE_B["title"]+"\n"+"\n".join(FACTS_B)

FACTS_C=("시범 서비스는 청소년센터 두 곳에서 운영됩니다.",
         "프로그램은 삼 주일 동안 이어집니다.",
         "신청하는 청소년에게 참가비를 받지 않습니다.")
RSS_C=f"""<rss><channel><item><title>가상 온샘시 청소년센터 체험 안내 시범 운영</title><link>https://openai.com/synthetic-router-fixture-c-not-a-real-article/</link><pubDate>Sun, 06 Dec 2026 04:15:00 GMT</pubDate><description>{' '.join(FACTS_C)}</description></item></channel></rss>""".encode()
SOURCE_C=select(parse_feed(RSS_C,"Synthetic fixture only",FIXED_NOW),set())
SCENE_EXAMPLE=[
    {"caption":"가상 운영 장소 안내","voice":FACTS_C[0],"visual":"지도 위에 센터 두 곳을 표시"},
    {"caption":"가상 운영 기간 안내","voice":FACTS_C[1],"visual":"달력에 시범 기간을 강조"},
    {"caption":"가상 참가 방법 안내","voice":FACTS_C[2],"visual":"안내 화면에 무료 참가 문구 표시"},
]
NEWS_PROMPT_C=NEWS_PROMPT.split(SOURCE["title"],1)[0]+SOURCE_C["title"]+"\n"+"\n".join(FACTS_C)+(
    "\nshorts.scenes는 아래 배열을 그대로 사용한다. visual에도 영문이나 이모지만 쓰지 않는다. "
    "shorts.hook은 '가상 체험 소식 알아보기', shorts.cta는 '가상 안내를 다시 확인하세요'로 쓴다.\n"
    +json.dumps(SCENE_EXAMPLE,ensure_ascii=False))


FACTS_D=("시범 프로그램은 작은 전시관 두 곳에서 운영됩니다.",
         "예약을 받는 기간은 한 달입니다.",
         "관람객에게 별도의 참가비를 받지 않습니다.")
RSS_D=f"""<rss><channel><item><title>가상 해봄시 작은 전시관 예약 안내 시범 운영</title><link>https://openai.com/synthetic-router-fixture-d-not-a-real-article/</link><pubDate>Sun, 06 Dec 2026 04:20:00 GMT</pubDate><description>{' '.join(FACTS_D)}</description></item></channel></rss>""".encode()
SOURCE_D=select(parse_feed(RSS_D,"Synthetic fixture only",FIXED_NOW),set())
EDITOR_FIELDS_D={"summary","practical","caution","hook","cta"}
NEWS_PROMPT_D="""아래 가상 소식에 필요한 편집 문구만 한국어로 작성한다.
출력은 summary, practical, caution, hook, cta 이 다섯 키가 있는 JSON 객체 하나다. 각 값은 한국어 문장 하나다.
summary는 가상 전시관 예약 안내 소식이라는 취지를 설명한다. practical은 가상 안내 확인 행동을 제안하고, caution은 실제 소식이 아님을 명확히 한다. hook은 첫 화면 소개, cta는 가상 안내 확인 문구다.
모든 필드에 한글 여덟 글자 이상을 쓴다. 제공된 자료 이외의 새로운 사실, 아라비아 숫자, 날짜, URL, HTML, 마크다운을 쓰지 않는다.
사실 목록과 장면은 시스템이 출처를 바탕으로 별도 생성한다. 편집 결과에 facts나 scenes를 포함하지 않는다.
가상 자료:
"""+SOURCE_D["title"]+"\n"+"\n".join(FACTS_D)

def assemble_d(answer):
    """Source-owned fields cannot be supplied or overwritten by model output."""
    try:
        draft=json.loads(answer)
    except (ValueError,TypeError):
        return None,"invalid_json"
    if not isinstance(draft,dict) or set(draft)!=EDITOR_FIELDS_D:
        return None,"editor_fields"
    if any(not isinstance(x,str) or not x.strip() for x in draft.values()):
        return None,"editor_field_type"
    visuals=("지도에서 전시관 위치를 표시","달력에서 예약 기간을 강조","안내 화면에 무료 참가 문구 표시")
    labels=("가상 전시 장소 안내","가상 예약 기간 안내","가상 참가비 안내")
    scenes=[dict(caption=caption,voice=fact,visual=visual)
            for caption,fact,visual in zip(labels,FACTS_D,visuals)]
    assembled=dict(title=SOURCE_D["title"],summary=draft["summary"],facts=list(FACTS_D),
                   practical=draft["practical"],caution=draft["caution"],
                   shorts=dict(hook=draft["hook"],cta=draft["cta"],scenes=scenes))
    return json.dumps(assembled,ensure_ascii=False),"ok"

def check_news_reason(answer,prompt=NEWS_PROMPT):
    if prompt==NEWS_PROMPT_D:
        answer,reason=assemble_d(answer)
        if reason!="ok": return reason
    expected={NEWS_PROMPT:FACTS,NEWS_PROMPT_B:FACTS_B,NEWS_PROMPT_C:FACTS_C,NEWS_PROMPT_D:FACTS_D}[prompt]
    try: d=json.loads(answer)
    except (ValueError,TypeError): return "invalid_json"
    try: d=validate(d)
    except ValueError as e:
        labels={"schema":"fields","Korean language validation":"korean_length","facts":"facts_shape",
                "shorts":"shorts_shape","scenes":"scenes_shape","scene language":"scene_language",
                "unexpected link or markup":"unsafe_markup"}
        return labels.get(str(e),"invalid_schema")
    if {f.strip() for f in d["facts"]}!=set(expected): return "source_facts"
    if "가상" not in d["title"]+" "+d["summary"]: return "synthetic_label"
    if any(ch.isdigit() for ch in json.dumps(d,ensure_ascii=False)): return "unexpected_digits"
    return "ok"

def check_news(answer):
    return check_news_reason(answer)=="ok"

def mock_draft():
    line="가상 도서관 안내를 살펴봅니다"
    return json.dumps(dict(title=SOURCE_TITLE,summary=line,facts=list(FACTS),practical=line,caution=line,
        shorts=dict(hook=line,cta=line,scenes=[dict(caption=line,voice=line,visual=line)]*3)),ensure_ascii=False)

ELIGIBLE={"gemini-3.5-flash-lite","openai/gpt-oss-120b"}

class SyntheticTests(unittest.TestCase):
    def setUp(self):
        from llm_router import db
        self.tmp=TemporaryDirectory()
        self.path=Path(self.tmp.name)/"shared-test.sqlite"
        self.conn=db(self.path)
        self.now=FIXED_NOW.timestamp()

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def good(self,*_):
        return mock_draft(),80,80,{}

    def test_feed_draft_source_and_validator(self):
        self.assertEqual(SOURCE["title"],SOURCE_TITLE)
        self.assertIsNone(select([SOURCE],{SOURCE["url"]}))
        self.assertTrue(check_news(mock_draft()))
        self.assertFalse(check_news(mock_draft().replace(FACTS[0],"시범 서비스는 다른 곳에서 운영됩니다.")))
        self.assertFalse(check_news(mock_draft().replace("가상","실제")))

    def test_routing_for_two_task_types_matrix(self):
        from llm_router import route
        for kind,expect in (("general","gemini-3.5-flash-lite"),("analysis","openai/gpt-oss-120b")):
            self.assertEqual(route(self.conn,kind,kind,ELIGIBLE,self.good,self.now,prompt=NEWS_PROMPT),
                             {"model":expect,"status":"ok"})

    def test_429_503_unknown_quality_fail_and_no_replay(self):
        from llm_router import route
        for n,expected in enumerate(("http_429","http_503","uncertain","quality_fail")):
            now=self.now+180*n
            task=f"failure-{n}"
            calls=[]
            def fault(*_):
                calls.append(True)
                if n<2:
                    cls=type("ProviderError",(Exception,),{"status_code":429 if n==0 else 503})
                    raise cls()
                if n==2: raise TimeoutError()
                return "bad response",12,1,{}
            out=route(self.conn,"general",task,ELIGIBLE,fault,now,prompt=NEWS_PROMPT)
            self.assertEqual(out["status"],expected)
            self.assertEqual(route(self.conn,"general",task,ELIGIBLE,fault,now,prompt=NEWS_PROMPT)["status"],"waiting")
            self.assertEqual(len(calls),1)
            if n<2:
                self.assertEqual(route(self.conn,"general",task+"-new",ELIGIBLE,fault,now,prompt=NEWS_PROMPT)["status"],"waiting")

    def test_free_limit_80_percent(self):
        from llm_router import MODELS, reserve, route
        m=MODELS["gemini-3.5-flash-lite"]
        for i in range(int(m["rpm"]*.8)):
            self.assertTrue(reserve(self.conn,m,f"limit-{i}",1,1,self.now))
        def forbidden(*_): self.fail("Network admission above 80 percent")
        self.assertEqual(route(self.conn,"general","over-limit",ELIGIBLE,forbidden,self.now,prompt=NEWS_PROMPT),{"status":"waiting"})

    def test_competing_writers_and_restart(self):
        from llm_router import db,route
        barrier=threading.Barrier(2)
        start=threading.Event()
        other_done=threading.Event()
        calls=[]
        def hold(*_):
            calls.append(True)
            if not other_done.wait(5): raise TimeoutError()
            return self.good()
        def run(kind):
            c=db(self.path)
            try:
                barrier.wait(5)
                result=route(c,kind,"same-news",ELIGIBLE,hold,self.now,prompt=NEWS_PROMPT)
                if result["status"]=="waiting": other_done.set()
                return result["status"]
            finally: c.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(run,t) for t in ("general","analysis")]
            self.assertEqual(sorted(p.result(8) for p in jobs),["ok","waiting"])
        self.assertEqual(len(calls),1)
        fresh=db(self.path)
        try:
            r=route(fresh,"general","same-news",ELIGIBLE,self.good,self.now,prompt=NEWS_PROMPT)
            self.assertEqual(r,{"status":"waiting"})
            self.assertEqual(fresh.execute("SELECT COUNT(*),sum(inp),sum(out) FROM calls").fetchone(),(1,80,80))
        finally: fresh.close()

def new_groq_case(path,fixture):
    from llm_router import db,route
    if os.environ.get("GITHUB_RUN_ATTEMPT")!="1" or not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("Blocked outside approved first test or no key")
    task="AI-CORPS-24-synthetic-news-20261206-groq-fixture-"+fixture.upper()
    prompt={"b":NEWS_PROMPT_B,"c":NEWS_PROMPT_C,"d":NEWS_PROMPT_D}[fixture]
    c=db(path)
    r=route(c,"analysis",task,ELIGIBLE,prompt=prompt,max_out=1450)
    rows=c.execute("SELECT model,status,inp,out,elapsed,headers FROM calls WHERE task=?",(task,)).fetchall()
    assert len(rows)==1
    model,status,inp,out,elapsed,meta=rows[0]
    detail=json.loads(meta)
    print("SYNTH_GROQ_"+fixture.upper()+" "+json.dumps(dict(model=model,status=status,validation=detail.get("validation"),
          http=detail.get("http_status"),input=inp if status in {"ok","quality_fail"} else None,
          output=out if status in {"ok","quality_fail"} else None,seconds=elapsed,publication=False)))
    c.close()
    return 0 if r=={"model":"openai/gpt-oss-120b","status":"ok"} else 1

def live(kind,path):
    from llm_router import db,route
    if os.environ.get("GITHUB_RUN_ATTEMPT")!="1":
        raise SystemExit("Blocked outside first CI attempt")
    if not os.environ.get("GEMINI_API_KEY") or not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("Missing verified test secret")
    task=f"AI-CORPS-24-synthetic-news-20261206-{kind}"
    expected=("gemini-3.5-flash-lite" if kind=="general" else "openai/gpt-oss-120b")
    c=db(path)
    r=route(c,kind,task,ELIGIBLE,prompt=NEWS_PROMPT,max_out=900)
    rows=c.execute("SELECT model,status,inp,out,elapsed,headers FROM calls WHERE task=?",(task,)).fetchall()
    c.close()
    if len(rows)!=1: raise SystemExit("Expected one ledger row")
    model,status,inp,out,elapsed,meta=rows[0]
    headers=json.loads(meta)
    actual=status in {"ok","quality_fail"}
    print("SYNTH_NEWS "+json.dumps(dict(task=task,task_type=kind,model=model,status=status,
         http=headers.get("http_status"),input=inp if actual else None,output=out if actual else None,
         seconds=elapsed,validation="schema+synthetic label+3 source facts+no numbers/links" if status=="ok" else "not passed",
         ledger_rows=1,publication=False)))
    return 0 if r=={"model":expected,"status":"ok"} else 1

def replay(path):
    from llm_router import db,route
    c=db(path)
    def forbidden(*_): raise AssertionError("Replay reached transport")
    for kind in ("general","analysis"):
        task=f"AI-CORPS-24-synthetic-news-20261206-{kind}"
        assert route(c,kind,task,ELIGIBLE,forbidden,prompt=NEWS_PROMPT)=={"status":"waiting"}
    assert c.execute("SELECT COUNT(*) FROM calls").fetchone()==(2,)
    print("NEWS_LEDGER_REPLAY blocked=2 rows=2 separate_process=true")
    c.close()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["general","analysis","replay","groq-b","groq-c","groq-d"])
    p.add_argument("ledger")
    a=p.parse_args()
    if a.mode=="replay": replay(a.ledger)
    elif a.mode in {"groq-b","groq-c","groq-d"}: raise SystemExit(new_groq_case(a.ledger,a.mode[-1]))
    else: raise SystemExit(live(a.mode,a.ledger))
