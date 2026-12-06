import unittest
from pathlib import Path
from daily_private_upload import send_once

INFO={"id":"news-0123456789abcdef","privacy":"private","video_sha256":"a"*64}
META={"content_id":INFO["id"],"privacyStatus":"private"}
GOOD={"id":"abcdefghijk","status":{"privacyStatus":"private"}}
class UploadTests(unittest.TestCase):
    def setUp(self):self.records={};self.calls=[]
    def reserve(self,cid,record):
        if cid in self.records:raise RuntimeError("duplicate")
        self.records[cid]=record.copy();return "blob"
    def send(self,m,p):self.calls.append(m);return GOOD
    def finish(self,cid,record,sha):
        self.assertEqual(sha,"blob");self.records[cid]=record
    def run_upload(self,send=None,finish=None,info=INFO,meta=META):
        return send_once(info,meta,Path("test.mp4"),self.reserve,send or self.send,finish or self.finish,"1")
    def test_new_and_duplicate(self):
        self.assertEqual(self.run_upload()["status"],"UPLOAD_RETURNED")
        with self.assertRaises(RuntimeError):self.run_upload()
        self.assertEqual(len(self.calls),1)
    def test_public_block(self):
        with self.assertRaises(ValueError):self.run_upload(meta=dict(META,privacyStatus="public"))
        self.assertFalse(self.records);self.assertFalse(self.calls)
    def test_uncertain(self):
        def fail(m,p):self.calls.append(m);raise TimeoutError()
        with self.assertRaises(TimeoutError):self.run_upload(send=fail)
        with self.assertRaises(RuntimeError):self.run_upload()
        self.assertEqual(self.records[INFO["id"]]["status"],"ATTEMPT_RESERVED")
        self.assertEqual(len(self.calls),1)
    def test_wrong_response(self):
        with self.assertRaises(ValueError):self.run_upload(send=lambda m,p:{"id":"bad"})
        self.assertEqual(self.records[INFO["id"]]["status"],"ATTEMPT_RESERVED")
    def test_finish_failure(self):
        def fail(*a):raise RuntimeError("write failed")
        with self.assertRaises(RuntimeError):self.run_upload(finish=fail)
        with self.assertRaises(RuntimeError):self.run_upload()
        self.assertEqual(len(self.calls),1)
    def test_wrong_id(self):
        with self.assertRaises(ValueError):self.run_upload(meta=dict(META,content_id="different"))
        self.assertFalse(self.records)
if __name__=="__main__":unittest.main()
