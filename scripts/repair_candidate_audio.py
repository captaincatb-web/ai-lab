"""Bounded candidate-only audio gain correction; never changes QA thresholds or cuts speech."""
import argparse,json,subprocess
from pathlib import Path
from daily_media_qa import measure,failures
def main():
    p=argparse.ArgumentParser();p.add_argument("package",type=Path);a=p.parse_args()
    story=json.loads((a.package/"storyboard.json").read_text())
    video=a.package/(story["id"]+".mp4")
    before=measure(video);issues=failures(before)
    # target peak margin -2 dB, mean -20 dB when attainable. No time edits.
    gain=min(-20-before["mean_dBFS"],-2-before["peak_dBFS"])
    gain=max(-12,min(12,gain))
    report={"before":before,"before_failures":issues,"gain_dB":0,"method":"unchanged","publish":False}
    if issues and "silence" not in issues and abs(gain)>=0.1:
        tmp=video.with_suffix(".gain.mp4")
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(video),"-map","0:v:0","-map","0:a:0","-c:v","copy","-af",f"volume={gain:.4f}dB","-c:a","aac","-ar","48000","-ac","1","-movflags","+faststart",str(tmp)],check=True)
        after=measure(tmp)
        report.update(gain_dB=gain,after_candidate=after,after_candidate_failures=failures(after))
        if not failures(after):
            tmp.replace(video);report["method"]="bounded_gain_accepted"
        else:
            tmp.unlink();report["method"]="gain_rejected"
    report["final"]=measure(video);report["final_failures"]=failures(report["final"])
    (a.package/"audio-correction.json").write_text(json.dumps(report,indent=2))
    print("AUDIO_CORRECTION "+json.dumps(report),flush=True)
if __name__=="__main__":main()
