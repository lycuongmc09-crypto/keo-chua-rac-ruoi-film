"""Download the Google Fonts subsets (Vietnamese + latin) into assets/fonts and emit fonts.css."""
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, ".tmp", "fonts_google.css")
OUT_DIR = os.path.join(ROOT, "assets", "fonts")
os.makedirs(OUT_DIR, exist_ok=True)
css = open(SRC, encoding="utf-8").read()

blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*@font-face\s*\{(.*?)\}", css, re.S)
out_rules = []
for subset, body in blocks:
    def grab(prop):
        m = re.search(rf"{prop}:\s*([^;]+);", body)
        return m.group(1).strip() if m else ""
    fam = grab("font-family").strip("'\"")
    style = grab("font-style") or "normal"
    weight = grab("font-weight") or "400"
    url = re.search(r"url\(([^)]+)\)", body).group(1).strip("'\"")
    urange = grab("unicode-range")
    slug = fam.lower().replace(" ", "-")
    fname = f"{slug}-{weight}{'-italic' if style == 'italic' else ''}-{subset}.woff2"
    dest = os.path.join(OUT_DIR, fname)
    if not os.path.exists(dest):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            open(dest, "wb").write(r.read())
    out_rules.append(
        "@font-face{font-family:'%s';font-style:%s;font-weight:%s;font-display:swap;src:url('assets/fonts/%s') format('woff2');unicode-range:%s}"
        % (fam, style, weight, fname, urange)
    )
    print(f"{fam} {weight} {style} {subset} -> {fname} ({os.path.getsize(dest)//1024}KB)")

open(os.path.join(OUT_DIR, "fonts.css"), "w", encoding="utf-8").write("\n".join(out_rules) + "\n")
print(f"{len(out_rules)} rules -> assets/fonts/fonts.css")
