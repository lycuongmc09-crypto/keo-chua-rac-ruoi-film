# CHAPTER KIT — how to write `compositions/chNN.html`

Read `SPEC.md` first (look, beats, banned list). This file is the mechanical contract.
Each chapter is **one self-contained file**: `<template>` → `<style>` → root `<div>` → `<script>`.
Replace `ch01` with your chapter id (`ch02`, `ch03`) everywhere below (class names, id prefixes, timeline key).

## 0. Inputs you may use

- `script/chNN.json` — your chapter's chapter-local clock. Structure:

```json
{
  "id": "ch01", "number": 1, "title": "…", "duration": 0.0,
  "shots": [
    {
      "id": "c01_s01", "image": "ch01_01_wall_kids", "slug": "…", "start": 0.0, "duration": 0.0, "end": 0.0,
      "card": "title",                       // only on card shots (no lines)
      "lines": [
        { "id": "c01_s01_l01", "role": "narrator", "say": "…", "sub": "…",
          "audio": "assets/audio/vo/…mp3", "caption": true, "hero": "",
          "start": 1.2, "duration": 4.5, "end": 5.7, "rel_start": 1.2 }
      ]
    }
  ]
}
```

- **All `start`/`end` values are chapter-local seconds** — the exact numbers you put in `data-start`
  and in GSAP tween positions. Round GSAP positions to 0.001 s. `duration` = `end - start`.
- Shots whose `lines` are empty and have `"card"` are title/chapter/end cards (`c01_title`,
  `c02_card`, `c03_card`, `c03_end`).
- A line with `"caption": false` and a non-empty `"hero"` is **hero typography** (rendered in-shot; no
  caption pill exists for it). Every other line has a caption pill in `compositions/captions.html`
  (main owns that file) sitting at y ≈ 862–1030; **never put type in y > 840 during those lines** and
  never duplicate a captioned sentence as big on-screen text unless it is a short key fragment timed to
  the spoken words (a fragment of 2–5 words is fine; do not print whole captions).
- Images: `assets/img/<shot.image>.jpg` (always exists, 1920×1080). No other assets.
- Fonts already loaded globally by `index.html`: `"Anton"` (400), `"Be Vietnam Pro"` (400/600/800,
  italic 600), `"Oswald"` (500/700). Use exactly these family names.
- No `<audio>`, no `<video>`, no `<img>` other than the shot stills, no external resources.

## 1. File skeleton

