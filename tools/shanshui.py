#!/usr/bin/env python3
"""Make the landscapes in img/shanshui/, one WebP per seed.

It runs Lingdong Huang's {Shan, Shui}* (MIT) in headless Chrome with a fixed seed, takes the SVG it
draws, renders it on white, and turns the ink into an alpha channel so the picture sits on any paper
colour. The raw SVG is 10 MB or more, so the site ships the WebP instead.

    git clone --depth 1 https://github.com/LingDong-/shan-shui-inf /tmp/shan-shui-inf
    pip install playwright && playwright install chromium     # also needs rsvg-convert and ImageMagick
    python3 tools/shanshui.py /tmp/shan-shui-inf/index.html 2718 31644    # writes img/shanshui/2718.webp ...

To add a landscape to the rotation: generate it, look at it (open any page with ?landscape=SEED),
and if it's good, add the seed to the list in js/landscape.js.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "img" / "shanshui"
INK = "#1d1b18"
WIDTH = 2800


def render(page, src, seed, tmp):
    page.goto(f"file://{src}?seed={seed}")
    page.wait_for_selector("#SVG")
    svg = tmp / f"{seed}.svg"
    svg.write_text(page.eval_on_selector("#SVG", "e => e.outerHTML"))
    flat, alpha, out = tmp / f"{seed}-flat.png", tmp / f"{seed}-alpha.png", OUT / f"{seed}.webp"
    subprocess.run(["rsvg-convert", "-w", str(WIDTH), "-b", "white", str(svg), "-o", str(flat)], check=True)
    # darkness becomes opacity; the colour is a single warm black
    subprocess.run(["convert", str(flat), "-colorspace", "gray", "-negate", "-level", "0%,85%", str(alpha)], check=True)
    h = subprocess.run(["identify", "-format", "%h", str(alpha)], capture_output=True, text=True, check=True).stdout
    subprocess.run(["convert", "-size", f"{WIDTH}x{h}", f"xc:{INK}", str(alpha), "-alpha", "off",
                    "-compose", "CopyOpacity", "-composite", "-quality", "80", "-define", "webp:alpha-quality=60", str(out)], check=True)
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")


def main():
    src = pathlib.Path(sys.argv[1]).resolve()
    seeds = sys.argv[2:] or ["2718"]
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        page = browser.new_page(viewport={"width": 3100, "height": 900})
        for seed in seeds:
            render(page, src, seed, pathlib.Path(tmp))
        browser.close()


if __name__ == "__main__":
    main()
