import json, tempfile, unittest
from pathlib import Path
from youtube_pilot import load_metadata,payload,sha256,ROOT
class TestPilot(unittest.TestCase):
    def test_private_payload(self):
        m=load_metadata(ROOT/"production/news-4f74d0be62886077.youtube.json")
        p=payload(m)
        self.assertEqual(p["status"]["privacyStatus"],"private")
        self.assertTrue(p["status"]["containsSyntheticMedia"])
        self.assertFalse(p["status"]["selfDeclaredMadeForKids"])
    def test_public_rejected(self):
        m=load_metadata(ROOT/"production/news-4f74d0be62886077.youtube.json")
        m["privacyStatus"]="public"
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"bad.json";f.write_text(json.dumps(m),encoding="utf-8")
            with self.assertRaises(ValueError): load_metadata(f)
    def test_hash(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"a.mp4";f.write_bytes(b"abc")
            self.assertEqual(sha256(f),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
if __name__=="__main__": unittest.main()
