"""Write neutral stub chapter compositions (kit skeleton) so root/captions/audio can be
assembled and tested before the real chapter writers land. Overwritten afterwards."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stub(cid):
    data = json.load(open(os.path.join(ROOT, "script", cid + ".json"), encoding="utf-8"))
    dur = data["duration"]
    shots = data["shots"]
    n = cid[2:]
    sections = []
    tweens = []
    for sh in shots:
        cam = f"{cid}-{sh['id']}-cam"
        sections.append(
            f'    <section class="clip {cid}-shot" id="{cid}-{sh["id"]}" data-start="{sh["start"]}" data-duration="{sh["duration"]}" data-track-index="1">\n'
            f'      <div class="{cid}-cam" id="{cam}" data-layout-allow-overflow><img class="{cid}-bg" src="assets/img/{sh["image"]}.jpg" alt="" /></div>\n'
            f'    </section>'
        )
        tweens.append(
            f'      tl.fromTo("#{cam}", {{ scale: 1.06 }}, {{ scale: 1.14, duration: {sh["duration"]}, ease: "none" }}, {sh["start"]});'
        )
    html = f"""<template>
  <style>
    #root {{
      position: absolute; inset: 0; overflow: hidden;
      background: #05080A; color: #EDE6D6;
      font-family: "Be Vietnam Pro", sans-serif;
    }}
    .{cid}-shot {{ position: absolute; inset: 0; overflow: hidden; z-index: 1; background: #05080A; }}
    .{cid}-cam {{ position: absolute; left: -3%; top: -3%; width: 106%; height: 106%; }}
    .{cid}-bg {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; display: block; }}
    .{cid}-fx {{ position: absolute; inset: 0; pointer-events: none; }}
    .{cid}-grain {{
      z-index: 7; opacity: 0.07; mix-blend-mode: overlay; background-size: 360px 360px;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='360' height='360'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.86' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    }}
    .{cid}-dip {{ z-index: 8; background: #05080A; opacity: 0; }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
{chr(10).join(sections)}
    <div class="{cid}-fx {cid}-grain" id="{cid}-grain"></div>
    <div class="{cid}-fx {cid}-dip" id="{cid}-dip"></div>
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const DUR = {dur};
      const reps = Math.max(1, Math.ceil(DUR / 4));
{chr(10).join(tweens)}
      tl.fromTo("#{cid}-dip", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.7, ease: "power2.out" }}, 0);
      tl.fromTo("#{cid}-grain", {{ backgroundPosition: "0px 0px" }}, {{ backgroundPosition: "180px 120px", duration: 4, ease: "steps(23)", repeat: reps - 1 }}, 0);
      tl.to("#{cid}-dip", {{ opacity: 1, duration: 0.6, ease: "power2.in" }}, Math.max(0, DUR - 0.6));
      window.__timelines["{cid}"] = tl;
    }})();
  </script>
</template>
"""
    open(os.path.join(ROOT, "compositions", cid + ".html"), "w", encoding="utf-8").write(html)
    print(f"stub {cid}: {len(shots)} shots, dur={dur}")


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
    for cid in sys.argv[1:] or ["ch01", "ch02", "ch03"]:
        stub(cid)
