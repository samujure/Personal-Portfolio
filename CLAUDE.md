# Working on this site

Vamsi's personal site: seven static pages in a clean academic layout (a short intro beside a portrait, three or four Selected work cards, then plain dated lists), with one Shan Shui landscape fixed behind everything and chalk-on-slate pictures on the Selected work cards. Read `README.md` first for the file map.

## Rules

- No build step, no framework, no runtime dependencies. One stylesheet, `css/site.css`. Two small scripts: `js/landscape.js` on every page and `js/shelf.js` on the shelf page.
- Every page repeats the same header and footer. When you change one, change all seven.
- Look and feel: rice-paper background, black ink, Newsreader only, cinnabar (`--accent`) for links. Keep it clean and minimal; no new colours, shadows or animation beyond what is there.
- One landscape at a time, fixed to the bottom of the window at 40% ink (32% on phones). The pool is hand-picked {Shan, Shui}* seeds in `img/shanshui/`, made by `tools/shanshui.py`; `js/landscape.js` moves to the next one every two days. Only add a seed after looking at it on the page (`?landscape=SEED`), at desktop and phone size. Text keeps its paper-coloured halo so the ink never runs through a letter.
- No idea lab and no games on the site.
- Pictures (tiles) only on the home page's Selected work cards, three or four of them. Projects, Research and every other page are text. Each tile is a function in `tools/tiles.py`: chalk on slate, hand-wobbled lines, Hershey single-stroke lettering. Draw new ones there; never paste in a finished image.
- The home intro is Vamsi's own text; change it only when he asks. Other copy is professional and plain, first person, sentence case. Project and research summaries are Vamsi's own words: what the problem is and what he did about it, no numbers. Use them as written; don't rewrite them into something that sounds generated. Product names and acronyms keep their case (LaTeX, PyPI, ML).
- The research page is set like a publication list (status, title, authors with equal-contribution marks, venue, abstract, role, links). Never state a result or method detail Vamsi has not confirmed.
- Numbers on the page must be real and checkable. An unknown stays a `<span class="tbd">` until Vamsi supplies it.
- The email on the site is amujuresrivamsi@gmail.com (home links, footer, CV). Never add a phone number.
- Only use photos Vamsi took or has permission to use. No press photos, no stock, nothing lifted from another site. Strip metadata (location) from any photo before committing it.
- Keep the credits: {Shan, Shui}* (MIT) in the footer, and both it and the Hershey fonts in `THIRD_PARTY.md`.
- Keep it accessible: every image has alt text, the skip link stays, links are real links, and the hover lift is off under `prefers-reduced-motion`.

## Checking a change

```
pip install playwright && playwright install chromium
python3 tools/check.py
```

It serves the folder, opens every page at desktop, laptop and phone sizes, and exits non-zero on a script error, a console error, an image that doesn't load, a broken link inside the site, or a page wider than the window. Then open `tools/shots/*.png` and look: a page can be error-free and still look wrong. The landscape is fixed to the window, so in a full-page screenshot it shows up once, near the top.

## Backlog, one sitting each

1. Fill the placeholders listed in `README.md` as the real numbers and links exist.
2. CV PDF.
3. Writing: first pieces, then swap the home page's "Up soon" line for the newest two or three.
4. Notes: move the existing notes over.
5. Shelf backend: send recommendations somewhere Vamsi can approve them before they show.
6. Share card: an Open Graph image.
7. Custom domain.
