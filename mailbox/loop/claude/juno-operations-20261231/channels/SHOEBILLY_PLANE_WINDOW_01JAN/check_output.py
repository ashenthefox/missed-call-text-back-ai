"""Independent generic MP4 acceptance sanity check. Requires FFmpeg/FFprobe.
Usage: python check_output.py <actual-master.mp4> <expected-duration-seconds> <expected-frames>
This is a portable example, not the private production proof.
"""
import json, re, subprocess, sys
from pathlib import Path

def call(*args):
    return subprocess.check_output(list(args), stderr=subprocess.STDOUT)

def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    path=Path(sys.argv[1]); expected_duration=float(sys.argv[2]); expected_frames=int(sys.argv[3])
    probe=json.loads(call("ffprobe","-v","error","-count_frames","-show_streams","-show_format","-of","json",str(path)))
    v=next(s for s in probe["streams"] if s["codec_type"]=="video")
    a=next(s for s in probe["streams"] if s["codec_type"]=="audio")
    decode=subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],capture_output=True)
    scan=subprocess.run(["ffmpeg","-hide_banner","-i",str(path),"-vf","blackdetect=d=0.12:pic_th=0.98:pix_th=0.10,freezedetect=n=-58dB:d=0.35","-an","-f","null","-"],capture_output=True,text=True)
    audio=subprocess.run(["ffmpeg","-nostats","-i",str(path),"-af","ebur128=peak=true","-vn","-f","null","-"],capture_output=True,text=True)
    summary=audio.stderr[audio.stderr.rfind("Summary"):]
    lufs=float(re.search(r"I:\s+(-?[\d.]+)",summary).group(1))
    peak=float(re.search(r"Peak:\s+(-?[\d.]+)",summary).group(1))
    pts=json.loads(call("ffprobe","-v","error","-select_streams","v:0","-show_frames","-show_entries","frame=best_effort_timestamp_time","-of","json",str(path)))["frames"]
    pts=[float(f["best_effort_timestamp_time"]) for f in pts]
    gates={"h264_1080x1920_cfr60":v["codec_name"]=="h264" and (v["width"],v["height"])==(1080,1920) and v["avg_frame_rate"]=="60/1","duration":abs(float(probe["format"]["duration"])-expected_duration)<.06,"decoded_frames":len(pts)==expected_frames==int(v["nb_read_frames"]),"cfr_timestamp_spacing":all(abs(y-x-1/60)<.00001 for x,y in zip(pts,pts[1:])),"decode_clean":decode.returncode==0 and not decode.stderr,"no_black_over_120ms":scan.returncode==0 and "black_start:" not in scan.stderr,"no_freezes_over_350ms":scan.returncode==0 and "freeze_start:" not in scan.stderr,"loudness_peak":abs(lufs+16)<.7 and peak<=-1,"audio_aac":a["codec_name"]=="aac"}
    print(json.dumps({"gates":gates,"lufs":lufs,"peak_dbtp":peak,"manual_visual_and_blind_asr_checks_required":True},indent=2))
    raise SystemExit(0 if all(gates.values()) else 2)
if __name__=="__main__":main()
