"""Re-process ALL raw VO lines with modern ffmpeg (imageio-ffmpeg build): trim head/tail
silence, per-role pitch + close/metal/hall/pa/whisper FX, loudness-normalise, then
overwrite assets/audio/vo/<id>.mp3 and .tmp/vo_durations.json (measured final durations).
"""
import json
import os
import re
import subprocess
from concurrent.futures import ProcessPoolExecutor

import imageio_ffmpeg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, ".tmp", "vo_raw")
VO_DIR = os.path.join(ROOT, "assets", "audio", "vo")
DUR_FILE = os.path.join(ROOT, ".tmp", "vo_durations.json")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FFPROBE = "ffprobe"

sp = json.load(open(os.path.join(ROOT, "script", "screenplay.json"), encoding="utf-8"))
VOICES = sp["voices"]
LINES = [ln for ch in sp["chapters"] for sh in ch["shots"] for ln in sh["lines"]]

LOUD = "loudnorm=I=-17:TP=-1.5:LRA=9,aresample=44100"


def chain(prof):
    p = prof.get("pitch", 1.0)
    fx = prof.get("fx", "clean")
    parts = []
    if abs(p - 1.0) > 0.001:
        parts += [f"asetrate=24000*{p:.4f}", f"atempo={1.0 / p:.4f}", "aresample=44100"]
    parts += [
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB:start_silence=0.05",
        "areverse",
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB:start_silence=0.14",
        "areverse",
    ]
    if fx == "metal":
        parts += ["highpass=f=90", "lowpass=f=7400", "equalizer=f=1700:t=q:w=1.2:g=2.5",
                  "aecho=0.8:0.5:26:0.12", "acompressor=threshold=-16dB:ratio=3:makeup=1.6"]
    elif fx == "hall":
        parts += ["highpass=f=70", "lowpass=f=6800", "aecho=0.8:0.85:95|210:0.22|0.12",
                  "acompressor=threshold=-16dB:ratio=2.5:makeup=1.4"]
    elif fx == "pa":
        parts += ["highpass=f=260", "lowpass=f=3800", "acompressor=threshold=-18dB:ratio=4:makeup=2",
                  "aecho=0.8:0.6:70|150:0.22|0.1"]
    elif fx == "whisper":
        parts += ["highpass=f=120", "lowpass=f=4200", "equalizer=f=1200:t=q:w=1.5:g=2",
                  "aecho=0.8:0.9:150|270|410:0.3|0.2|0.12"]
    else:  # close / clean
        parts += ["highpass=f=68", "equalizer=f=190:t=q:w=1:g=1.4", "equalizer=f=3000:t=q:w=1.2:g=0.8",
                  "acompressor=threshold=-15dB:ratio=3:makeup=1.6"]
    parts += [LOUD]
    return ",".join(parts)


def probe(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def job(ln):
    raw = os.path.join(RAW_DIR, ln["id"] + ".mp3")
    out = os.path.join(VO_DIR, ln["id"] + ".mp3")
    if not os.path.exists(raw) or os.path.getsize(raw) < 1500:
        return ln["id"], 0.0, "no-raw"
    af = chain(VOICES[ln["role"]])
    r = subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", raw, "-af", af,
                        "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", out],
                       capture_output=True, text=True, errors="replace")
    if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 1500:
        r2 = subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", raw,
                             "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", out],
                            capture_output=True, text=True, errors="replace")
        return ln["id"], probe(out), "fallback:" + (r.stderr.strip().splitlines()[-1][:160] if r.stderr else "?")
    return ln["id"], probe(out), "ok"


def main():
    os.makedirs(VO_DIR, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(job, LINES, chunksize=4))
    durations = {}
    bad = []
    for lid, d, status in results:
        durations[lid] = round(d, 3)
        if status != "ok":
            bad.append((lid, status))
    json.dump(durations, open(DUR_FILE, "w", encoding="utf-8"), indent=1)
    total = sum(durations.values())
    words = sum(len(ln["say"].split()) for ln in LINES)
    print(f"processed={len(results)} ok={sum(1 for r in results if r[2] == 'ok')} bad={len(bad)}")
    for b in bad[:12]:
        print("  ", b[0], b[1][:150])
    print(f"vo_total={total:.1f}s ({total / 60:.2f} min) words={words} rate={words / max(total, 1):.2f} w/s")
    print("zero:", [k for k, v in durations.items() if v <= 0])


if __name__ == "__main__":
    main()
