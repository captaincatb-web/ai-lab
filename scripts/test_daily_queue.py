import datetime as dt,json,tempfile,unittest
from pathlib import Path
from daily_content import FIXTURE,EDITOR
from daily_queue import load_queue
from daily_editorial_quality import REVIEW_CHECKS
class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/"2026-12-06.json";self.now=dt.datetime(2026,12,6,8,tzinfo=dt.timezone.utc)
        self.doc={"date_kst":"2026-12-06","source":dict(FIXTURE,fixture=False),"editor":dict(EDITOR,presentation=[{"headline":"가상 연구팀","key":"테스트 공개","caption":"문서 도구 소개","voice":"가상 연구팀이 테스트 도구를 공개했습니다."},{"headline":"문서 작성","key":"기능 소개","caption":"가상 도구 설명","voice":"문서 작성 기능을 소개했습니다."},{"headline":"공개 일정","key":"미정","caption":"일정은 아직 없어요","voice":"외부 공개 일정은 정하지 않았습니다."}],editorial_review={"reviewer":"AI_EDITORIAL_REVIEW","verdict":"PASS","checks":dict.fromkeys(REVIEW_CHECKS,True),"note":"Synthetic test review, not a production semantic review."}),"reviewed_at":self.now.isoformat(),"review_note":"Test record only, no publication is authorized."}
    def tearDown(self):self.tmp.cleanup()
    def write(self):self.p.write_text(json.dumps(self.doc),encoding="utf-8")
    def test_day(self):
        self.write();d,cid=load_queue(self.p,self.now);self.assertEqual(d["date_kst"],"2026-12-06");self.assertTrue(cid.startswith("news-"))
    def test_duplicate(self):
        self.write();(self.p.parent/"2026-12-05.json").write_text(json.dumps(self.doc))
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_fixture(self):
        self.doc["source"]["fixture"]=True;self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_review_missing(self):
        del self.doc["editor"]["editorial_review"];self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_jargon(self):
        self.doc["editor"]["presentation"][0]["voice"]="적격 기관이 해당합니다.";self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_new_number(self):
        self.doc["editor"]["presentation"][0]["key"]="99%";self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_wrong_day(self):
        self.doc["date_kst"]="2026-12-05";self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_stale_source(self):
        self.doc["source"]["date"]="2026-11-01T00:00:00Z";self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
if __name__=="__main__":unittest.main()
