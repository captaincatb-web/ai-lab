import unittest,json,tempfile
from pathlib import Path
from datetime import date
from unittest.mock import Mock
from daily_upload_preflight import preflight
from youtube_pilot import sha256
from daily_private_upload import send_once,target_and_no_duplicate,private_readback,CHANNEL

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
    def run_upload(self,send=None,finish=None,info=INFO,meta=META,readback=None):
        return send_once(info,meta,Path("test.mp4"),self.reserve,send or self.send,finish or self.finish,"1",readback=readback)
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
    def test_readback_verified(self):
        check=Mock(return_value=True)
        self.assertEqual(self.run_upload(readback=check)["status"],"UPLOAD_VERIFIED")
        check.assert_called_once_with(GOOD["id"],META)
    def test_failed_readback_blocks_replay(self):
        with self.assertRaisesRegex(ValueError,"readback"):
            self.run_upload(readback=lambda *_:False)
        with self.assertRaises(RuntimeError):self.run_upload()
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.records[INFO["id"]]["status"],"ATTEMPT_RESERVED")
    def test_channel_and_duplicate_guard(self):
        api=Mock()
        lookup=api.channels.return_value.list.return_value.execute
        lookup.return_value={"items":[{"id":"wrong"}]}
        meta=dict(META,title="title",source="https://openai.com/news")
        with self.assertRaisesRegex(ValueError,"channel"):target_and_no_duplicate(api,meta,date(2026,12,8))
        api.playlistItems.assert_not_called()
        lookup.return_value={"items":[{"id":CHANNEL,"contentDetails":{"relatedPlaylists":{"uploads":"list"}}}]}
        page=api.playlistItems.return_value.list.return_value.execute
        page.return_value={"items":[]}
        target_and_no_duplicate(api,meta,date(2026,12,8))
        page.return_value={"items":[{"snippet":{"title":"different","publishedAt":"2026-12-07T15:01:00Z"},"contentDetails":{}}]}
        with self.assertRaisesRegex(ValueError,"same-day"):target_and_no_duplicate(api,meta,date(2026,12,8))
    def test_verify_wrong_privacy(self):
        api=Mock()
        row={"id":GOOD["id"],"snippet":{"channelId":CHANNEL,"title":"title"},"status":{"privacyStatus":"unlisted"}}
        api.videos.return_value.list.return_value.execute.return_value={"items":[row]}
        self.assertFalse(private_readback(api,GOOD["id"],dict(META,title="title")))
    def test_shared_day_reservation_blocks_second_content(self):
        day=date(2026,12,8)
        def attempt(info,meta):
            return send_once(info,meta,Path("test.mp4"),self.reserve,self.send,self.finish,"1",
                             reserve_day=self.reserve,day=day)
        attempt(INFO,META)
        cid="news-ffffffffffffffff"
        with self.assertRaisesRegex(RuntimeError,"duplicate"):
            attempt(dict(INFO,id=cid),dict(META,content_id=cid))
        self.assertEqual(len(self.calls),1)
        self.assertNotIn(cid,self.records)
    def test_private_failed_processing_is_not_verified(self):
        api=Mock()
        row={"id":GOOD["id"],"snippet":{"channelId":CHANNEL,"title":"title"},
             "status":{"privacyStatus":"private","uploadStatus":"failed"}}
        api.videos.return_value.list.return_value.execute.return_value={"items":[row]}
        self.assertFalse(private_readback(api,GOOD["id"],dict(META,title="title")))
    def test_preflight_binds_media_qa_and_blocks_failed_gate(self):
        cid=INFO["id"]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def write(name,data):
                (root/name).write_text(json.dumps(data))
            source="https://openai.com/news"
            write("youtube.json",dict(META,title="Shorts",description=source,source=source,tags=[],categoryId="28",
                                      selfDeclaredMadeForKids=False,containsSyntheticMedia=True))
            write("review.json",dict(fixture=False,status="REVIEW_REQUIRED",id=cid))
            write("render-report.json",dict(fixture=False,id=cid,audio="supertonic-3"))
            write("article.json",dict(published="2026.12.08"))
            write("storyboard.json",dict(id=cid,scenes=[{}]*5))
            write(cid+".mp4","mock media")
            qa=dict(status="TECHNICAL_PASS",publish=False,narration_text_match=True,scene_count=5)
            write("media-qa.json",qa)
            def approve():
                hashes={p.name:sha256(p) for p in root.iterdir() if p.name!="approval.json"}
                write("approval.json",dict(content_id=cid,channel_id=CHANNEL,privacy="private",semantic_review=True,
                                           visual_audio_review=True,approved=True,sha256=hashes))
            approve()
            self.assertEqual(preflight(root,root/"approval.json",CHANNEL)["status"],"PREFLIGHT_ONLY")
            write("media-qa.json",dict(qa,status="FAIL"))
            with self.assertRaisesRegex(ValueError,"digest"):preflight(root,root/"approval.json",CHANNEL)
            approve()
            with self.assertRaisesRegex(ValueError,"technical media"):preflight(root,root/"approval.json",CHANNEL)
if __name__=="__main__":unittest.main()