```html
<template>
  <style>
    /* ===== ch01 kit ===== */
    #root {
      position: absolute; inset: 0; overflow: hidden;
      background: #05080A; color: #EDE6D6;
      font-family: "Be Vietnam Pro", sans-serif;
    }
    /* ----- shots & camera ----- */
    .ch01-shot { position: absolute; inset: 0; overflow: hidden; z-index: 1; background: #05080A; }
    .ch01-cam { position: absolute; left: -3%; top: -3%; width: 106%; height: 106%; }
    .ch01-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
    .ch01-veil { position: absolute; inset: 0; pointer-events: none; }
    /* ----- type ----- */
    .ch01-h {
      position: absolute; margin: 0; font-family: "Anton", sans-serif; font-weight: 400;
      text-transform: uppercase; line-height: 0.94; letter-spacing: 0.012em;
      color: #EDE6D6; text-shadow: 0 6px 30px rgba(0, 0, 0, 0.62);
    }
    .ch01-label {
      position: absolute; margin: 0; font-family: "Oswald", sans-serif; font-weight: 700;
      text-transform: uppercase; letter-spacing: 0.18em; font-size: 30px; line-height: 1.3;
      color: #9FB4BA; text-shadow: 0 2px 14px rgba(0, 0, 0, 0.85);
    }
    .ch01-body {
      position: absolute; margin: 0; font-family: "Be Vietnam Pro", sans-serif; font-weight: 600;
      font-size: 38px; line-height: 1.34; color: #EDE6D6; text-shadow: 0 2px 18px rgba(0, 0, 0, 0.88);
    }
    .ch01-amber { color: #FFAE3B; }
    .ch01-blood { color: #FF4A4F; }      /* readable blood-red ink (fills/rules use #C21E2A) */
    .ch01-steel { color: #A9E4E6; }
    .ch01-green { color: #5FE08A; }
    .ch01-rule { position: absolute; height: 3px; background: #FFAE3B; transform-origin: left center; }
    /* ----- persistent FX layers (after all shots in DOM, above shots, below captions) ----- */
    .ch01-fx { position: absolute; inset: 0; pointer-events: none; }
    .ch01-scrim-top { z-index: 5; background: linear-gradient(180deg, rgba(5,8,10,0.72) 0%, rgba(5,8,10,0.20) 14%, rgba(5,8,10,0) 26%); }
    .ch01-scrim-bottom { z-index: 5; background: linear-gradient(180deg, rgba(5,8,10,0) 58%, rgba(5,8,10,0.58) 81%, rgba(5,8,10,0.90) 100%); }
    .ch01-vignette { z-index: 6; background: radial-gradient(ellipse 78% 74% at 50% 46%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.42) 82%, rgba(0,0,0,0.72) 100%); }
    .ch01-grain {
      z-index: 7; opacity: 0.07; mix-blend-mode: overlay; background-size: 360px 360px;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='360' height='360'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.86' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    }
    .ch01-dip { z-index: 8; background: #05080A; opacity: 0; }
    /* put any chapter-specific classes here, all prefixed .ch01- */
  </style>

  <div id="root" data-composition-id="ch01" data-width="1920" data-height="1080">
    <!-- ONE section per shot, in script order. data-start / data-duration copied from script/ch01.json -->
    <section class="clip ch01-shot" id="ch01-c01_s01" data-start="0" data-duration="31.417" data-track-index="1">
      <div class="ch01-cam" id="ch01-c01_s01-cam" data-layout-allow-overflow>
        <img class="ch01-bg" src="assets/img/ch01_01_wall_kids.jpg" alt="" />
      </div>
      <div class="ch01-veil" id="ch01-c01_s01-veil" style="background: linear-gradient(90deg, rgba(5,8,10,0.82) 0%, rgba(5,8,10,0.35) 42%, rgba(5,8,10,0) 68%);"></div>
      <!-- typography / graphics for this shot -->
    </section>
    <!-- … more shots … -->

    <!-- persistent fx, last in the root -->
    <div class="ch01-fx ch01-scrim-top" id="ch01-scrim-top"></div>
    <div class="ch01-fx ch01-scrim-bottom" id="ch01-scrim-bottom"></div>
    <div class="ch01-fx ch01-vignette" id="ch01-vignette"></div>
    <div class="ch01-fx ch01-grain" id="ch01-grain"></div>
    <div class="ch01-fx ch01-dip" id="ch01-dip"></div>
  </div>

  <script>
    (function () {
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      /* … every tween, positioned at chapter-local seconds … */
      window.__timelines["ch01"] = tl;
    })();
  </script>
</template>
```

## 2. Hard rules (the validator enforces most of these)

1. **IDs**: only `id="root"` is unprefixed. Every other id starts with `ch01-` (and for shot content,
   `ch01-<shotid>-…`, e.g. `ch01-c01_s13-hero-a`). No duplicate ids.
2. **Shot clips**: exactly the shots of `script/ch01.json`, in order, each `<section class="clip ch01-shot"
   id="ch01-<shotid>" data-start="<shot.start>" data-duration="<shot.duration>" data-track-index="1">`.
   Do not add other `.clip` elements. Do not put `data-start` on anything else.
3. **Animate children, never `.clip` elements**: do not tween opacity/transform of `#ch01-<shotid>` itself
   (its children are fair game). Do not use `display`, `visibility`, `autoAlpha`.
