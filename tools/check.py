#!/usr/bin/env python3
"""Build the site with Jekyll, open every page at three sizes, save full-page screenshots, and fail on errors.

    gem install jekyll kramdown-parser-gfm       # or use the github-pages gem
    pip install playwright && playwright install chromium
    python3 tools/check.py

It fails on script errors, console errors, images that don't load, and links to pages or files in this
repo that don't exist. Screenshots land in tools/shots/ (ignored by git). Look at them: a page can be
error-free and still look wrong.
"""
import functools
import http.server
import os
import shutil
import subprocess
import tempfile
import pathlib
import socketserver
import sys
import threading
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path(tempfile.mkdtemp(prefix="site-"))  # the built site; served from here
SHOTS = REPO / "tools" / "shots"
PAGES = ["index.html", "research.html", "notes.html", "writing.html", "projects.html", "shelf.html", "cv.html"]
SIZES = {"desktop": (1440, 900), "laptop": (1100, 760), "phone": (390, 844)}
OUTSIDE_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com", "cdn.jsdelivr.net")  # fonts and KaTeX; offline runs just skip them


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve():
    server = Server(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}/"


def build():
    if not shutil.which("jekyll"):
        sys.exit("jekyll isn't installed: gem install jekyll kramdown-parser-gfm")
    # Build with an empty baseurl so the site can be served from the root here.
    subprocess.run(["jekyll", "build", "--quiet", "--baseurl", "", "-s", str(REPO), "-d", str(ROOT)], check=True)
    # Published notes, essays and write-ups get checked too.
    extra = sorted(str(p.relative_to(ROOT).parent) + "/" for p in ROOT.glob("*/*/index.html"))
    return PAGES + extra


def main():
    pages = build()
    base = serve()
    host = urlparse(base).netloc
    SHOTS.mkdir(exist_ok=True)
    problems = []
    with sync_playwright() as p:
        # CHROME=/path/to/chrome uses an installed Chrome instead of Playwright's own Chromium
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        for size, (width, height) in SIZES.items():
            context = browser.new_context(viewport={"width": width, "height": height})
            for name in pages:
                page = context.new_page()
                where = f"{size} {name}"
                page.on("pageerror", lambda err, where=where: problems.append(f"{where}: {err}"))

                def on_console(msg, where=where):
                    url = (msg.location or {}).get("url", "")
                    if msg.type == "error" and not any(h in url for h in OUTSIDE_HOSTS) and "ERR_TUNNEL" not in msg.text:
                        problems.append(f"{where}: {msg.text}")

                page.on("console", on_console)
                page.goto(base + name, wait_until="networkidle")
                broken = page.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
                problems += [f"{where}: image did not load: {src}" for src in broken]
                if size == "desktop":  # links are the same at every size
                    for href in page.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.href)"):
                        u = urlparse(href)
                        if u.netloc == host and not (ROOT / u.path.lstrip("/")).exists():
                            problems.append(f"{where}: broken link {u.path}")
                overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                if overflow > 1:
                    problems.append(f"{where}: page is {overflow}px wider than the window")
                page.screenshot(path=str(SHOTS / f"{size}-{name.replace('.html', '').strip('/').replace('/', '-')}.png"), full_page=True)
                page.close()
                print(f"{where:24} ok")
            context.close()
        browser.close()
    if problems:
        print("\nPROBLEMS")
        for line in problems:
            print("  " + line)
        sys.exit(1)
    print(f"\nno errors. screenshots in {SHOTS.relative_to(REPO)}/")


if __name__ == "__main__":
    main()
