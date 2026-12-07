# vamsi's site

GitHub Pages builds this site with Jekyll every time `main` changes. You never run a build yourself: edit a file on GitHub (or push), and the site updates a minute later.

## Writing a note or an essay

Every paper note, connecting note, essay and project write-up already has a draft waiting for you:

| To write | Open | It shows up on |
| --- | --- | --- |
| A paper note, e.g. Turpin et al. | `_notes/turpin-2023.md` | Notes |
| A connecting note, e.g. "Knowing versus using" | `_notes/knowing-versus-using.md` | Notes |
| An essay | `_essays/understanding-intelligence.md` | Writing, and the latest three on Home |
| A project write-up | `_projects/inktex.md` (and the other three) | Projects |

1. Open the draft. The sections are already there; write under them and delete any you don't need.
2. When it's ready, delete the `published: false` line. For an essay, also set the `date:` line to the day you publish.
3. Commit. The title on Notes, Writing or Projects becomes a link to the new page. Until then it's just a title and a line, with no link and no "coming soon" label.

Drafts with `published: false` never get a page, so half-written work stays private.

### What you can use in a note or essay

Notes and essays are Markdown.

- **Equations:** `$$ \mathcal{L}(\theta) = -\sum_i \log p_\theta(y_i \mid x_i) $$`. Write it inside a sentence for inline math, or on its own lines for a display equation. Use double dollar signs both ways; single `$` doesn't work. The page needs `math: true` at the top (the drafts already have it).
- **Code:** fence it with three backticks and the language: ```` ```python ````.
- **Footnotes and citations:** `a claim[^1]`, then at the bottom `[^1]: Turpin et al., 2023.`
- **Quotes:** start a line with `> `.
- **Italics:** only for titles (`*Dune*`), authors and quotes, never for emphasis.
- **Images and diagrams:** put the file in `img/notes/` (or `img/writing/`, `img/projects/`) and write `![What it shows]({{ '/img/notes/file.png' | relative_url }})`.
- **Links to other notes:** `[Lanham et al.]({{ '/notes/lanham-2023/' | relative_url }})`.

### Adding something new

1. Copy the matching file from `_templates/` into `_notes/`, `_essays/` or `_projects/`, and name it `<id>.md`.
2. Add an entry with the same `id` to the right data file. That's where the title and one-line description live:
   - papers and connecting notes: `_data/reading.yml`, under a thread
   - essays: `_data/writing.yml`
   - projects: `_data/projects.yml`
3. A new reading thread is a new block in `_data/reading.yml`, with a title, papers and connections. It gets the next Roman numeral.

The Notes and Writing pages show no status labels. An entry is a title, its authors and year where it has them, a line, and links. The title becomes a link once the page exists.

## Other common edits

- **Books:** `_data/books.yml`. Each book can take an optional `note` (a line of your own) and `category`.
- **Menu:** `_data/nav.yml`. The header and footer are in `_layouts/default.html`, once, for every page.
- **Home intro, Selected work cards, Experience:** `index.html`. Each card picture is a function in `tools/tiles.py`; run `python3 tools/tiles.py thriftlm` to redraw one.
- **Research page, CV:** `research.html`, `cv.html`.
- **Landscapes:** run `python3 tools/shanshui.py /path/to/shan-shui-inf/index.html SEED`, open any page with `?landscape=SEED` to look at it, then add the seed to the list in `js/landscape.js`. `DAYS_PER_FRAME` there sets how often it changes.
- **Portrait:** replace `img/portrait.jpg` with a square photo you took, about 480 px, with its metadata stripped (`convert in.jpg -auto-orient -strip -resize 480x480^ -gravity center -extent 480x480 img/portrait.jpg`).
- **CV PDF:** `Srivamsi_Amujure_CV.pdf` in the root, linked at the top of `cv.html`. Its source is `tools/cv/Srivamsi_Amujure_CV.tex`: edit it, run `pdflatex` in `tools/cv/`, and copy the PDF over the old one. Keep the file name so the link keeps working. No phone number, and no unpublished Algoverse numbers until the paper is out.
- **Paper and code links for the research paper:** the lines to uncomment are in `research.html`.

## What's where

| Path | What it holds |
| --- | --- |
| `_config.yml` | Site settings, and the three collections: notes, essays, projects |
| `_layouts/` | `default.html` (header, footer, every page), `note.html`, `essay.html`, `project.html` |
| `_includes/` | `math.html` (KaTeX, only on pages with `math: true`), `entry-title.html` (links a title once its page exists) |
| `_data/` | Everything listed on Notes, Writing, Projects and Shelf, and the menu |
| `_notes/`, `_essays/`, `_projects/` | The notes, essays and write-ups themselves, as Markdown |
| `_templates/` | Blank copies for anything new |
| `index.html`, `research.html`, `notes.html`, `writing.html`, `projects.html`, `shelf.html`, `cv.html` | The seven pages |
| `css/site.css` | All the styling. Colours and fonts are variables at the top |
| `js/landscape.js` | Picks the background landscape: a new one every two days |
| `img/` | Portrait, landscapes, card pictures |
| `tools/` | `check.py` (tests every page), `tiles.py` (card pictures), `shanshui.py` (landscapes), `cv/` (LaTeX source of the CV PDF) |

## Check a change before publishing it

```
gem install jekyll kramdown-parser-gfm
pip install playwright && playwright install chromium
python3 tools/check.py
```

It builds the site, opens every page (published notes and essays included) at three sizes, and fails on errors, missing images or broken links. Screenshots land in `tools/shots/`. To preview while you write, run `jekyll serve --baseurl ""` and open http://localhost:4000.

## Credits

- Background: frames of [{Shan, Shui}\*](https://github.com/LingDong-/shan-shui-inf) by Lingdong Huang, MIT License, one per seed in `img/shanshui/`. Notice in `THIRD_PARTY.md`.
- Chalk lettering: the Hershey fonts, via the `Hershey-Fonts` Python package, at build time only. Acknowledgement in `THIRD_PARTY.md`.
- Equations: KaTeX (MIT), loaded from jsDelivr on pages with `math: true`.
- Typeface: Newsreader, loaded from Google Fonts (SIL Open Font License).
- Everything else, code and writing, is Vamsi's. No licence has been chosen for it yet.
