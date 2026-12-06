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
