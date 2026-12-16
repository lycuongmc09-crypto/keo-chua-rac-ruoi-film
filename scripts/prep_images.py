"""Prepare final 1920x1080 stills from Pollinations raw output.

Raw images are 1024x576 with a small pollinations.ai watermark in the bottom-right.
We crop the bottom 36 px (watermark) and centre-crop 960x540 (16:9), then
up-res 2x with Lanczos + gentle unsharp/contrast, writing assets/img/<id>.jpg.
Idempotent: skips files already newer than their raw source.
"""
import os
import sys

from PIL import Image, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, ".tmp", "raw")
OUT = os.path.join(ROOT, "assets", "img")
os.makedirs(OUT, exist_ok=True)

CROP = (32, 0, 992, 540)  # 960x540 after dropping bottom 36px watermark band
SIZE = (1920, 1080)


def process(src, dst):
    im = Image.open(src).convert("RGB")
    if im.size != (1024, 576):
        # normalise any odd size to 1024x576 before the fixed crop
        im = im.resize((1024, 576), Image.LANCZOS)
    im = im.crop(CROP).resize(SIZE, Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=85, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.05)
    im.save(dst, "JPEG", quality=91, optimize=True, progressive=True)


def main():
    done = 0
    skipped = 0
    for name in sorted(os.listdir(RAW)):
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        src = os.path.join(RAW, name)
        if os.path.getsize(src) < 20000:
            continue
        stem = os.path.splitext(name)[0]
        dst = os.path.join(OUT, stem + ".jpg")
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            skipped += 1
            continue
        try:
            process(src, dst)
            done += 1
            print(f"prep {stem} -> {os.path.getsize(dst)//1024}KB")
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {stem}: {e}", file=sys.stderr)
    print(f"prepared={done} skipped={skipped} total_out={len(os.listdir(OUT))}")


if __name__ == "__main__":
    main()
