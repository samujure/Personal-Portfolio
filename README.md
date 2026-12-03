# vamsi's site

Seven static pages in the layout of [Whang Shih Ee's site](https://whangshihee.com/): a short intro, a few selected pieces of work as cards, then plain lists. Behind every page sits one frame of [{Shan, Shui}\*](https://github.com/LingDong-/shan-shui-inf), and the Selected work cards carry chalk-on-slate pictures. No framework and no build step.

## Run it

```
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` straight from disk also works.

## What's where

| Path | What it holds |
| --- | --- |
| `index.html` | Home: intro, Selected work cards, Writing, Experience, Training and community |
| `research.html` | The paper, set like a publication list, and research interests |
| `projects.html` | Every project as a dated list, no pictures |
| `writing.html` | Empty until the first piece is out |
| `notes.html` | Paper notes, replication logs, InkTeX reproduction notes |
| `shelf.html` | Books, plus the "recommend one" form |
| `cv.html` | The formal version |
| `css/site.css` | All the styling. Colours and fonts are variables at the top |
| `js/shelf.js` | The shelf form. Saves in the visitor's browser only |
| `img/portrait.jpg` | The photo beside the intro |
| `img/shanshui.webp` | The background landscape, made by `tools/shanshui.py` |
| `img/tiles/*.svg` | The four chalk pictures, made by `tools/tiles.py` |
| `tools/check.py` | Opens every page at three sizes, saves screenshots, fails on errors and broken links |

## Common edits

- **Add a project:** copy an `<li>` in `projects.html`. Only add it to Selected work on the home page if it's one of the best three or four.
- **Change a Selected work card:** the cards are in `index.html`. Each picture is a function in `tools/tiles.py`; run `python3 tools/tiles.py thriftlm` to redraw one.
- **Add a piece of writing:** the format is in a comment in `writing.html`. Replace the "Up soon" line on the home page with the newest pieces.
- **Change the portrait:** replace `img/portrait.jpg` with a square photo you took, about 480 px, with its metadata stripped (`convert in.jpg -auto-orient -strip -resize 480x480^ -gravity center -extent 480x480 img/portrait.jpg`).
- **Add the CV PDF:** save it as `cv.pdf` and point the CV links at it, or link it from the top of `cv.html`.
- **Add the email:** the spot is marked with a comment in the home page's link row.

## Still to fill in

Anything in a dashed underline is a placeholder (`<span class="tbd">`):

- Research: co-authors, the main result, paper and code links
- Projects: Who's the Imposter and the screen assistant need a line each; Gradient Atlas live link
- Notes: the notes themselves
- CV: the PDF

The shelf form only saves in the visitor's own browser. It needs a backend before it's real.

## Put it online

GitHub Pages serves the repo as it is: Settings, Pages, "Deploy from a branch", `main`, `/ (root)`.

## Credits

- Background: one frame of [{Shan, Shui}\*](https://github.com/LingDong-/shan-shui-inf) by Lingdong Huang, MIT License, generated with seed 2718. Notice in `THIRD_PARTY.md`.
- Chalk lettering: the Hershey fonts, via the `Hershey-Fonts` Python package, at build time only. Acknowledgement in `THIRD_PARTY.md`.
- Typeface: Newsreader, loaded from Google Fonts (SIL Open Font License).
- Layout modelled on [Whang Shih Ee's site](https://whangshihee.com/). No text or images were taken from it.
- Everything else, code and writing, is Vamsi's. No licence has been chosen for it yet.
