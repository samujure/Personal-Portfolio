# Working on this site

Vamsi's personal site: seven pages in a clean academic layout (a short intro beside a portrait, three or four Selected work cards, then plain dated lists), plus a research notebook, essays and project write-ups in Markdown. One Shan Shui landscape sits fixed behind everything, and the Selected work cards have chalk-on-slate pictures. GitHub Pages builds it with Jekyll. Read `README.md` first: it has the file map and the writing guide.

## Rules

- Plain Jekyll as GitHub Pages runs it (3.10): no plugins beyond what Pages allows, no theme, no Gemfile needed, and nothing Vamsi has to build himself. Keep templates compatible with Jekyll 3.10 and 4.
- One stylesheet, `css/site.css`. One script on every page, `js/landscape.js`; KaTeX loads only on pages with `math: true`. No other runtime dependencies.
- The header, menu and footer live once, in `_layouts/default.html` and `_data/nav.yml`.
- Lists come from `_data/`: reading threads (`reading.yml`), essays (`writing.yml`), projects, books. A title links to its page only when the matching `_notes/`, `_essays/` or `_projects/` file exists and isn't `published: false`. Never publish an empty page.
- Notes and Writing have no status labels, badges, numbered entries, topic tags or cards. The notebook is only reading threads, numbered I, II, III… automatically, each a title with no description, then its papers and connecting notes. No open questions or implementations sections. An entry is a title, authors and year where relevant, a line, and links. Dates only on published essays. "Preprint in preparation" stays on the research paper.
- Look and feel: rice-paper background, black ink, Newsreader only, cinnabar (`--accent`) for links. Keep it clean and minimal; no new colours, shadows or animation beyond what is there.
- One landscape at a time, fixed to the bottom of the window at 40% ink (32% on phones). The pool is hand-picked {Shan, Shui}* seeds in `img/shanshui/`, made by `tools/shanshui.py`; `js/landscape.js` moves to the next one every two days. Only add a seed after looking at it on the page (`?landscape=SEED`), at desktop and phone size. Text keeps its paper-coloured halo so the ink never runs through a letter.
- No idea lab and no games on the site.
- Pictures (tiles) only on the home page's Selected work cards, three or four of them. Projects, Research and every other page are text. Each tile is a function in `tools/tiles.py`: chalk on slate, hand-wobbled lines, Hershey single-stroke lettering. Draw new ones there; never paste in a finished image.
- The home intro is Vamsi's own text; change it only when he asks. Other copy is professional and plain, first person, sentence case. Project and research summaries are Vamsi's own words: what the problem is and what he did about it, no numbers. Use them as written; don't rewrite them into something that sounds generated. Product names and acronyms keep their case (LaTeX, PyPI, ML).
- In essays and notes, italics only for titles, authors and quotes, never a sentence or phrase for emphasis. The site's italic labels (dates, card subtitles, back links) stay as they are.
- The research page is set like a publication list (status, title, affiliation, abstract, links). Hide the author list and paper/code links until they exist. Never state a result or method detail Vamsi has not confirmed, and nothing confidential from the collaborative paper.
- Paper titles, authors, years and links in `_data/reading.yml` are checked against arXiv. Check any new one the same way.
- Don't write notes, essays or results on Vamsi's behalf. Drafts hold section headings only.
- Numbers on the page must be real and checkable. Leave out anything unknown rather than showing a placeholder.
- The email on the site is amujuresrivamsi@gmail.com (home links, CV, and the "reach out" and recommendation links). Not in the footer. Never add a phone number.
- The CV PDF (`Srivamsi_Amujure_CV.pdf`, source in `tools/cv/`) is public: no phone number in it, and no unpublished Algoverse results or experiment numbers until the paper is out. Keep its dates in step with `cv.html`, the home cards and `_data/projects.yml`.
- Only use photos Vamsi took or has permission to use. No press photos, no stock, nothing lifted from another site. Strip metadata (location) from any photo before committing it.
- Keep the credits: {Shan, Shui}* (MIT) in the footer, and both it and the Hershey fonts in `THIRD_PARTY.md`.
- Keep it accessible: every image has alt text, the skip link stays, links are real links, and the hover lift is off under `prefers-reduced-motion`.

## Checking a change

```
gem install jekyll kramdown-parser-gfm
pip install playwright && playwright install chromium
python3 tools/check.py
```

It builds the site with Jekyll, serves it, opens every page (published notes, essays and write-ups included) at desktop, laptop and phone sizes, and exits non-zero on a script error, a console error, an image that doesn't load, a broken link inside the site, or a page wider than the window. Fonts and KaTeX come from CDNs, so offline runs show system fonts and raw equations; that isn't an error. Then open `tools/shots/*.png` and look: a page can be error-free and still look wrong. The landscape is fixed to the window, so in a full-page screenshot it shows up once, near the top.

## Backlog, one sitting each

1. Paper and code links, and the author list, for the research paper once it's public.
2. Shelf backend: send recommendations somewhere Vamsi can approve them before they show. Until then it's an email link.
3. Share card: an Open Graph image.
4. Custom domain.
