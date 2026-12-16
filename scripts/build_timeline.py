"""Compute the master timeline from screenplay.json + measured VO durations.

Writes script/timeline.json with absolute times (seconds) for every chapter,
shot, line and audio clip. This file is the timing contract for compositions.
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP = os.path.join(ROOT, "script", "screenplay.json")
DUR = os.path.join(ROOT, ".tmp", "vo_durations.json")
OUT = os.path.join(ROOT, "script", "timeline.json")
DEFAULT_GAP = 0.32
FPS = 24
SHOT_ROUND = 1.0 / FPS
# Lines rendered as bespoke hero typography inside the scene (no subtitle pill).
HERO_LINES = {
    "c01_s13_l07": "CHÚNG TA LÀ GIA SÚC (kinetic type sequence)",
    "c02_s03_l02": "THỨ TỰ ƯU TIÊN",
    "c02_s12_l03": "KHÔNG CHẾT ĐƯỢC. ÍT NHẤT LÀ CHƯA PHẢI BÂY GIỜ.",
    "c03_s02_l03": "ĐẾN ĐÂY...",
    "c03_s08_l02": "ĐỂ SỐNG.",
    "c03_s08_l05": "HỪM. THÚ VỊ.",
    "c03_s09_l04": "CẤP F SAO? ... KHÔNG CÒN LÀ 'NGƯỜI' ...",
    "c03_s10_l03": "NGUY HIỂM... CẦN MẠNH HƠN... CẦN ĂN NHIỀU HƠN...",
}


def q(t):
    # round up to frame grid
    return math.ceil(t * FPS - 1e-6) / FPS


def main():
    sp = json.load(open(SP, encoding="utf-8"))
    dur = json.load(open(DUR, encoding="utf-8"))
    out = {"fps": FPS, "series_title": sp["series_title"], "episode_title": sp["episode_title"], "chapters": []}
    total = 0.0
    for ch in sp["chapters"]:
        ch_start = total
        cursor = 0.0
        shots_out = []
        for sh in ch["shots"]:
            shot = {"id": sh["id"], "image": sh.get("image"), "slug": sh.get("slug", ""), "lines": []}
            if sh.get("card"):
                shot["card"] = sh["card"]
            if "fixed_dur" in sh:
                d = q(sh["fixed_dur"])
                shot["duration"] = d
                shot["start"] = q(cursor)
                shot["end"] = q(cursor + d)
                shot["start_abs"] = round(ch_start + shot["start"], 4)
                shot["end_abs"] = round(ch_start + shot["end"], 4)
                cursor += d
                shots_out.append(shot)
                continue
            lead = sh.get("lead", 0.5)
            tail = sh.get("tail", 0.6)
            t = lead
            for ln in sh["lines"]:
                d = dur.get(ln["id"], 0.0)
                if d <= 0:
                    print("WARN missing duration for", ln["id"])
                    d = max(0.8, len(ln["say"].split()) / 2.6)
                gap = ln.get("gap", DEFAULT_GAP)
                shot["lines"].append({
                    "id": ln["id"], "role": ln["role"], "say": ln["say"], "sub": ln.get("sub", ln["say"]),
                    "audio": f"assets/audio/vo/{ln['id']}.mp3",
                    "caption": ln["id"] not in HERO_LINES,
                    "hero": HERO_LINES.get(ln["id"], ""),
                    "rel_start": round(t, 4), "duration": round(d, 4), "rel_end": round(t + d, 4),
                })
                t += d + gap
            total_d = q(t - (sh["lines"][-1].get("gap", DEFAULT_GAP) if sh["lines"] else 0) + tail)
            shot["duration"] = total_d
            shot["start"] = q(cursor)
            shot["end"] = q(cursor + total_d)
            shot["start_abs"] = round(ch_start + shot["start"], 4)
            shot["end_abs"] = round(ch_start + shot["end"], 4)
            for l in shot["lines"]:
                l["start"] = round(shot["start_abs"] + l["rel_start"], 4)
                l["end"] = round(shot["start_abs"] + l["rel_end"], 4)
            cursor += total_d
            shots_out.append(shot)
        ch_dur = q(cursor)
        out["chapters"].append({
            "id": ch["id"], "number": ch["number"], "title": ch["title"],
            "start": round(ch_start, 4), "duration": ch_dur, "end": round(ch_start + ch_dur, 4),
            "shots": shots_out,
        })
        total = q(ch_start + ch_dur)
    out["duration"] = round(total, 4)
    out["fps"] = FPS
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # per-chapter local-time files for scene writers
    for c in out["chapters"]:
        cs = c["start"]
        chap = {
            "id": c["id"], "number": c["number"], "title": c["title"], "duration": c["duration"],
            "series_title": out["series_title"], "episode_title": out["episode_title"],
            "shots": [],
        }
        for s in c["shots"]:
            so = {
                "id": s["id"], "image": s.get("image"), "slug": s.get("slug", ""),
                "start": round(s["start"] - cs, 4), "duration": s["duration"], "end": round(s["end"] - cs, 4),
                "lines": [],
            }
            if s.get("card"):
                so["card"] = s["card"]
            for ln in s["lines"]:
                so["lines"].append({
                    "id": ln["id"], "role": ln["role"], "sub": ln["sub"], "say": ln["say"],
                    "audio": ln["audio"], "caption": ln.get("caption", True), "hero": ln.get("hero", ""),
                    "start": round(ln["start"] - cs, 4), "duration": ln["duration"],
                    "end": round(ln["end"] - cs, 4),
                    "rel_start": round(ln["rel_start"], 4),
                })
            chap["shots"].append(so)
        json.dump(chap, open(os.path.join(ROOT, "script", f"{c['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"TOTAL {total:.2f}s = {int(total//60)}m {total%60:05.2f}s @ {FPS}fps = {round(total*FPS)} frames")
    for c in out["chapters"]:
        nl = sum(len(s["lines"]) for s in c["shots"])
        print(f"  {c['id']}: {c['duration']:.2f}s ({int(c['duration']//60)}m {c['duration']%60:05.2f}s), {len(c['shots'])} shots, {nl} lines, hits {c['start']:.2f}-{c['end']:.2f}")
        for s in c["shots"]:
            print(f"    {s['id']:<10} {s['start']:7.2f} -> {s['end']:7.2f} ({s['duration']:5.2f}s) {s.get('image','')} lines={len(s['lines'])}")


if __name__ == "__main__":
    main()
