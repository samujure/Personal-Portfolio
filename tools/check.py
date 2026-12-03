#!/usr/bin/env python3
"""Open every page at three sizes, save full-page screenshots, and fail on errors.

    pip install playwright && playwright install chromium
    python3 tools/check.py

It fails on script errors, console errors, images that don't load, and links to pages or files in this
repo that don't exist. Screenshots land in tools/shots/ (ignored by git). Look at them: a page can be
error-free and still look wrong.
"""
import functools
import http.server
import os
import pathlib
import socketserver
import sys
import threading
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "tools" / "shots"
PAGES = ["index.html", "research.html", "notes.html", "writing.html", "projects.html", "ideas.html", "shelf.html", "cv.html"]
SIZES = {"desktop": (1440, 900), "laptop": (1100, 760), "phone": (390, 844)}
FONT_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")  # offline runs fall back to system fonts; not an error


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


def main():
    base = serve()
    host = urlparse(base).netloc
    SHOTS.mkdir(exist_ok=True)
    problems = []
    with sync_playwright() as p:
        # CHROME=/path/to/chrome uses an installed Chrome instead of Playwright's own Chromium
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        for size, (width, height) in SIZES.items():
            context = browser.new_context(viewport={"width": width, "height": height})
            for name in PAGES:
                page = context.new_page()
                where = f"{size} {name}"
                page.on("pageerror", lambda err, where=where: problems.append(f"{where}: {err}"))

                def on_console(msg, where=where):
                    url = (msg.location or {}).get("url", "")
                    if msg.type == "error" and not any(h in url for h in FONT_HOSTS):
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
                page.screenshot(path=str(SHOTS / f"{size}-{name.replace('.html', '')}.png"), full_page=True)
                page.close()
                print(f"{where:24} ok")
            context.close()
        browser.close()
    if problems:
        print("\nPROBLEMS")
        for line in problems:
            print("  " + line)
        sys.exit(1)
    print(f"\nno errors. screenshots in {SHOTS.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
