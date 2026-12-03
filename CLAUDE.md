# Working on this site

Vamsi's personal site: seven static pages in the layout of [Whang Shih Ee's site](https://whangshihee.com/), with one Shan Shui landscape fixed behind everything and chalk-on-slate pictures on the Selected work cards. Read `README.md` first for the file map.

## Rules

- No build step, no framework, no runtime dependencies. One stylesheet, `css/site.css`. The only script is `js/shelf.js`, on the shelf page.
- Every page repeats the same header and footer. When you change one, change all seven.
- Look and feel: rice-paper background, black ink, Newsreader only, cinnabar (`--accent`) for links. Keep it clean and minimal; no new colours, shadows or animation beyond what is there.
- One background image, `img/shanshui.webp`, made by `tools/shanshui.py`. Don't add a second.
- Pictures (tiles) only on the home page's Selected work cards, three or four of them. Projects, Research and every other page are text. Each tile is a function in `tools/tiles.py`: chalk on slate, hand-wobbled lines, Hershey single-stroke lettering. Draw new ones there; never paste in a finished image.
- Copy is professional and plain, first person, sentence case, like Whang's. Product names and acronyms keep their case (LaTeX, PyPI, ML).
- The research page is set like a publication list (status, title, authors with equal-contribution marks, venue, abstract, role, links). Never state a result or method detail Vamsi has not confirmed.
- Numbers on the page must be real and checkable. An unknown stays a `<span class="tbd">` until Vamsi supplies it.
- Do not put an email address on the page until Vamsi says which one. The same goes for a phone number, which never goes on the site.
- Only use photos Vamsi took or has permission to use. No press photos, no stock, nothing lifted from another site.
- Keep the credits: {Shan, Shui}* (MIT) and the Hershey fonts in `THIRD_PARTY.md` and the footer.
- Keep it accessible: every image has alt text, the skip link stays, links are real links, and the hover lift is off under `prefers-reduced-motion`.

## Checking a change

```
pip install playwright && playwright install chromium
python3 tools/check.py
```

It serves the folder, opens every page at desktop, laptop and phone sizes, and exits non-zero on a script error, a console error, an image that doesn't load, a broken link inside the site, or a page wider than the window. Then open `tools/shots/*.png` and look: a page can be error-free and still look wrong. The landscape is fixed to the window, so in a full-page screenshot it shows up once, near the top.

## Backlog, one sitting each

1. Fill the placeholders listed in `README.md` as the real numbers and links exist.
2. Portrait: a photo beside the intro, as on Whang's home page, once Vamsi has one he took.
3. CV PDF and email, once Vamsi says which address.
4. Writing: first pieces, then swap the home page's "Up soon" line for the newest two or three.
5. Notes: move the existing notes over.
6. Shelf backend: send recommendations somewhere Vamsi can approve them before they show.
7. Share card: an Open Graph image.
8. Custom domain.
