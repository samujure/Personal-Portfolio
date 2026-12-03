#!/usr/bin/env python3
"""Make img/shanshui.webp, the one landscape behind every page.

It runs Lingdong Huang's {Shan, Shui}* (MIT) in headless Chrome with a fixed seed, takes the SVG it
draws, renders it on white, and turns the ink into an alpha channel so the picture sits on any paper
colour. The raw SVG is 10 MB or more, so the site ships the WebP instead.

    git clone --depth 1 https://github.com/LingDong-/shan-shui-inf /tmp/shan-shui-inf
    pip install playwright && playwright install chromium     # also needs rsvg-convert and ImageMagick
    python3 tools/shanshui.py /tmp/shan-shui-inf/index.html            # seed 2718, the one on the site
    python3 tools/shanshui.py /tmp/shan-shui-inf/index.html 1729       # try another seed

Then look at img/shanshui.webp before committing it.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
INK = "#1d1b18"
WIDTH = 2800


def main():
    src = pathlib.Path(sys.argv[1]).resolve()
    seed = sys.argv[2] if len(sys.argv) > 2 else "2718"
    out = ROOT / "img" / "shanshui.webp"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
            page = browser.new_page(viewport={"width": 3100, "height": 900})
            page.goto(f"file://{src}?seed={seed}")
            page.wait_for_selector("#SVG")
            (tmp / "ss.svg").write_text(page.eval_on_selector("#SVG", "e => e.outerHTML"))
            browser.close()
        subprocess.run(["rsvg-convert", "-w", str(WIDTH), "-b", "white", str(tmp / "ss.svg"), "-o", str(tmp / "flat.png")], check=True)
        # darkness becomes opacity; the colour is a single warm black
        subprocess.run(["convert", str(tmp / "flat.png"), "-colorspace", "gray", "-negate", "-level", "0%,85%", str(tmp / "alpha.png")], check=True)
        h = subprocess.run(["identify", "-format", "%h", str(tmp / "alpha.png")], capture_output=True, text=True, check=True).stdout
        subprocess.run(["convert", "-size", f"{WIDTH}x{h}", f"xc:{INK}", str(tmp / "alpha.png"), "-alpha", "off",
                        "-compose", "CopyOpacity", "-composite", "-quality", "80", "-define", "webp:alpha-quality=60", str(out)], check=True)
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB), seed {seed}")


if __name__ == "__main__":
    main()
