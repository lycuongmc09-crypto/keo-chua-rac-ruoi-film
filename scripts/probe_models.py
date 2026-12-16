"""Probe Pollinations models with a short subject-first prompt; save results for review."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, ".tmp")
LOG = os.path.join(OUT, "probe_models.log")
os.makedirs(OUT, exist_ok=True)

PROMPT = (
    "Macro photo of a small round translucent amber candy glowing warm orange like a "
    "beating heart, resting on wet mossy concrete rubble in a dark alley at night, "
    "shallow depth of field, realistic, cinematic"
)
TESTS = [("flux", PROMPT), ("turbo", PROMPT), ("sana", PROMPT),
         ("flux", "Portrait photo of a gaunt 18-year-old Vietnamese boy with sharp cheekbones, "
                  "hollow cheeks, short messy black hair, worn grey school uniform, standing in a "
                  "dim concrete room, cold teal light, film still, realistic")]


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    open(LOG, "a", encoding="utf-8").write(line + "\n")


def main():
    last = 0.0
    for i, (model, prompt) in enumerate(TESTS):
        out = os.path.join(OUT, f"probe_{i}_{model}.jpg")
        url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
               + f"?width=1280&height=720&model={model}&seed={100 + i}&nologo=true")
        ok = False
        for attempt in range(1, 6):
            wait = 48.0 - (time.time() - last)
            if wait > 0:
                time.sleep(wait)
            last = time.time()
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (probe)"})
                with urllib.request.urlopen(req, timeout=240) as r:
                    data = r.read()
                if len(data) > 20000 and data[:3] == b"\xff\xd8\xff":
                    open(out, "wb").write(data)
                    log(f"OK {model} #{i} {len(data) // 1024}KB attempt {attempt} -> {os.path.basename(out)}")
                    ok = True
                    break
                log(f"BAD {model} #{i} attempt {attempt} size={len(data)}")
            except urllib.error.HTTPError as e:
                body = ""
                try:
                    body = e.read().decode("utf-8", "replace")
                except Exception:
                    pass
                pause = 15
                try:
                    j = json.loads(body)
                    err = j.get("error") or {}
                    msg = err.get("message", "")
                    if "Retry after" in msg:
                        pause = float(msg.split("Retry after")[1].split("s")[0].strip()) + 3
                    if err.get("retry_after"):
                        pause = max(pause, float(err["retry_after"]) + 3)
                except Exception:
                    pass
                log(f"HTTP {e.code} {model} #{i} attempt {attempt}: {body[:100]} pause={pause:.0f}")
                time.sleep(pause)
            except Exception as exc:  # noqa: BLE001
                log(f"ERR {model} #{i} attempt {attempt}: {type(exc).__name__}: {exc}")
                time.sleep(10)
        if not ok:
            log(f"FAIL {model} #{i}")
    log("PROBE DONE")


if __name__ == "__main__":
    main()
