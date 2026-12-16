"""Generate compositions/captions.html (data-track-kind="captions") from script/timeline.json.

One caption group per spoken line that is not rendered as hero typography inside a
chapter. Times are absolute film seconds. The role colours the 5px left rule.
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = os.path.join(ROOT, "script", "timeline.json")
OUT = os.path.join(ROOT, "compositions", "captions.html")

ROLE_COLOR = {
    "narrator": "#9FB4BA",
    "tanvu": "#FFB03B",
    "kid": "#E8C27A",
    "laohac": "#6FC3B8",
    "giamkhao": "#D9524C",
    "modung": "#E4DECA",
    "gv_nu": "#CE93BE",
    "gv_lua": "#FF7A3C",
    "hocvienA": "#8E9AA4",
    "hethong": "#FF5A4A",
    "tbaocell": "#FF8A2A",
}


def main():
    tl = json.load(open(TL, encoding="utf-8"))
    clips = []
    tweens = []
    n = 0
    for c in tl["chapters"]:
        for s in c["shots"]:
            for ln in s["lines"]:
                if not ln.get("caption", True):
                    continue
                n += 1
                start = ln["start"]
                dur = max(ln["duration"], 0.4)
                cdur = dur + 0.10
                cid = "cap-" + ln["id"]
                color = ROLE_COLOR.get(ln["role"], "#9FB4BA")
                text = html.escape(ln["sub"])
                clips.append(
                    f'    <div class="clip cap-clip" id="{cid}" data-start="{start:.3f}" data-duration="{cdur:.3f}" data-track-index="1">\n'
                    f'      <div class="cap-wrap"><div class="cap-box" id="{cid}-box" style="--cap:{color}"><p class="cap-text">{text}</p></div></div>\n'
                    f'    </div>'
                )
                tweens.append(
                    f'      tl.fromTo("#{cid}-box", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.16, ease: "power2.out" }}, {start:.3f});\n'
                    f'      tl.to("#{cid}-box", {{ y: -6, opacity: 0, duration: 0.12, ease: "power1.in" }}, {start + dur - 0.02:.3f});'
                )
    out = f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
      overflow: hidden;
      pointer-events: none;
    }}
    .cap-clip {{
      position: absolute;
      inset: 0;
    }}
    .cap-wrap {{
      position: absolute;
      left: 0;
      right: 0;
      bottom: 58px;
      display: flex;
      justify-content: center;
      padding: 0 150px;
    }}
    .cap-box {{
      max-width: 1560px;
      background: rgba(5, 8, 10, 0.82);
      border-left: 5px solid var(--cap, #9fb4ba);
      border-radius: 2px;
      padding: 11px 36px 13px 26px;
      box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
      opacity: 0;
    }}
    .cap-text {{
      margin: 0;
      font-family: "Be Vietnam Pro", sans-serif;
      font-weight: 600;
      font-size: 37px;
      line-height: 1.34;
      letter-spacing: 0.002em;
      color: #f5efe2;
      text-wrap: balance;
    }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
{chr(10).join(clips)}
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
    open(OUT, "w", encoding="utf-8").write(out)
    print(f"captions.html written: {n} caption groups")


if __name__ == "__main__":
    main()
