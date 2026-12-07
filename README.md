# Portfolio: Maira Waheed, data analyst

The source of **https://maira-w.github.io/**: a one-page portfolio of five open projects on Pakistan's finance (financial inclusion,
remittances, the stock market, credit risk and a mobile wallet), each with a live dashboard, a memo and tested code.

The page is plain HTML and CSS (no framework, no tracking, one small script for the light/dark switch) and is built from
data, not typed by hand:

| File | What it is |
|---|---|
| `content.py` | Everything the page says. Each statement about a project's results carries **proof**: exact text that must appear in that project's own README. |
| `sources/` | Copies of the five projects' READMEs and `requirements.txt` files, with the commit each came from (`MANIFEST.json`), so the proofs can be checked anywhere. |
| `build.py` | Checks every proof, then writes `index.html`, `robots.txt` and `sitemap.xml`. It stops if a claim no longer matches its project. |
| `tests/` | The same checks plus page structure (one `h1`, no skipped headings, every image has a text alternative, every link resolves), colour contrast, file sizes, and that nothing private is on the page. They run on GitHub on every push. |
| `tools/` | `check_links.py` opens every external link; `check_contrast.py` measures colour contrast; `make_og.py` draws the share-preview image. |

## Change something

```bash
# edit content.py, then
python build.py            # check the claims and rebuild index.html
pytest                     # run the checks
```

After a project changes, `python build.py --refresh` copies its README, requirements and cover figure again (it reads the projects
from the Desktop folder named at the top of `build.py`, and needs `pip install pillow`).

## The five projects

| Project | Live dashboard | Code |
|---|---|---|
| Financial inclusion in Pakistan | [dashboard](https://maira-w.github.io/pakistan-financial-inclusion/) | [repository](https://github.com/Maira-W/pakistan-financial-inclusion) |
| Pakistan remittance corridors | [dashboard](https://maira-w.github.io/pakistan-remittance-corridors/) | [repository](https://github.com/Maira-W/pakistan-remittance-corridors) |
| PSX sector risk and return | [dashboard](https://maira-w.github.io/psx-sector-risk-return/) | [repository](https://github.com/Maira-W/psx-sector-risk-return) |
| Credit card default scorecard | [dashboard](https://maira-w.github.io/credit-risk-scorecard/) | [repository](https://github.com/Maira-W/credit-risk-scorecard) |
| Mobile-wallet funnel | [dashboard](https://maira-w.github.io/mobile-wallet-funnel/) | [repository](https://github.com/Maira-W/mobile-wallet-funnel) |

Code is MIT-licensed (see `LICENSE`). The cover pictures are figures from the projects above, which are MIT-licensed too.
