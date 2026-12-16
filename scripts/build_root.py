"""Generate index.html (root composition) from script/timeline.json + script/sfx_cues.json.

Root holds only scene hosts + all audio (VO, SFX, score) and one paused main timeline.
Audio is placed at absolute film time; chapters are mounted sequentially.
"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = os.path.join(ROOT, "script", "timeline.json")
SFX = os.path.join(ROOT, "script", "sfx_cues.json")
FONTS = os.path.join(ROOT, "assets", "fonts", "fonts.css")
OUT = os.path.join(ROOT, "index.html")

MUSIC_GAIN = {"ch01": 0.42, "ch02": 0.38, "ch03": 0.40}
_dur_cache = {}


def audio_dur(path):
    if path in _dur_cache:
        return _dur_cache[path]
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    )
    _dur_cache[path] = float(r.stdout.strip())
    return _dur_cache[path]


def f(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def main():
    tl = json.load(open(TL, encoding="utf-8"))
    fonts_css = open(FONTS, encoding="utf-8").read().strip()
    total = tl["duration"]
    chapters = tl["chapters"]

    shot_abs = {}
    line_abs = {}
    for c in chapters:
        for s in c["shots"]:
            shot_abs[s["id"]] = (s["start_abs"], s["duration"])
            for ln in s["lines"]:
                line_abs[ln["id"]] = (ln["start"], ln["duration"])

    hosts = []
    for i, c in enumerate(chapters):
        hosts.append(
            f'    <div id="{c["id"]}" class="hf-host" data-composition-id="{c["id"]}" '
            f'data-composition-src="compositions/{c["id"]}.html" '
            f'data-start="{f(c["start"])}" data-duration="{f(c["duration"])}" '
            f'data-track-index="{i + 1}" data-track-kind="graphics" style="z-index:{i + 2}"></div>'
        )
    hosts.append(
        f'    <div id="captions" class="hf-host" data-composition-id="captions" '
        f'data-composition-src="compositions/captions.html" data-start="0" data-duration="{f(total)}" '
        f'data-track-index="20" data-track-kind="captions" style="z-index:9"></div>'
    )

    audio = []
    n_vo = n_sfx = 0
    for ci, c in enumerate(chapters):
        audio.append(
            f'    <audio id="music-{c["id"]}" class="clip" src="assets/audio/music/bed_{c["id"]}.mp3" '
            f'data-start="{f(c["start"])}" data-duration="{f(c["duration"])}" '
            f'data-volume="{MUSIC_GAIN.get(c["id"], 0.4)}" data-fade-in="1.5" data-fade-out="2.5" '
            f'data-track-index="{230 + ci}"></audio>'
        )
    for c in chapters:
        for s in c["shots"]:
            for ln in s["lines"]:
                n_vo += 1
                audio.append(
                    f'    <audio id="vo-{ln["id"]}" class="clip" src="{ln["audio"]}" '
                    f'data-start="{f(ln["start"])}" data-duration="{f(ln["duration"])}" '
                    f'data-volume="1" data-track-index="200"></audio>'
                )

    missing_cues = []
    if os.path.exists(SFX):
        cues = json.load(open(SFX, encoding="utf-8"))
        for i, cue in enumerate(cues):
            sid = cue.get("shot")
            if cue.get("line"):
                lid = cue["line"]
                if lid not in line_abs:
                    missing_cues.append(lid)
                    continue
                lstart, ldur = line_abs[lid]
                start = lstart + cue.get("at", 0.0) + cue.get("frac", 0.0) * ldur
                end_limit = lstart + ldur + 2.0
            elif sid in shot_abs:
                start = shot_abs[sid][0] + cue.get("at", 0.0)
                end_limit = shot_abs[sid][0] + shot_abs[sid][1] + 4.0
            else:
                missing_cues.append(str(sid))
                continue
            sfx_name = cue["sfx"]
            path = os.path.join(ROOT, "assets", "audio", "sfx", sfx_name + ".mp3")
            if not os.path.exists(path):
                missing_cues.append(sfx_name)
                continue
            full = audio_dur(path)
            dur = min(cue.get("dur", full), full)
            start = max(0.0, min(start, total - 0.1))
            dur = min(dur, total - start)
            attrs = [
                f'id="sfx-{i:03d}-{sfx_name}"',
                'class="clip"',
                f'src="assets/audio/sfx/{sfx_name}.mp3"',
                f'data-start="{f(start)}"',
                f'data-duration="{f(dur)}"',
                f'data-volume="{cue.get("vol", 0.7)}"',
                f'data-track-index="{210 + (i % 20)}"',
            ]
            if cue.get("fade_in"):
                attrs.append(f'data-fade-in="{cue["fade_in"]}"')
            if cue.get("fade_out"):
                attrs.append(f'data-fade-out="{cue["fade_out"]}"')
            audio.append("    <audio " + " ".join(attrs) + "></audio>")
            n_sfx += 1
    if missing_cues:
        print("WARN missing sfx cues:", missing_cues)

    html = f"""<!doctype html>
<html lang="vi">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>KẸO CHÚA RÁC RƯỞI — Tập 1: Viên kẹo của Chúa và chiếc lồng kính</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
{fonts_css}
      html, body {{
        margin: 0;
        padding: 0;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #05080a;
      }}
      #root {{
        position: relative;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #05080a;
      }}
      .hf-host {{
        position: absolute;
        left: 0;
        top: 0;
        width: 1920px;
        height: 1080px;
      }}
      audio {{
        display: none;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-fps="24" data-duration="{f(total)}">
{chr(10).join(hosts)}
      <!-- audio: {n_vo} VO lines, {n_sfx} SFX cues, {len(chapters)} score beds -->
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(OUT, "w", encoding="utf-8").write(html)
    print(f"index.html written: duration={total:.2f}s ({int(total // 60)}m {total % 60:04.1f}s) vo={n_vo} sfx={n_sfx}")


if __name__ == "__main__":
    main()
