# Portfolio: Maira Waheed Afzal, data analyst

The source of **https://maira-w.github.io/**: a portfolio of five open projects on Pakistan's finance (financial inclusion, remittances,
the stock market, credit risk and a mobile wallet), each with a live dashboard, a memo, tested code and a case-study page.

The site is plain HTML, CSS and a little JavaScript: no framework, no tracking, no outside requests, dark colours by default with a switch
for light, and it works from a phone to a desktop. It is built from data, not typed by hand.

It is laid out like a profile page: who I am on the left, and on the right tabs for the projects, the skills and the rest. Each project is a
card that shows its real dashboard in a browser frame, with **three key results** under it; a project page opens with the title, the tools
used and a large picture of the dashboard, then the same three results. Every one of those numbers is quoted from the project's own README,
and the build checks it. The colours, code and words are my own.

## What is on the site

| Page | What it holds |
|---|---|
| **Home** (a profile) | A card with my name, role, an "open to work" status, the email (with a button that copies it), a **Share Profile** button (copies the link) and a short About; the card stays in view while the cards scroll, if it fits the window. A headline, the tools I use and a line that says every result is checked. Three tabs: **Projects** (one card per project: its dashboard in a browser frame, the title, three key results and the topics, in the project's own colour), **Skills** (a matrix that shows which project demonstrates which skill, and filters the projects) and **Info** (about me, how I work, contact, and a one-page PDF summary to attach to applications). |
| **A project page per project** (`projects/<name>/`) | The title, the tools used, a large picture of the dashboard in a browser frame and buttons to the live dashboard, memo and code; **three key results**; a section bar that stays under the header, shows where you are and jumps between sections, with a thin reading-progress line; **About this project** (what I found, the honest limit, how it was done, the libraries); **Additional project images** (every figure and Power BI page, each opening large with the arrow keys to move between them); then the full case study: the question; an **interactive chart** drawn from the project's own results; every finding, recommendation and limit taken word for word from the project's README; the questions an interviewer is likely to ask, with answers; the commands to run it; and links to the previous and next project, with their pictures. |
| **404 page** (`404.html`) | What GitHub Pages shows for an address that does not exist: a short note and links to the five projects and the home page. It is not listed for search engines. |

The header is frosted glass over a faint glow, the pages rise in gently, and the icon for an iPhone or iPad home screen is `assets/apple-touch-icon.png`.
All motion is switched off for visitors whose device asks for less of it. The colour given to each project is decoration only (stripes, number
badges, glows): the text never uses it, because some of the colours are too pale to read on white.

To show a photo in place of the initials, save it as `assets/img/profile.jpg` (or `.png`, `.webp`) and run `python build.py`.

## How the pages stay true to the projects

| File | What it is |
|---|---|
| `content.py`, `cases.py` | Everything the site says. Each statement about a project's results, each key result and each tool shown on a project carries **proof**: exact text that must appear in that project's own README. The skills matrix is checked the same way, keyword by keyword. |
| `sources/` | Copies of the five projects' READMEs, `requirements.txt` files and the result tables behind the charts, with the commit each came from (`MANIFEST.json`), so every check can run anywhere, including on GitHub. |
| `build.py` | Checks every proof (and that every number in a key result is in the text that backs it), takes whole README sections for the case studies, builds the chart data and its table of numbers from the result tables, then writes the six pages, the 404 page, `robots.txt` and `sitemap.xml`. It stops if a claim no longer matches its project. |
| `assets/js/site.js` | The dark / light switch, the tabs (with arrow-key moves and links such as `/#skills`), the share and copy-email buttons, the skills filter, the picture viewer, the section bar's "you are here" marker and the reading-progress line. Without JavaScript the three tabs show one under the other and the buttons that need it are hidden. |
| `assets/js/charts.js` | The five interactive charts, in plain SVG. Each works from the keyboard, has a text readout under it and a table of its numbers. |
| `tests/` | 54 checks: the claims and the tools shown, the manifest, that every page is exactly what the build produces, that each chart's data equals its results table and agrees with sentences in the README (for example that Pakistan ranks 6th lowest of 138 economies), the tabs, the project cards and the image grids, the three key results on every card and page (and that the build stops when one is not backed by its README), the section bar, the browser frames, the previous / next links, the 404 page, the app icon, the copy button, that motion only runs for visitors who have not asked for less, page structure (one `h1`, no skipped headings, text alternatives, working links and anchors), colour contrast, file sizes, the PDF, and that nothing private is on a page. They run on GitHub on every push. |
| `tools/` | `check_links.py` opens every external link; `check_contrast.py` measures colour contrast in both themes, including the frosted header over a white or black page and the dark label on each project colour; `audit.js` audits the rendered page (contrast of every piece of text, control names, tap-target sizes) when pasted into a browser console, one tab at a time; `make_shots.py` takes the picture of each dashboard; `make_og.py` draws the share-preview pictures; `make_icons.py` draws the home-screen icon; `make_pdf.py` prints the one-page summary. |

## Change something

```bash
# edit content.py or cases.py, then
python build.py            # check the claims and rebuild the pages
pytest                     # run the checks
python tools/make_pdf.py   # reprint the one-page summary, if the text on it changed
python tools/make_og.py    # redraw the share pictures, if a title, a key result or a dashboard picture changed
python tools/make_icons.py # redraw the home-screen icon, if the name changed
```

After a project changes, `python build.py --refresh` copies its README, requirements, result tables and figures again, and
`python tools/make_shots.py` takes a new picture of its dashboard (they read the projects from the Desktop folder named at the top of
`build.py`; they need `pip install pillow`, and the second one needs Microsoft Edge).

## The five projects

| Project | Case study | Live dashboard | Code |
|---|---|---|---|
| Financial inclusion in Pakistan | [case study](https://maira-w.github.io/projects/financial-inclusion/) | [dashboard](https://maira-w.github.io/pakistan-financial-inclusion/) | [repository](https://github.com/Maira-W/pakistan-financial-inclusion) |
| Pakistan remittance corridors | [case study](https://maira-w.github.io/projects/remittance-corridors/) | [dashboard](https://maira-w.github.io/pakistan-remittance-corridors/) | [repository](https://github.com/Maira-W/pakistan-remittance-corridors) |
| PSX sector risk and return | [case study](https://maira-w.github.io/projects/psx-sectors/) | [dashboard](https://maira-w.github.io/psx-sector-risk-return/) | [repository](https://github.com/Maira-W/psx-sector-risk-return) |
| Credit card default scorecard | [case study](https://maira-w.github.io/projects/credit-scorecard/) | [dashboard](https://maira-w.github.io/credit-risk-scorecard/) | [repository](https://github.com/Maira-W/credit-risk-scorecard) |
| Mobile-wallet funnel | [case study](https://maira-w.github.io/projects/wallet-funnel/) | [dashboard](https://maira-w.github.io/mobile-wallet-funnel/) | [repository](https://github.com/Maira-W/mobile-wallet-funnel) |

Code is MIT-licensed (see `LICENSE`). The pictures are screenshots of the dashboards and figures from the projects above, which are MIT-licensed too.
