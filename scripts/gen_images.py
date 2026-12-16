"""Generate the film's concept-art stills via Pollinations (free tier: 1 image / ~45 s).

Resumable: skips ids that already have a raw file, enforces spacing, honours
retry-after on HTTP 402. Run detached; progress goes to .tmp/gen_images.log.
"""
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "script", "image_manifest.json")
OUT_DIR = os.path.join(ROOT, ".tmp", "raw")
LOG = os.path.join(ROOT, ".tmp", "gen_images.log")
STATUS = os.path.join(ROOT, ".tmp", "gen_status.json")
MIN_INTERVAL = 47.0
WIDTH, HEIGHT = 1920, 1080


def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def write_status(state):
    tmp = STATUS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATUS)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    prefix, suffix = manifest["style_prefix"], manifest["style_suffix"]
    items = manifest["images"]
    last_req = 0.0
    state = {"started": datetime.now(timezone.utc).isoformat(), "done": [], "failed": [], "pending": [i["id"] for i in items]}
    write_status(state)

    for item in items:
        out = os.path.join(OUT_DIR, item["id"] + ".jpg")
        if os.path.exists(out) and os.path.getsize(out) > 20000:
            log(f"skip {item['id']} (exists)")
            if item["id"] not in state["done"]:
                state["done"].append(item["id"])
                state["pending"] = [x for x in state["pending"] if x != item["id"]]
                write_status(state)
            continue

        prompt = prefix + item["prompt"] + suffix
        url = (
            "https://image.pollinations.ai/prompt/"
            + urllib.parse.quote(prompt)
            + f"?width={WIDTH}&height={HEIGHT}&model=sana&seed={item['seed']}&nologo=true"
        )
        ok = False
        for attempt in range(1, 7):
            wait = MIN_INTERVAL - (time.time() - last_req)
            if wait > 0:
                time.sleep(wait)
            last_req = time.time()
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (film-art-batch)"})
                with urllib.request.urlopen(req, timeout=300) as r:
                    data = r.read()
                if len(data) > 20000 and data[:3] == b"\xff\xd8\xff":
                    with open(out, "wb") as f:
                        f.write(data)
                    log(f"OK {item['id']} {len(data)//1024}KB attempt {attempt}")
                    ok = True
                    break
                log(f"BAD {item['id']} attempt {attempt} size={len(data)}")
            except urllib.error.HTTPError as e:
                body = ""
                try:
                    body = e.read().decode("utf-8", "replace")
                except Exception:
                    pass
                retry_after = None
                try:
                    j = json.loads(body)
                    ra = (j.get("error") or {}).get("retry_after")
                    if ra:
                        retry_after = float(ra)
                    ts = (j.get("error") or {}).get("timestamp")
                    if ts and "Retry after" in (j.get("error", {}).get("message", "")):
                        m = j["error"]["message"].split("Retry after")[1].split("s")[0].strip()
                        retry_after = max(float(m), retry_after or 0)
                except Exception:
                    pass
                if e.code == 402:
                    pause = (retry_after or 20) + 4
                    log(f"402 {item['id']} attempt {attempt}; sleeping {pause:.0f}s")
                    time.sleep(pause)
                else:
                    log(f"HTTP {e.code} {item['id']} attempt {attempt}: {body[:120]}")
                    time.sleep(15)
            except Exception as e:  # noqa: BLE001
                log(f"ERR {item['id']} attempt {attempt}: {type(e).__name__}: {e}")
                time.sleep(12)

        if ok:
            state["done"].append(item["id"])
        else:
            state["failed"].append(item["id"])
            log(f"FAIL {item['id']} after retries")
        state["pending"] = [x for x in state["pending"] if x != item["id"]]
        write_status(state)

    log("ALL DONE")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        log(f"FATAL: {type(exc).__name__}: {exc}")
        raise
