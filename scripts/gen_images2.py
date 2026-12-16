"""Generate all 38 film stills with Pollinations `flux`, prep each to assets/img on the fly.

Resumable: a raw file in .tmp/raw2 (>20 KB) is skipped; a prepped asset newer than its
raw is skipped. Free tier allows ~1 image / 45 s, so run detached and let it work.
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

from PIL import Image, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.environ.get("IMG_MANIFEST") or os.path.join(ROOT, "script", "image_manifest_v2.json")
RAW = os.environ.get("IMG_RAW") or os.path.join(ROOT, ".tmp", "raw2")
OUT = os.path.join(ROOT, "assets", "img")
LOG = os.environ.get("IMG_LOG") or os.path.join(ROOT, ".tmp", "gen_images2.log")
STATUS = os.environ.get("IMG_STATUS") or os.path.join(ROOT, ".tmp", "gen_status2.json")
MIN_INTERVAL = 46.0
W, H = 1280, 720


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


def prep(raw_path, out_path):
    im = Image.open(raw_path).convert("RGB")
    w, h = im.size
    # drop the watermark strip at the bottom, then centre-crop to 16:9
    h2 = int(h * 0.9415)
    w2 = int(h2 * 16 / 9)
    if w2 > w:
        w2 = w
        h2 = int(w2 * 9 / 16)
    x0 = (w - w2) // 2
    im = im.crop((x0, 0, x0 + w2, h2)).resize((1920, 1080), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=82, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    im = ImageEnhance.Color(im).enhance(1.05)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, "JPEG", quality=91, progressive=True, optimize=True)
    return im.size


def main():
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    prefix, suffix = manifest["style_prefix"], manifest["style_suffix"]
    items = manifest["images"]
    state = {"started": datetime.now().isoformat(), "done": [], "failed": [], "pending": [i["id"] for i in items]}
    if os.path.exists(STATUS):
        try:
            state = json.load(open(STATUS, encoding="utf-8"))
            state.setdefault("done", [])
            state.setdefault("failed", [])
            state["pending"] = [i["id"] for i in items if i["id"] not in state["done"]]
        except Exception:
            pass
    write_status(state)
    last_req = 0.0

    for item in items:
        iid = item["id"]
        raw_path = os.path.join(RAW, iid + ".jpg")
        out_path = os.path.join(OUT, iid + ".jpg")
        if os.path.exists(out_path) and os.path.exists(raw_path) and os.path.getmtime(out_path) >= os.path.getmtime(raw_path):
            log(f"skip {iid} (prepped)")
            continue
        if not (os.path.exists(raw_path) and os.path.getsize(raw_path) > 20000):
            prompt = prefix + item["prompt"] + suffix
            url = (
                "https://image.pollinations.ai/prompt/"
                + urllib.parse.quote(prompt)
                + f"?width={W}&height={H}&model=flux&seed={item['seed']}&nologo=true&enhance=false"
            )
            ok = False
            for attempt in range(1, 8):
                wait = MIN_INTERVAL - (time.time() - last_req)
                if wait > 0:
                    time.sleep(wait)
                last_req = time.time()
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (film-art)"})
                    with urllib.request.urlopen(req, timeout=300) as r:
                        data = r.read()
                    if len(data) > 20000 and data[:3] == b"\xff\xd8\xff":
                        with open(raw_path, "wb") as f:
                            f.write(data)
                        log(f"OK {iid} {len(data)//1024}KB attempt {attempt}")
                        ok = True
                        break
                    log(f"BAD {iid} attempt {attempt} size={len(data)}")
                except urllib.error.HTTPError as e:
                    body = ""
                    try:
                        body = e.read().decode("utf-8", "replace")
                    except Exception:
                        pass
                    pause = 20
                    try:
                        j = json.loads(body)
                        err = j.get("error") or {}
                        msg = err.get("message", "")
                        if "Retry after" in msg:
                            pause = float(msg.split("Retry after")[1].split("s")[0].strip()) + 3
                        elif err.get("retry_after"):
                            pause = float(err["retry_after"]) + 3
                    except Exception:
                        pass
                    log(f"HTTP {e.code} {iid} attempt {attempt}: {body[:110]}")
                    time.sleep(pause)
                except Exception as e:  # noqa: BLE001
                    log(f"ERR {iid} attempt {attempt}: {type(e).__name__}: {e}")
                    time.sleep(12)
            if not ok:
                state["failed"].append(iid)
                state["pending"] = [x for x in state["pending"] if x != iid]
                write_status(state)
                log(f"FAIL {iid}")
                continue
        try:
            size = prep(raw_path, out_path)
            log(f"prep {iid} -> {size[0]}x{size[1]}")
            if iid not in state["done"]:
                state["done"].append(iid)
            state["failed"] = [x for x in state["failed"] if x != iid]
        except Exception as e:  # noqa: BLE001
            log(f"PREP FAIL {iid}: {type(e).__name__}: {e}")
            state["failed"].append(iid)
        state["pending"] = [x for x in state["pending"] if x != iid]
        write_status(state)

    log("ALL DONE")


if __name__ == "__main__":
    sys.exit(main())
