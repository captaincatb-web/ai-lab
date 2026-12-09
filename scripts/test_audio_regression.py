"""Synthetic audio fixtures only; no TTS, publication, or real news."""
import json, subprocess, tempfile, unittest, hashlib, sys
from pathlib import Path
from daily_media_qa import measure, failures

ROOT=Path(__file__).parent

def ff(*args):
    subprocess.run(['ffmpeg','-v','error','-y',*map(str,args)],check=True)

def fixture(root, expr):
    root.mkdir(exist_ok=True)
    (root/'storyboard.json').write_text(json.dumps({'id':'fixture'}))
    p=root/'fixture.mp4'
    ff('-f','lavfi','-i','color=c=black:s=64x64:r=30:d=3','-f','lavfi','-i','aevalsrc='+expr+':s=48000:d=3','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest',p)
    return p

def repair(p):
    subprocess.run([sys.executable,str(ROOT/'repair_candidate_audio.py'),str(p.parent)],check=True,capture_output=True,text=True)
    return json.loads((p.parent/'audio-correction.json').read_text())

class Regression(unittest.TestCase):
    def setUp(self): self.t=tempfile.TemporaryDirectory(); self.root=Path(self.t.name)
    def tearDown(self): self.t.cleanup()
    def test_threshold_boundaries(self):
        self.assertEqual(failures({'max_silence_at_minus35dB':0.65,'peak_dBFS':-0.5,'mean_dBFS':-30}),[])
        self.assertEqual(failures({'max_silence_at_minus35dB':0.65,'peak_dBFS':-0.5,'mean_dBFS':-10}),[])
        self.assertEqual(failures({'max_silence_at_minus35dB':0.651,'peak_dBFS':-0.49,'mean_dBFS':-9.99}),['silence','peak','mean'])
    def test_valid_audio_untouched(self):
        p=fixture(self.root/'good','0.15*sin(2*PI*440*t)'); before=hashlib.sha256(p.read_bytes()).hexdigest(); r=repair(p)
        self.assertEqual(r['before_failures'],[]); self.assertEqual(r['method'],'unchanged'); self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest()); print('GOOD',r)
    def test_excessive_volume_repaired(self):
        p=fixture(self.root/'loud','0.99*sin(2*PI*440*t)'); r=repair(p)
        self.assertTrue(r['before_failures']); self.assertEqual(r['method'],'bounded_gain_accepted'); self.assertEqual(failures(measure(p)),[]); self.assertFalse(r['publish']); print('LOUD',r)
    def test_silence_not_repaired(self):
        p=fixture(self.root/'silence',"if(between(t\\,1\\,2)\\,0\\,0.15*sin(2*PI*440*t))"); before=hashlib.sha256(p.read_bytes()).hexdigest(); r=repair(p)
        self.assertIn('silence',r['before_failures']); self.assertIn('silence',r['final_failures']); self.assertEqual(r['method'],'unchanged'); self.assertEqual(before,hashlib.sha256(p.read_bytes()).hexdigest()); print('SILENCE',r)
    def test_missing_audio_fails(self):
        p=self.root/'video.mp4'; ff('-f','lavfi','-i','color=c=black:s=64x64:r=30:d=1','-c:v','libx264','-an',p)
        with self.assertRaises((ValueError,subprocess.CalledProcessError)): measure(p)

if __name__=='__main__': unittest.main(verbosity=2)
