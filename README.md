# Portfolio: Maira Waheed, data analyst

The source of **https://maira-w.github.io/**: a portfolio of five open projects on Pakistan's finance (financial inclusion, remittances,
the stock market, credit risk and a mobile wallet), each with a live dashboard, a memo, tested code and a case-study page.

The site is plain HTML, CSS and a little JavaScript: no framework, no tracking, no outside requests, light and dark colours, and it works
from a phone to a desktop. It is built from data, not typed by hand.

## What is on the site

| Page | What it holds |
|---|---|
| **Home** | The five projects at a glance, a skills matrix that shows which project demonstrates which skill (and filters the projects), how I work, about, contact, and a one-page PDF summary to attach to applications. |
| **A case study per project** (`projects/<name>/`) | The question; an **interactive chart** drawn from the project's own results; every finding, recommendation and limit taken word for word from the project's README; figures and Power BI pages; the questions an interviewer is likely to ask, with answers; and the commands to run it. |

## How the pages stay true to the projects

| File | What it is |
|---|---|
| `content.py`, `cases.py` | Everything the site says. Each statement about a project's results carries **proof**: exact text that must appear in that project's own README. The skills matrix is checked the same way, keyword by keyword. |
| `sources/` | Copies of the five projects' READMEs, `requirements.txt` files and the result tables behind the charts, with the commit each came from (`MANIFEST.json`), so every check can run anywhere, including on GitHub. |
| `build.py` | Checks every proof, takes whole README sections for the case studies, builds the chart data and its table of numbers from the result tables, then writes the six pages, `robots.txt` and `sitemap.xml`. It stops if a claim no longer matches its project. |
| `assets/js/charts.js` | The five interactive charts, in plain SVG. Each works from the keyboard, has a text readout under it and a table of its numbers. |
| `tests/` | 37 checks: the claims, the manifest, that every page is exactly what the build produces, that each chart's data equals its results table and agrees with sentences in the README (for example that Pakistan ranks 6th lowest of 138 economies), page structure (one `h1`, no skipped headings, text alternatives, working links and anchors), colour contrast, file sizes, the PDF, and that nothing private is on a page. They run on GitHub on every push. |
| `tools/` | `check_links.py` opens every external link; `check_contrast.py` measures colour contrast; `audit.js` audits the rendered page (contrast of every piece of text, control names, tap-target sizes) when pasted into a browser console; `make_og.py` draws the share-preview pictures; `make_pdf.py` prints the one-page summary. |

## Change something

```bash
# edit content.py or cases.py, then
python build.py            # check the claims and rebuild the pages
pytest                     # run the checks
python tools/make_pdf.py   # reprint the one-page summary, if the text on it changed
```

After a project changes, `python build.py --refresh` copies its README, requirements, result tables, figures and cover picture again (it
reads the projects from the Desktop folder named at the top of `build.py`, and needs `pip install pillow`).

## The five projects

| Project | Case study | Live dashboard | Code |
|---|---|---|---|
| Financial inclusion in Pakistan | [case study](https://maira-w.github.io/projects/financial-inclusion/) | [dashboard](https://maira-w.github.io/pakistan-financial-inclusion/) | [repository](https://github.com/Maira-W/pakistan-financial-inclusion) |
| Pakistan remittance corridors | [case study](https://maira-w.github.io/projects/remittance-corridors/) | [dashboard](https://maira-w.github.io/pakistan-remittance-corridors/) | [repository](https://github.com/Maira-W/pakistan-remittance-corridors) |
| PSX sector risk and return | [case study](https://maira-w.github.io/projects/psx-sectors/) | [dashboard](https://maira-w.github.io/psx-sector-risk-return/) | [repository](https://github.com/Maira-W/psx-sector-risk-return) |
| Credit card default scorecard | [case study](https://maira-w.github.io/projects/credit-scorecard/) | [dashboard](https://maira-w.github.io/credit-risk-scorecard/) | [repository](https://github.com/Maira-W/credit-risk-scorecard) |
| Mobile-wallet funnel | [case study](https://maira-w.github.io/projects/wallet-funnel/) | [dashboard](https://maira-w.github.io/mobile-wallet-funnel/) | [repository](https://github.com/Maira-W/mobile-wallet-funnel) |

Code is MIT-licensed (see `LICENSE`). The pictures are figures from the projects above, which are MIT-licensed too.
