import datetime as dt,json,tempfile,unittest
from pathlib import Path
from daily_content import FIXTURE,EDITOR
from daily_queue import load_queue
class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/"2026-12-06.json";self.now=dt.datetime(2026,12,6,8,tzinfo=dt.timezone.utc)
        self.doc={"date_kst":"2026-12-06","source":dict(FIXTURE,fixture=False),"editor":EDITOR,"reviewed_at":self.now.isoformat(),"review_note":"Test record only, no publication is authorized."}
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
    def test_wrong_day(self):
        self.doc["date_kst"]="2026-12-05";self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
    def test_stale_source(self):
        self.doc["source"]["date"]="2026-11-01T00:00:00Z";self.write()
        with self.assertRaises(ValueError):load_queue(self.p,self.now)
if __name__=="__main__":unittest.main()