4. **`fromTo` only for entrances** (never `gsap.from()` / `tl.from()`): `fromTo` is idempotent when the
   timeline is seeked. Every element you animate starts from an explicit `fromTo` state (or CSS-hidden
   `opacity: 0` and a `to` for exits only). Elements you never hide should not start invisible.
5. **One timeline**, `paused: true`, registered as `window.__timelines["ch01"] = tl;` at the end. No
   `tl.play()`, no `requestAnimationFrame`, no `setTimeout`, no `setInterval`, no `Date.now()`,
   no `Math.random()`, no `fetch`, no `document.querySelector` needed (selector strings only).
6. **No infinite repeats**: no `repeat: -1`. Finite repeats are fine (e.g. grain drift computed from `DUR`).
7. **Transforms**: never write `transform` in CSS on something GSAP animates. Give start values inside
   `fromTo` vars (`{ x: -30, opacity: 0 }` → `{ x: 0, opacity: 1 }`).
8. **Timeline bounds**: every tween position `>= 0` and every tween's end `<= DUR` (chapter duration).
   `DUR` must equal `script/ch01.json.duration`.
9. **Keep key type** inside x 96–1824, y 54–840. For display type that must exceed its box, add
   `data-layout-allow-overflow` on the text element or its wrapper; for text deliberately layered on
   other text, add `data-layout-allow-overlap`; for decorative non-information ornaments, add
   `data-layout-ignore`. Never put essential type in the bottom caption band (y > 840).
10. **Readability**: behind any type that sits over a busy/bright part of a still, place a gradient veil
    (`.ch01-veil` or a local absolutely-positioned gradient div, dark `rgba(5,8,10,.55–.9)`) inside that
    shot. Text shadow alone is not enough. Minimum text size: 28 px (labels 30 px, body 38 px).
11. **No extra dependencies**: no new images, fonts, scripts, CSS links, iframes, audio, video.
12. **All tweens are placed by chapter-local absolute seconds** (not `+=`), e.g.
    `tl.fromTo(sel, from, to, 12.48)`. Re-derive a shot's beat times as
    `line.start - 0.08` (land on the word) or `line.start` (land on the hit).

## 3. Patterns

### Camera per shot

```js
// hero camera: one slow push (or pan) across the whole shot, placed at the shot's `start`
tl.fromTo("#ch01-c01_s01-cam",
  { scale: 1.06, xPercent: -0.8, yPercent: 0.4 },
  { scale: 1.14, xPercent: 0.7, yPercent: -0.5, duration: 31.417, ease: "none" }, 0);

// lateral drone drift (c01_s07)
tl.fromTo("#ch01-c01_s07-cam",
  { scale: 1.10, xPercent: 1.4, yPercent: 0 },
  { scale: 1.06, xPercent: -1.4, yPercent: 0.2, duration: 12.3, ease: "none" }, 60.1);
```

`#…-cam` is 106 % of the canvas (left/top −3 %), so ±1.5 % xPercent/yPercent plus scale ≥ 1.03 never
shows an edge. Keep `scale >= 1.03` during any pan.

### Entrance (land on the spoken word)

```js
// line l02 starts at 14.72 → land at 14.64
tl.fromTo("#ch01-c01_s03-l2", { opacity: 0, y: 34 }, { opacity: 1, y: 0, duration: 0.42, ease: "power3.out" }, 14.64);
```

Staggered words / lines: separate elements, each 0.06–0.09 s after the previous, or `stagger: 0.07` with an
explicit selector list.

### Exit

```js
tl.to("#ch01-c01_s03-l2", { opacity: 0, y: -22, duration: 0.28, ease: "power1.in" }, 20.10);
```

### Impact flash / stamp

```js
tl.fromTo("#ch01-c01_s12-stamp", { opacity: 0, scale: 2.2, rotation: -6 },
  { opacity: 1, scale: 1, rotation: -6, duration: 0.22, ease: "power4.out" }, 148.9);
tl.fromTo("#ch01-c01_s12-flash", { opacity: 0.85 }, { opacity: 0, duration: 0.30, ease: "power2.out" }, 148.9);
```

