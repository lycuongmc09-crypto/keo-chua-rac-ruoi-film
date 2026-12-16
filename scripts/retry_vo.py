"""Re-fetch + process only the VO lines whose raw or duration is missing."""
import asyncio
import json
import os
import sys

import edge_tts

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_vo  # noqa: E402

MISS = ["c03_s09_l03"]


def lines_by_id():
    sp = json.load(open(build_vo.SCREENPLAY, encoding="utf-8"))
    out = {}
    for ch in sp["chapters"]:
        for sh in ch["shots"]:
            for ln in sh["lines"]:
                out[ln["id"]] = ln
    return out


async def fetch(ln):
    out = os.path.join(build_vo.RAW_DIR, ln["id"] + ".mp3")
    prof = build_vo.voices[ln["role"]]
    for attempt in range(1, 9):
        try:
            comm = edge_tts.Communicate(ln["say"], prof["voice"], rate=prof.get("rate", "+0%"))
            await asyncio.wait_for(comm.save(out), timeout=60)
            if os.path.exists(out) and os.path.getsize(out) > 1500:
                print("ok", ln["id"], os.path.getsize(out), flush=True)
                return True
        except Exception as e:  # noqa: BLE001
            print("fail", ln["id"], attempt, type(e).__name__, flush=True)
        if os.path.exists(out):
            try:
                os.remove(out)
            except OSError:
                pass
        await asyncio.sleep(2 + attempt)
    return False


async def main():
    ids = lines_by_id()
    sem = asyncio.Semaphore(2)

    async def one(mid):
        async with sem:
            return mid, await fetch(ids[mid])

    res = await asyncio.gather(*[one(m) for m in MISS])
    d = json.load(open(build_vo.DUR_FILE, encoding="utf-8"))
    for mid, ok in res:
        if ok:
            raw = os.path.join(build_vo.RAW_DIR, mid + ".mp3")
            if os.path.exists(raw):
                dur = build_vo.process(ids[mid])
                d[mid] = round(dur, 3)
                print("processed", mid, round(dur, 3), flush=True)
    json.dump(d, open(build_vo.DUR_FILE, "w", encoding="utf-8"), indent=1)
    print("missing now:", [k for k, v in d.items() if not v], flush=True)


asyncio.run(main())
