"""Generate per-line Vietnamese voiceover with edge-tts, post-process per role, measure durations."""
import asyncio
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENPLAY = os.path.join(ROOT, "script", "screenplay.json")
RAW_DIR = os.path.join(ROOT, ".tmp", "vo_raw")
VO_DIR = os.path.join(ROOT, "assets", "audio", "vo")
DUR_FILE = os.path.join(ROOT, ".tmp", "vo_durations.json")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(VO_DIR, exist_ok=True)

sp = json.load(open(SCREENPLAY, encoding="utf-8"))
voices = sp["voices"]
lines = []
for ch in sp["chapters"]:
    for sh in ch["shots"]:
        for ln in sh["lines"]:
            lines.append(ln)

import edge_tts  # noqa: E402

sem = asyncio.Semaphore(4)


async def fetch(ln):
    out = os.path.join(RAW_DIR, ln["id"] + ".mp3")
    if os.path.exists(out) and os.path.getsize(out) > 1500:
        return ln["id"], True, "cached"
    prof = voices[ln["role"]]
    async with sem:
        for attempt in range(1, 7):
            try:
                comm = edge_tts.Communicate(ln["say"], prof["voice"], rate=prof.get("rate", "+0%"))
                await asyncio.wait_for(comm.save(out), timeout=40)
                if os.path.exists(out) and os.path.getsize(out) > 1500:
                    return ln["id"], True, "ok"
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"
                try:
                    if os.path.exists(out) and os.path.getsize(out) < 1500:
                        os.remove(out)
                except OSError:
                    pass
                await asyncio.sleep(2 * attempt)
        return ln["id"], False, err


def ffprobe_dur(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True,
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def fx_chain(prof):
    p = prof.get("pitch", 1.0)
    fx = prof.get("fx", "clean")
    parts = ["silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB:start_silence=0.04",
             "areverse",
             "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB:start_silence=0.10",
             "areverse"]
    # pitch shift preserving duration
    if abs(p - 1.0) > 0.001:
        parts += [f"asetrate=24000*{p:.4f}", f"atempo={1.0/p:.4f}", "aresample=44100"]
    else:
        parts += ["aresample=44100"]
    if fx == "metal":
        parts += ["highpass=f=90", "lowpass=f=7500", "aecho=0.8:0.55:26:0.14", "equalizer=f=1800:t=q:w=1.2:g=2.5"]
    elif fx == "hall":
        parts += ["highpass=f=65", "lowpass=f=6800", "aecho=0.8:0.88:110|230:0.28|0.16"]
    elif fx == "pa":
        parts += ["highpass=f=280", "lowpass=f=3600", "acompressor=threshold=-18dB:ratio=4:makeup=2", "aecho=0.8:0.6:70|150:0.22|0.1"]
    elif fx == "whisper":
        parts += ["highpass=f=90", "lowpass=f=4200", "aecho=0.8:0.9:170|290|430:0.32|0.22|0.14", "equalizer=f=1200:t=q:w=1.5:g=2"]
    elif fx == "close":
        parts += ["highpass=f=70", "equalizer=f=220:t=q:w=1:g=1.2", "acompressor=threshold=-16dB:ratio=2.5:makeup=1.5"]
    else:  # clean / narrator
        parts += ["highpass=f=65", "equalizer=f=180:t=q:w=1:g=0.8", "acompressor=threshold=-14dB:ratio=2:makeup=1", "loudnorm=I=-17:TP=-1.5:LRA=9"]
    return ",".join(parts)


def process(ln):
    raw = os.path.join(RAW_DIR, ln["id"] + ".mp3")
    out = os.path.join(VO_DIR, ln["id"] + ".mp3")
    prof = voices[ln["role"]]
    chain = fx_chain(prof)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", chain, "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        # fallback: plain copy encode
        print(f"[fx-fail] {ln['id']}: {r.stderr[-200:]}")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", out], check=True)
    return ffprobe_dur(out)


async def main():
    results = await asyncio.gather(*[fetch(ln) for ln in lines])
    bad = [r for r in results if not r[1]]
    ok = sum(1 for r in results if r[1])
    print(f"TTS done: {ok}/{len(lines)} ok, {len(bad)} failed")
    for b in bad[:10]:
        print("  FAIL", b)
    durations = {}
    total = 0.0
    for ln in lines:
        raw = os.path.join(RAW_DIR, ln["id"] + ".mp3")
        if not os.path.exists(raw) or os.path.getsize(raw) < 1500:
            durations[ln["id"]] = 0.0
            continue
        d = process(ln)
        durations[ln["id"]] = round(d, 3)
        total += d
    json.dump(durations, open(DUR_FILE, "w", encoding="utf-8"), indent=1)
    words = sum(len(ln["say"].split()) for ln in lines)
    print(f"lines={len(lines)} words={words} vo_seconds={total:.1f} ({total/60:.2f} min) avg_rate={words/max(total,1):.2f} w/s")


if __name__ == "__main__":
    asyncio.run(main())