(Flash layer: a full-shot `<div class="ch01-veil" id="…-flash" style="background:#EDE6D6; opacity:0;">`.)

### Hairline draw

```css
.ch01-rule { position: absolute; height: 3px; background: #FFAE3B; transform-origin: left center; }
```
```js
tl.fromTo("#ch01-c01_s01-rule", { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "power3.out" }, 2.0);
```

### Dip to black / fade from black (`.ch01-dip`)

```js
// chapter opens from black (all chapters start on their first shot)
tl.fromTo("#ch01-dip", { opacity: 1 }, { opacity: 0, duration: 0.7, ease: "power2.out" }, 0);

// cross a hard cut (fade out before the cut, fade back in after it)
tl.to("#ch01-dip", { opacity: 1, duration: 0.45, ease: "power2.in" }, CUT - 0.5);
tl.to("#ch01-dip", { opacity: 0, duration: 0.55, ease: "power2.out" }, CUT + 0.05);
```

Remember `.ch01-dip` is above the shots, so a `to` on it never hides text permanently. On the last shot
fade to black by leaving `opacity: 1` at `DUR`. (The next chapter host simply mounts on top; the root is
sequential.)

### Persistent grain drift (copy once, change nothing but DUR)

```js
const DUR = 123.456; // = script/ch01.json.duration
const reps = Math.max(1, Math.ceil(DUR / 4));
tl.fromTo("#ch01-grain", { backgroundPosition: "0px 0px" },
  { backgroundPosition: "180px 120px", duration: 4, ease: "steps(23)", repeat: reps - 1 }, 0);
```

### Readable label block with a one-line rule

```html
<div id="ch01-c01_s04-loc" data-layout-allow-overflow style="position:absolute; left:120px; top:96px; width:760px;">
  <p class="ch01-label ch01-amber" style="position:static;">15 · 09 · 2307</p>
  <div class="ch01-rule" id="ch01-c01_s04-loc-rule" style="position:relative; width:180px; margin:12px 0 14px;"></div>
  <p class="ch01-label" style="position:static; color:#EDE6D6;">KHU D (HẠ LƯU) · SIÊU THÀNH HOA HẠ SỐ 4</p>
</div>
```
(Groups like this: style the wrapper absolute, children `position: static`. Animate the wrapper's
`x/y/opacity`; dataset `data-layout-allow-overflow` on the wrapper if its display type is wider than the
declared width.)

### Full-frame poster type (hero)

```html
<div id="ch01-c01_s13-hero" style="position:absolute; left:110px; top:250px; width:1700px;" data-layout-allow-overlap>
  <h2 class="ch01-h ch01-hero-line" id="ch01-c01_s13-hero-a" style="position:relative; font-size:214px;">CHÚNG TA</h2>
  <h2 class="ch01-h ch01-hero-line ch01-amber" id="ch01-c01_s13-hero-b" style="position:relative; font-size:214px;">LÀ GIA SÚC.</h2>
</div>
```
```js
tl.fromTo("#ch01-c01_s13-hero-a", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.45, ease: "power4.out" }, T1);
tl.fromTo("#ch01-c01_s13-hero-b", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.45, ease: "power4.out" }, T2);
```

`data-layout-allow-overlap` is only for stacking text on text by design; `data-layout-allow-overflow` only
for a single display word wider than its box. Do not spray them on every element.

## 4. Self-check before you return

Run from the project root:

```
python scripts/validate_chapter.py ch01
```

It checks the structural contract (template/skeleton, ids, shot clips match `script/ch01.json`, all
`getElementById`/selector targets that are `#id` exist, timeline registered, bounds, banned tokens).
It is not a visual check — main runs `hyperframes check` + `snapshot` after all three chapters land and
will send back concrete frame findings if any.
