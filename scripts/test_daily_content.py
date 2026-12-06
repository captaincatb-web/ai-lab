import copy,json,tempfile,unittest
from pathlib import Path
from daily_content import FIXTURE,EDITOR,assemble,stage,model_for
from daily_editor_adapters import build_request,decode,live_call
from daily_upload_preflight import preflight,upload

class DailyTests(unittest.TestCase):
    def test_fact_lock(self):
        self.assertEqual(assemble(FIXTURE,EDITOR)["facts"],FIXTURE["facts"])
        self.assertEqual([s["voice"] for s in assemble(FIXTURE,EDITOR)["shorts"]["scenes"]],FIXTURE["facts"])
    def test_overwrite(self):
        with self.assertRaises(ValueError):assemble(FIXTURE,dict(EDITOR,facts=["fake"]))
    def test_evidence(self):
        s=copy.deepcopy(FIXTURE);s["evidence"][0]="원문에 없는 가짜 문장"
        with self.assertRaises(ValueError):assemble(s,EDITOR)
    def test_new_number(self):
        with self.assertRaises(ValueError):assemble(FIXTURE,dict(EDITOR,summary="가상 안내에는 99개가 있습니다."))
    def test_routing(self):
        self.assertEqual(model_for("general"),"gemini-3.5-flash-lite")
        self.assertEqual(model_for("analysis"),"openai/gpt-oss-120b")
        self.assertEqual(build_request(FIXTURE,"general")["provider"],"gemini")
        self.assertEqual(build_request(FIXTURE,"analysis")["body"]["response_format"],{"type":"json_object"})
    def test_response(self):
        txt=json.dumps(EDITOR,ensure_ascii=False)
        g={"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":txt}]}}],"usageMetadata":{"promptTokenCount":210,"candidatesTokenCount":358}}
        r={"choices":[{"finish_reason":"stop","message":{"content":txt}}],"usage":{"prompt_tokens":346,"completion_tokens":186}}
        for kind,data in (("general",g),("analysis",r)):
            edit,usage=decode(FIXTURE,kind,data);self.assertEqual(edit,EDITOR);self.assertEqual(usage["model"],model_for(kind))
    def test_staging(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"candidate";r=stage(FIXTURE,EDITOR,p,day="2026.12.06")
            self.assertFalse(r["publish"]);self.assertEqual(r["status"],"FIXTURE_NOT_FOR_PUBLISH")
            self.assertIn(r["id"],(p/"site"/"index.html").read_text())
            self.assertEqual(len(json.loads((p/"storyboard.json").read_text())["scenes"]),5)
            self.assertEqual(json.loads((p/"youtube.json").read_text())["privacyStatus"],"private")
            with self.assertRaises(ValueError):preflight(p,p/"approval.json","test")
    def test_live_block(self):
        with self.assertRaises(RuntimeError):live_call()
        with self.assertRaises(RuntimeError):upload()
if __name__=="__main__":unittest.main()
