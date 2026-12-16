"""Structural validator for one chapter composition (acceptance command for chapter writers).

Usage: python scripts/validate_chapter.py ch01
Checks the HyperFrames contract + the project's CHAPTER_KIT rules that are statically knowable.
Exit code 0 = PASS, 1 = FAIL (prints every finding).
"""
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    handle_startendtag = handle_starttag


def main():
    if len(sys.argv) < 2:
        print("usage: python scripts/validate_chapter.py ch01")
        return 2
    cid = sys.argv[1].strip()
    errors = []
    warns = []
    path = os.path.join(ROOT, "compositions", cid + ".html")
    data_path = os.path.join(ROOT, "script", cid + ".json")
    if not os.path.exists(path):
        print(f"FAIL {cid}: missing {path}")
        return 1
    if not os.path.exists(data_path):
        print(f"FAIL {cid}: missing {data_path}")
        return 1
    raw = open(path, encoding="utf-8").read()
    data = json.load(open(data_path, encoding="utf-8"))
    dur = float(data["duration"])
    shots = data["shots"]

    # --- envelope ---------------------------------------------------------
    stripped = raw.strip()
    if not stripped.startswith("<template>"):
        errors.append("file must start with <template>")
    if not stripped.endswith("</template>"):
        errors.append("file must end with </template>")
    for needle, label in (("<style>", "<style>"), ("</style>", "</style>"), ("<div id=\"root\"", 'root <div id="root"'), ("<script>", "<script>"), ("</script>", "</script>")):
        if needle not in raw:
            errors.append(f"missing {label}")

    # split outer style / body / script
    m_style = re.search(r"<style>(.*?)</style>", raw, re.S)
    m_script = re.search(r"<script>(.*?)</script>", raw, re.S)
    css = m_style.group(1) if m_style else ""
    js = m_script.group(1) if m_script else ""
    body = raw
    if m_style:
        body = body.replace(m_style.group(0), "")
    if m_script:
        body = body.replace(m_script.group(0), "")

    # --- elements -----------------------------------------------------------
    p = Collector()
    try:
        p.feed(body)
    except Exception as e:  # noqa: BLE001
        errors.append(f"HTML parse error: {e}")
    tags = p.tags

    ids = {}
    for tag, attrs in tags:
        if "id" in attrs:
            i = attrs["id"]
            if i in ids:
                errors.append(f"duplicate id: {i}")
            ids[i] = (tag, attrs)
    root_ids = [i for i, (t, a) in ids.items() if i == "root"]
    if not root_ids:
        errors.append("missing id=root")
    else:
        a = ids["root"][1]
        if a.get("data-composition-id") != cid:
            errors.append(f'root data-composition-id is {a.get("data-composition-id")!r}, want {cid!r}')
        if a.get("data-width") != "1920" or a.get("data-height") != "1080":
            errors.append("root must declare data-width=1920 data-height=1080")

    for i in ids:
        if i != "root" and not i.startswith(cid + "-"):
            errors.append(f"id {i!r} is not prefixed {cid}-")

    # --- clips ----------------------------------------------------------------
    clip_els = [(i, a) for i, (t, a) in ids.items() if "clip" in (a.get("class") or "").split()]
    shot_els = [(ids[i][0], a) for i, a in clip_els if f"{cid}-shot" in (a.get("class") or "").split() or a.get("data-track-index") == "1"]
    if len(clip_els) != len(shots):
        errors.append(f"expected {len(shots)} .clip elements (the shots), found {len(clip_els)}: {[i for i, _ in clip_els][:6]}")
    for idx, sh in enumerate(shots):
        want_id = f"{cid}-{sh['id']}"
        tag, a = None, None
        if idx < len(shot_els):
            tag, a = shot_els[idx]
        if a is None:
            errors.append(f"shot {sh['id']}: missing <section class='clip {cid}-shot' id='{want_id}'>")
            continue
        if tag != "section":
            errors.append(f"shot {sh['id']}: expected <section>, got <{tag}>")
        if a.get("id") != want_id:
            errors.append(f"shot #{idx + 1}: id is {a.get('id')!r}, want {want_id!r} (order/ids must match {cid}.json)")
        if "clip" not in (a.get("class") or "").split():
            errors.append(f"{want_id}: class must include 'clip'")
        if f"{cid}-shot" not in (a.get("class") or "").split():
            warns.append(f"{want_id}: class should include {cid}-shot")
        try:
            ds = float(a.get("data-start", "nan"))
            dd = float(a.get("data-duration", "nan"))
        except ValueError:
            errors.append(f"{want_id}: data-start/data-duration must be numeric")
            continue
        if abs(ds - float(sh["start"])) > 0.002:
            errors.append(f"{want_id}: data-start={ds} != {sh['start']}")
        if abs(dd - float(sh["duration"])) > 0.002:
            errors.append(f"{want_id}: data-duration={dd} != {sh['duration']}")
        if a.get("data-track-index") != "1":
            warns.append(f"{want_id}: data-track-index should be 1")
    for i, a in clip_els:
        if a.get("data-track-index") != "1":
            errors.append(f"{i}: only shot sections may carry class=clip / track 1")
    for tag, a in tags:
        if "data-start" in a:
            i = a.get("id", "")
            if not (i.startswith(cid + "-") and f"{cid}-shot" in (a.get("class") or "").split()):
                errors.append(f"<{tag} id={i!r}> has data-start but is not a shot section")

    # --- assets -------------------------------------------------------------
    for tag, a in tags:
        if tag == "img":
            src = a.get("src", "")
            if not src.startswith("assets/img/") or not src.endswith(".jpg"):
                errors.append(f"img src {src!r} must be assets/img/<id>.jpg")
            elif not os.path.exists(os.path.join(ROOT, src.replace("/", os.sep))):
                errors.append(f"img src missing on disk: {src}")
        if tag in ("audio", "video", "iframe", "link"):
            errors.append(f"<{tag}> is not allowed in a chapter file")
        for attr in ("src", "href"):
            v = a.get(attr, "")
            if v.startswith("http") or v.startswith("//"):
                errors.append(f"external resource in <{tag} {attr}={v!r}>")
        if tag in ("h1", "h2", "h3", "p", "div", "span") and a.get("data-composition-src"):
            errors.append("sub-composition hosts are not allowed inside a chapter file")

    # --- JS contract --------------------------------------------------------
    if "gsap.timeline({ paused: true })" not in js and not re.search(r"gsap\.timeline\(\s*\{\s*paused:\s*true\s*\}\s*\)", js):
        errors.append("missing gsap.timeline({ paused: true })")
    if f'window.__timelines["{cid}"] = tl' not in js and f"window.__timelines['{cid}'] = tl" not in js:
        errors.append(f'missing window.__timelines["{cid}"] = tl')
    if "window.__timelines = window.__timelines || {}" not in js:
        warns.append("JS should do window.__timelines = window.__timelines || {} before registering")
    banned = [
        (r"Math\.random", "Math.random"),
        (r"Date\.now", "Date.now"),
        (r"repeat\s*:\s*-1", "repeat: -1"),
        (r"\bautoAlpha\b", "autoAlpha"),
        (r"\bvisibility\b", "visibility tween/property"),
        (r"\bdisplay\s*:", "display tween/property"),
        (r"tl\.play\s*\(", "tl.play()"),
        (r"\.play\s*\(\s*\)", ".play()"),
        (r"\bfetch\s*\(", "fetch()"),
        (r"XMLHttpRequest", "XMLHttpRequest"),
        (r"requestAnimationFrame", "requestAnimationFrame"),
        (r"\bsetTimeout\s*\(", "setTimeout"),
        (r"\bsetInterval\s*\(", "setInterval"),
        (r"addEventListener", "addEventListener"),
        (r"document\.querySelector", "document.querySelector"),
        (r"(?:gsap|tl)\.from\s*\(", "gsap/tl .from() (use fromTo)"),
        (r"gsap\.to\s*\(", "standalone gsap.to() (use tl.to)"),
        (r"gsap\.set\s*\(", "standalone gsap.set() (use tl.set)"),
        (r"crossorigin", "crossorigin"),
    ]
    for pat, label in banned:
        for m in re.finditer(pat, js):
            line = js.count("\n", 0, m.start()) + 1
            errors.append(f"banned JS token {label} (script line {line})")
    if re.search(r"https?://", re.sub(r"xmlns=['\"]http://www\.w3\.org/2000/svg['\"]", "", raw)):
        errors.append("external URL in chapter file (no network resources allowed)")
    if re.search(r"transform\s*:", css):
        errors.append("CSS 'transform:' found — put start transforms inside fromTo vars instead")
    for m in re.finditer(r'style="[^"]*transform\s*:[^"]*"', body):
        errors.append("inline style has transform: — set it inside fromTo")

    # CSS root styling
    if "#root" not in css:
        warns.append("no #root rule in <style> (scene root must be position:absolute; inset:0; overflow:hidden)")
    else:
        blk = css[css.find("#root"):]
        blk = blk[: blk.find("}") if "}" in blk else len(blk)]
        if "position" not in blk or "absolute" not in blk:
            warns.append("#root rule should be position:absolute; inset:0")
    # persistent fx
    for fx in ("grain", "dip"):
        if f'id="{cid}-{fx}"' not in raw:
            warns.append(f'missing persistent fx #{cid}-{fx}')
    if "step" not in js and "backgroundPosition" not in js and f'id="{cid}-grain"' in raw:
        warns.append("grain element present but no backgroundPosition drift tween found")

    # selectors exist
    sel_ids = set()
    for m in re.finditer(r'["\'](#[^"\']+)["\']', js):
        sel = m.group(1)
        for part in sel.split(","):
            part = part.strip()
            if not part.startswith("#"):
                continue
            mm = re.match(r"#([A-Za-z0-9_\-]+)", part)
            if mm:
                sel_ids.add(mm.group(1))
    for sid in sorted(sel_ids):
        if sid == "root":
            continue
        if sid not in ids:
            errors.append(f"JS selector #{sid} matches no element id")
    for imp in sorted(set(re.findall(r"#(" + re.escape(cid) + r"-[A-Za-z0-9_\-]+)", js))):
        if imp not in ids and imp not in sel_ids:
            errors.append(f"JS references #{imp} which is not an element id")
    # text elements referenced: must be non-empty; every h/p/div text? skip
    # timeline duration mention
    if str(cid) and "const DUR" not in js and "DUR =" not in js:
        warns.append("declare const DUR = chapter duration (used for grain repeat + bounds)")

    # text size sanity in CSS (min 28px)
    for m in re.finditer(r"font-size\s*:\s*([0-9.]+)px", css):
        if float(m.group(1)) < 28:
            errors.append(f"CSS font-size {m.group(1)}px < 28px")
    for m in re.finditer(r"font-size\s*:\s*([0-9.]+)px", body):
        if float(m.group(1)) < 28:
            errors.append(f"inline font-size {m.group(1)}px < 28px")

    # stats
    n_text = len(re.findall(r"\btl\.(?:fromTo|to|set)\s*\(", js))
    print(f"validate {cid}: file={os.path.getsize(path)//1024}KB shots={len(shots)} ids={len(ids)} timeline_calls={n_text} dur={dur}")
    for w in warns:
        print("  WARN", w)
    if errors:
        for e in errors:
            print("  FAIL", e)
        print(f"FAIL {cid}: {len(errors)} error(s)")
        return 1
    print(f"PASS {cid}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
