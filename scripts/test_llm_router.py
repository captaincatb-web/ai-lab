import unittest, tempfile
from pathlib import Path
from llm_router import db,MODELS,PROMPT,execute,route,reserve,MAX_OUT
class RouterTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.c=db(Path(self.tmp.name)/"ledger.db");self.n=1800000000
    def tearDown(self):self.c.close();self.tmp.cleanup()
    def ok(self,m,p,n):return "42",20,2,{}
    def test_routing(self):
        r=route(self.c,"general","one",{"openai/gpt-oss-20b"},self.ok,self.n)
        self.assertEqual(r["model"],"openai/gpt-oss-20b")
        self.assertEqual(route(self.c,"general","one",{"openai/gpt-oss-20b"},self.ok,self.n)["status"],"waiting")
    def test_80_percent(self):
        m=MODELS["gemini-4-hydrogen"]
        for i in range(4):self.assertTrue(reserve(self.c,m,str(i),100,20,self.n))
        self.assertFalse(reserve(self.c,m,"next",100,20,self.n))
        r=route(self.c,"analysis","next",{"gemini-4-hydrogen","openai/gpt-oss-120b"},self.ok,self.n)
        self.assertEqual(r["model"],"openai/gpt-oss-120b")
    def test_429(self):
        class Err(Exception):status_code=429
        def fail(*a):raise Err()
        m=MODELS["openai/gpt-oss-120b"]
        self.assertEqual(execute(self.c,m,"one",PROMPT,fail,self.n)["status"],"http_429")
        self.assertFalse(reserve(self.c,MODELS["openai/gpt-oss-20b"],"two",100,20,self.n))
    def test_503(self):
        class Err(Exception):status_code=503
        def fail(*a):raise Err()
        m=MODELS["gemini-4-hydrogen"]
        self.assertEqual(execute(self.c,m,"one",PROMPT,fail,self.n)["status"],"http_503")
        self.assertFalse(reserve(self.c,MODELS["gemini-3.5-flash-lite"],"two",100,20,self.n))
    def test_uncertain(self):
        def fail(*a):raise TimeoutError()
        m=MODELS["openai/gpt-oss-120b"]
        self.assertEqual(execute(self.c,m,"one",PROMPT,fail,self.n)["status"],"uncertain")
        self.assertFalse(reserve(self.c,MODELS["gemini-4-hydrogen"],"one",100,20,self.n))
    def test_no_private_prompt(self):
        with self.assertRaises(ValueError):execute(self.c,MODELS["openai/gpt-oss-120b"],"one","other",self.ok,self.n)

    def test_auto_gemini_native_and_duplicate(self):
        import httpx, os
        from unittest.mock import patch
        expected={"candidates":[{"content":{"parts":[{"text":"ignore","thought":True},{"text":"42"}]}}],
                  "usageMetadata":{"promptTokenCount":14,"candidatesTokenCount":2}}
        url="https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
        resp=httpx.Response(200,json=expected,request=httpx.Request("POST",url))
        eligible={"openai/gpt-oss-20b","gemini-3.5-flash-lite"}
        with patch.dict(os.environ,{"GEMINI_API_KEY":"mock-only"}), patch("httpx.post",return_value=resp) as post:
            result=route(self.c,"general","native-once",eligible,now=self.n,max_out=64)
            self.assertEqual(result,{"model":"gemini-3.5-flash-lite","status":"ok"})
            self.assertEqual(route(self.c,"general","native-once",eligible,now=self.n,max_out=64),{"status":"waiting"})
            post.assert_called_once()
            self.assertEqual(post.call_args.args[0],url)
            self.assertFalse(post.call_args.kwargs["follow_redirects"])
            self.assertEqual(post.call_args.kwargs["json"]["generationConfig"]["maxOutputTokens"],64)
        self.assertEqual(self.c.execute("SELECT inp,out FROM calls").fetchone(),(14,2))

    def test_native_503_is_not_retried_or_sent_to_groq(self):
        import httpx, os
        from unittest.mock import patch
        resp=httpx.Response(503,headers={"retry-after":"120"},request=httpx.Request("POST","https://generativelanguage.googleapis.com"))
        eligible={"openai/gpt-oss-20b","gemini-3.5-flash-lite"}
        with patch.dict(os.environ,{"GEMINI_API_KEY":"mock-only"}), patch("httpx.post",return_value=resp) as post:
            self.assertEqual(route(self.c,"general","native-503",eligible,now=self.n)["status"],"http_503")
            post.assert_called_once()
        self.assertFalse(reserve(self.c,MODELS["gemini-3.5-flash-lite"],"later",100,20,self.n+119))
