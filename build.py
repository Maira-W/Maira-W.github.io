#!/usr/bin/env python3
"""Build the portfolio: the home page, one case-study page per project, the one-page summary, robots.txt and sitemap.xml.

    python -P build.py             check every claim against sources/, then write the pages
    python -P build.py --refresh   first copy the five projects' READMEs, requirements, result tables, figures and cover pictures from this PC

Nothing about a project's results is typed into a page by hand. Statements in content.py and cases.py carry "proof": exact text that must
occur in that project's own README (copies are kept in sources/, so the check also runs on GitHub). The case-study pages take whole README
sections word for word; the interactive charts are drawn from copies of the projects' own result tables. A missing proof stops the build.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))          # so that `python -P build.py` finds content.py and cases.py
import cases as K  # noqa: E402
import content as C  # noqa: E402

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "sources"
IMG = ROOT / "assets" / "img"
DESKTOP = Path(r"C:\Users\maira\OneDrive\Desktop")          # where the five projects live on this PC (used only by --refresh)
GITHUB_USER = "Maira-W"
COVER_WIDTH = 1100
PDF_NAME = "Maira_Waheed_Portfolio_Summary.pdf"
SECTION_TITLES = {"found": "What I found", "shows": "What this project shows", "do": "What to do with it", "how": "How it was built",
                  "limits": "Honest limits", "reproduce": "Run it yourself"}


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


# ---------------------------------------------------------------------------------------------------------------------------------
# Sources: copies of the projects' READMEs, so that every claim can be checked (also on GitHub, where the projects are not on disk)
# ---------------------------------------------------------------------------------------------------------------------------------
def readme_text(repo: str) -> str:
    return (SRC / f"{repo}.README.md").read_text(encoding="utf-8")


def load_sources() -> dict[str, dict[str, str]]:
    out = {}
    for path in sorted(SRC.glob("*.README.md")):
        repo = path.name[: -len(".README.md")]
        req = SRC / f"{repo}.requirements.txt"
        out[repo] = {"readme": norm(path.read_text(encoding="utf-8")), "requirements": req.read_text(encoding="utf-8") if req.exists() else ""}
    return out


def repo_of(project_id: str) -> str:
    return next(p["repo"] for p in C.PROJECTS if p["id"] == project_id)


def collect_checks() -> list[tuple[str, str, str, bool]]:
    """Every (where, repo, text that must occur in that repo's README, ignore case)."""
    checks = []
    for f in C.FACTS:
        checks += [(f"fact '{f['label']}'", repo, text, False) for repo, text in f["proof"]]
    for p in C.PROJECTS:
        r = p["repo"]
        checks += [(f"{p['id']}: pitch", r, t, False) for t in p["pitch_proof"]]
        for kind in ("findings", "how", "made"):
            for i, item in enumerate(p[kind]):
                checks += [(f"{p['id']}: {kind}[{i}]", r, t, False) for t in item["proof"]]
        checks += [(f"{p['id']}: limit", r, t, False) for t in p["limit"]["proof"]]
        for i, q in enumerate(K.CASES[p["id"]]["faq"]):
            checks += [(f"{p['id']}: faq[{i}]", r, t, False) for t in q["proof"]]
    for h in C.HOW:
        checks += [(f"how-I-work '{h['title']}'", repo, text, False) for repo, text in h["proof"]]
    for g in C.SKILLS:
        checks += [(f"skills '{g['group']}'", repo, text, False) for repo, text in g["proof"]]
    for row in K.MATRIX:
        checks += [(f"matrix '{row['skill']}'", repo_of(pid), kw, True) for pid, kw in row["cells"].items()]
    return checks


def failed_checks(sources: dict) -> list[str]:
    bad = []
    for where, repo, text, ignore_case in collect_checks():
        if repo not in sources:
            bad.append(f"{where}: no source copy for '{repo}'")
            continue
        hay = sources[repo]["readme"]
        if (norm(text).lower() not in hay.lower()) if ignore_case else (norm(text) not in hay):
            bad.append(f"{where}: not found in {repo} README: {text!r}")
    for p in C.PROJECTS:                                    # the libraries named on a card must be in that project's requirements.txt
        reqs = sources.get(p["repo"], {}).get("requirements", "").lower()
        for lib in p["libs"]:
            if not re.search(rf"^{re.escape(lib.lower())}\b", reqs, re.M):
                bad.append(f"{p['id']}: library {lib} is not in {p['repo']}'s requirements.txt")
    all_reqs = "\n".join(s["requirements"].lower() for s in sources.values())
    for group in C.SKILLS:
        for lib in group["libs"]:
            if not re.search(rf"^{re.escape(lib.lower())}\b", all_reqs, re.M):
                bad.append(f"skills: {lib} is in none of the projects' requirements.txt")
    return bad


def to_webp(src: Path, dest: Path, width: int = COVER_WIDTH, quality: int = 82) -> dict:
    from PIL import Image

    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "WEBP", quality=quality, method=6)
    return {"width": im.width, "height": im.height, "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest()}


def refresh() -> None:
    """Copy the READMEs, requirements, result tables, figures and Power BI page pictures from this PC."""
    SRC.mkdir(exist_ok=True)
    mf: dict = {"projects": {}, "covers": {}, "figures": {}, "powerbi": {}, "data": {}}
    for p in C.PROJECTS:
        repo_dir = DESKTOP / p["repo"]
        readme = (repo_dir / "README.md").read_bytes()
        (SRC / f"{p['repo']}.README.md").write_bytes(readme)
        (SRC / f"{p['repo']}.requirements.txt").write_bytes((repo_dir / "requirements.txt").read_bytes())
        sha = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        mf["projects"][p["repo"]] = {"commit": sha, "readme_sha256": hashlib.sha256(readme.replace(b"\r\n", b"\n")).hexdigest()}
        fig = repo_dir / "docs" / "figures" / p["cover"]["figure"]
        mf["covers"][p["id"]] = {"figure": f"{p['repo']}/docs/figures/{p['cover']['figure']}", **to_webp(fig, IMG / f"{p['id']}.webp", quality=84)}
        case = K.CASES[p["id"]]
        mf["figures"][p["id"]] = {f: to_webp(repo_dir / "docs" / "figures" / f, IMG / p["id"] / (Path(f).stem + ".webp")) for f in case["figures"]}
        mf["powerbi"][p["id"]] = {f: to_webp(repo_dir / "docs" / "powerbi_pages" / f, IMG / p["id"] / "powerbi" / (Path(f).stem + ".webp"))
                                  for f in case["powerbi"]}
        data_dir = SRC / "data" / p["repo"]
        data_dir.mkdir(parents=True, exist_ok=True)
        mf["data"][p["id"]] = {}
        for name in case["chart"]["files"]:
            raw = (repo_dir / "data" / "processed" / name).read_bytes()
            (data_dir / name).write_bytes(raw)
            mf["data"][p["id"]][name] = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    (SRC / "MANIFEST.json").write_text(json.dumps(mf, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"refreshed {len(C.PROJECTS)} projects")


def manifest() -> dict:
    return json.loads((SRC / "MANIFEST.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------------------------------------------------------------
# Taking whole sections out of a README, as safe HTML
# ---------------------------------------------------------------------------------------------------------------------------------
def link_url(url: str, repo: str) -> str | None:
    if url.startswith(("http://", "https://", "mailto:")):
        return url
    if url.startswith("#"):
        return None
    path = re.sub(r"^(\./)+", "", url).lstrip("/")
    last = path.rstrip("/").split("/")[-1]
    kind = "blob" if ("." in last or last == "LICENSE") else "tree"
    return f"https://github.com/{GITHUB_USER}/{repo}/{kind}/main/{path}"


LINK = re.compile(r"\[((?:[^\[\]`]|`[^`]*`)+)\]\(([^)\s]+)\)")


def md_spans(text: str) -> str:
    """Code, bold and italics (no links) as HTML; everything else is escaped."""
    out = []
    for part in re.split(r"(`[^`]+`)", text):
        if len(part) > 1 and part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{esc(part[1:-1])}</code>")
            continue
        t = esc(part)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
        out.append(t)
    return "".join(out)


def md_inline(text: str, repo: str) -> str:
    """README inline markup (links, code, bold, italics) as HTML; everything else is escaped. Links are read first, so a link label can hold code."""
    out, pos = [], 0
    for m in LINK.finditer(text):
        out.append(md_spans(text[pos:m.start()]))
        url = link_url(m.group(2), repo)
        label = md_spans(m.group(1))
        out.append(f'<a href="{esc(url)}">{label}</a>' if url else label)
        pos = m.end()
    out.append(md_spans(text[pos:]))
    return "".join(out)


def h2_section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}[ \t]*$", text, re.M)
    if not m:
        raise KeyError(f"no section '## {heading}'")
    rest = text[m.end():]
    n = re.search(r"^## |^---[ \t]*$", rest, re.M)
    return rest[: n.start()] if n else rest


def intro_region(text: str) -> str:
    m = re.search(r"^# .+$", text, re.M)
    rest = text[m.end():]
    n = re.search(r"^## ", rest, re.M)
    return rest[: n.start()] if n else rest


def split_blocks(region: str) -> list[str]:
    """Blocks separated by blank lines; a code fence is one block."""
    blocks, cur, fence = [], [], False
    for line in region.split("\n"):
        if line.lstrip().startswith("```"):
            if fence:
                cur.append(line)
                blocks.append("\n".join(cur))
                cur, fence = [], False
            else:
                if cur:
                    blocks.append("\n".join(cur))
                cur, fence = [line], True
            continue
        if fence:
            cur.append(line)
        elif not line.strip():
            if cur:
                blocks.append("\n".join(cur))
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append("\n".join(cur))
    return blocks


LIST_ITEM = re.compile(r"^([-*]|\d+\.)\s+(.*)$")
BAR = "|"


def table_html(block: str, repo: str) -> str:
    rows = [r.strip().strip(BAR) for r in block.split("\n") if r.strip()]
    cells = [[c.strip() for c in re.split(r"(?<!\\)\|", r)] for r in rows]
    head, body = cells[0], cells[2:]
    th = "".join(f"<th>{md_inline(c, repo)}</th>" for c in head)
    tr = ""
    for r in body:
        tr += "<tr>" + "".join(f"<td>{md_inline(c.replace(chr(92) + BAR, BAR), repo)}</td>" for c in r) + "</tr>"
    return f'<div class="table-wrap"><table class="readme-table"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def block_html(block: str, repo: str) -> str:
    first = block.lstrip()
    if first.startswith("```"):
        lines = block.split("\n")
        body = "\n".join(lines[1:-1] if lines[-1].strip().startswith("```") else lines[1:])
        return f'<pre class="code" tabindex="0"><code>{esc(body)}</code></pre>'
    if first.startswith(("![", "[![", "<", "---")):
        return ""
    if first.startswith(BAR):
        return table_html(block, repo)
    if first.startswith(">"):
        text = " ".join(re.sub(r"^>\s?", "", ln) for ln in block.split("\n"))
        return f'<aside class="callout">{md_inline(text, repo)}</aside>'
    if first.startswith("### "):
        return f"<h3>{md_inline(first[4:], repo)}</h3>"
    out, para, items, kind = [], [], [], [None]

    def flush_para():
        if para:
            out.append(f"<p>{md_inline(' '.join(para), repo)}</p>")
            para.clear()

    def flush_list():
        if items:
            tag = "ol" if kind[0] == "ol" else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{md_inline(' '.join(i), repo)}</li>" for i in items) + f"</{tag}>")
            items.clear()
            kind[0] = None

    for line in block.split("\n"):
        m = LIST_ITEM.match(line)
        if m:
            flush_para()
            kind[0] = kind[0] or ("ol" if m.group(1)[0].isdigit() else "ul")
            items.append([m.group(2)])
        elif items and line.startswith((" ", "\t")):
            items[-1].append(line.strip())
        else:
            flush_list()
            para.append(line.strip())
    flush_para()
    flush_list()
    return "".join(out)


def section_html(repo: str, heading: str) -> str:
    return "".join(block_html(b, repo) for b in split_blocks(h2_section(readme_text(repo), heading)))


def intro_html(repo: str, starts: list[str]) -> str:
    blocks = split_blocks(intro_region(readme_text(repo)))
    out = []
    for s in starts:
        hit = next((b for b in blocks if b.lstrip().startswith(s)), None)
        if hit is None:
            raise KeyError(f"{repo}: no README paragraph starting {s!r}")
        out.append(block_html(hit, repo))
    return "".join(out)


def caption_of(repo: str, folder: str, filename: str) -> str:
    text = readme_text(repo)
    m = re.search(r"!\[([^\]]*)\]\(" + re.escape(f"docs/{folder}/{filename}") + r"\)", text)
    if m and m.group(1).strip():
        return m.group(1).strip()
    m = re.search(re.escape(f"docs/{folder}/{filename}") + r"[^\n]{0,400}?<sub>(.*?)</sub>", text)
    if m:
        return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    raise KeyError(f"{repo}: no caption for {filename}")


# ---------------------------------------------------------------------------------------------------------------------------------
# The data behind each interactive chart, read from copies of the projects' own result tables
# ---------------------------------------------------------------------------------------------------------------------------------
def read_csv(project_id: str, name: str) -> list[dict]:
    with open(SRC / "data" / repo_of(project_id) / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(x: str | float, digits: int = 4) -> float:
    return round(float(x), digits)


def payload_scatter(pid: str) -> dict:
    rows = read_csv(pid, "cross_country.csv")
    rank = {r["country"]: k for k, r in enumerate(sorted(rows, key=lambda r: float(r["account"])), start=1)}    # 1 = lowest account ownership, from unrounded values
    pts = [{"c": r["country"], "n": r["name"], "region": r["region"].strip(), "gdp": round(float(r["gdp_pc_ppp"])),
            "acc": num(r["account"], 1), "exp": num(r["expected_account"], 1), "lo": num(r["pred_low"], 1), "hi": num(r["pred_high"], 1),
            "rk": rank[r["country"]]} for r in rows]
    return {"kind": "scatter", "home": "PAK", "peers": [p["c"] for p in pts if p["region"] == "South Asia"], "points": pts}


def payload_bars(pid: str) -> dict:
    rows = read_csv(pid, "corridor_summary.csv")
    return {"kind": "bars", "rows": [{"n": r["corridor"], "region": r["region"], "share": num(r["share_fy26_pct"], 1), "growth": num(r["growth_fy26_pct"], 1),
                                      "added": round(float(r["added_fy26_usd_m"])), "usd": round(float(r["fy26_usd_m"]))} for r in rows]}


def payload_sectors(pid: str) -> dict:
    summary = read_csv(pid, "sector_summary.csv")
    dist = {r["sector"]: [num(r[f"rank_{k}"], 4) for k in range(1, 23)] for r in read_csv(pid, "sector_rank_distribution.csv")}
    ranked = [r for r in summary if r["ranked"] == "True"]
    market = next(r for r in summary if r["sector"] == "Whole market")
    return {"kind": "sectors", "market": num(market["sharpe"], 2),
            "rows": [{"n": r["sector"], "k": int(r["n_companies"]), "sharpe": num(r["sharpe"], 2), "lo": num(r["sharpe_lo"], 2), "hi": num(r["sharpe_hi"], 2),
                      "cagr": num(r["cagr"], 3), "vol": num(r["volatility"], 3), "dd": num(r["max_drawdown"], 3), "ranks": dist[r["sector"]]} for r in ranked]}


def payload_credit(pid: str) -> dict:
    curve = read_csv(pid, "profit_curve.csv")
    lines = {}
    for model, label in (("scorecard", "Scorecard"), ("challenger", "Gradient boosting")):
        rows = sorted((num(r["approved_share"], 4), num(r["profit_per_account"], 1), num(r["default_rate_approved"], 4)) for r in curve if r["model"] == model)
        step = max(1, len(rows) // 220)
        lines[label] = [list(r) for r in rows[::step]]
    cut = {(r["model"], r["rule"]): r for r in read_csv(pid, "cutoffs.csv")}
    marks = {}
    for m, label in (("scorecard", "Scorecard"), ("challenger", "Gradient boosting")):
        row = cut[(m, "break-even probability")]
        marks[label] = {"share": num(row["approved_share"], 4), "profit": num(row["profit_per_account"], 1), "cutoff": num(row["cutoff"], 4)}
    scen = [{"date": r["date"], "rate": num(r["policy_rate"], 4), "pd": num(r["break_even_pd"], 4), "share": num(r["approved_share"], 4),
             "default": num(r["default_rate_approved"], 4), "profit": num(r["profit_per_account"], 1),
             "kept": num(r["profit_per_account_first_cutoff_kept"], 1), "kept_share": num(r["approved_share_first_cutoff_kept"], 4)}
            for r in read_csv(pid, "scenarios.csv")]
    return {"kind": "credit", "lines": lines, "marks": marks, "scenarios": scen}


def payload_funnel(pid: str) -> dict:
    overall = read_csv(pid, "funnel_overall.csv")
    gaps = {r["key"]: r for r in read_csv(pid, "gender_gap.csv")}
    steps = [{"n": r["step"], "key": r["key"], "users": int(r["users"]), "share": num(r["share"], 4), "lo": num(r["share_low"], 4), "hi": num(r["share_high"], 4),
              "conv": num(r["step_conversion"], 4)} for r in overall]
    groups = {}
    for who in ("women", "men"):
        cum, row = 1.0, [1.0]
        for s in steps[1:]:
            cum *= float(gaps[s["key"]][f"{who}_rate"])
            row.append(round(cum, 4))
        end = float(gaps["all"][f"{who}_rate"])
        if abs(cum - end) > 1e-4:
            raise ValueError(f"funnel by {who}: step rates multiply to {cum:.5f}, the table says {end:.5f}")
        groups[who] = row
    exp = [{"n": r["metric"], "role": r["role"], "p0": num(r["p0"], 4), "p1": num(r["p1"], 4), "diff": num(float(r["diff"]) * 100, 2),
            "lo": num(float(r["ci_low"]) * 100, 2), "hi": num(float(r["ci_high"]) * 100, 2)} for r in read_csv(pid, "exp1_metrics.csv")]
    return {"kind": "funnel", "steps": steps, "women": groups["women"], "men": groups["men"], "exp": exp}


PAYLOADS = {"scatter": payload_scatter, "bars": payload_bars, "sectors": payload_sectors, "credit": payload_credit, "funnel": payload_funnel}


def tbl(caption: str, headers: list[str], rows: list[list], left: int = 1) -> str:
    th = ""
    for i, h in enumerate(headers):
        cls = "" if i < left else ' class="r"'
        th += f'<th scope="col"{cls}>{esc(h)}</th>'
    tr = ""
    for r in rows:
        cells = ""
        for j, c in enumerate(r):
            if j == 0:
                cells += f'<th scope="row">{esc(str(c))}</th>'
            elif j < left:
                cells += f"<td>{esc(str(c))}</td>"
            else:
                cells += f'<td class="r">{esc(str(c))}</td>'
        tr += f"<tr>{cells}</tr>"
    return (f'<div class="table-wrap"><table class="data-table"><caption>{esc(caption)}</caption><thead><tr>{th}</tr></thead>'
            f"<tbody>{tr}</tbody></table></div>")


def payload_tables(pl: dict) -> str:
    k = pl["kind"]
    if k == "scatter":
        rows = sorted(pl["points"], key=lambda p: p["acc"])
        return tbl("Account ownership and income by economy (lowest ownership first)",
                   ["Economy", "Income per person (PPP $)", "Adults with an account (%)", "Predicted by income (%)", "Gap (points)"],
                   [[p["n"], f"{p['gdp']:,}", p["acc"], p["exp"], f"{p['acc'] - p['exp']:+.1f}"] for p in rows])
    if k == "bars":
        return tbl("Remittances by sending country, FY26", ["Corridor", "Region", "FY26 (US$ million)", "Share of FY26 (%)", "Growth on FY25 (%)", "Added in FY26 (US$ million)"],
                   [[r["n"], r["region"], f"{r['usd']:,}", r["share"], f"{r['growth']:+.1f}", f"{r['added']:+,}"] for r in pl["rows"]], left=2)
    if k == "sectors":
        return tbl(f"Sharpe ratio by sector with its 95% range (whole market {pl['market']:.2f})",
                   ["Sector", "Companies", "Sharpe ratio", "95% low", "95% high", "Chance of ranking first (%)"],
                   [[r["n"], r["k"], f"{r['sharpe']:.2f}", f"{r['lo']:.2f}", f"{r['hi']:.2f}", f"{r['ranks'][0] * 100:.1f}"] for r in pl["rows"]])
    if k == "credit":
        return tbl("Policy-rate scenarios for the scorecard", ["Date", "Policy rate (%)", "Break-even default probability (%)", "Accounts approved (%)",
                                                              "Profit per account, NT$ (cut-off reset)", "Profit per account, NT$ (first cut-off kept)"],
                   [[r["date"], f"{r['rate'] * 100:.2f}", f"{r['pd'] * 100:.1f}", f"{r['share'] * 100:.1f}", f"{r['profit']:.0f}", f"{r['kept']:.0f}"]
                    for r in pl["scenarios"]])
    steps = pl["steps"]
    funnel = tbl("Share of installs reaching each step within 30 days", ["Step", "People", "Everyone (%)", "95% range (%)", "Women (%)", "Men (%)"],
                 [[s["n"], f"{s['users']:,}", f"{s['share'] * 100:.1f}", f"{s['lo'] * 100:.1f} to {s['hi'] * 100:.1f}", f"{pl['women'][i] * 100:.1f}", f"{pl['men'][i] * 100:.1f}"]
                  for i, s in enumerate(steps)])
    exp = tbl("Experiment 1: a simpler CNIC check, treatment minus control", ["Metric", "Control (%)", "Treatment (%)", "Difference (points)", "95% range (points)"],
              [[r["n"], f"{r['p0'] * 100:.2f}", f"{r['p1'] * 100:.2f}", f"{r['diff']:+.2f}", f"{r['lo']:+.2f} to {r['hi']:+.2f}"] for r in pl["exp"]])
    return funnel + exp


# ---------------------------------------------------------------------------------------------------------------------------------
# Page pieces
# ---------------------------------------------------------------------------------------------------------------------------------
def rich(text: str) -> str:
    """Escape, then allow **bold** and `code`."""
    t = esc(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


ICONS = {
    "github": '<path d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 '
              '1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 '
              '0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.78 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.42-2.69 5.39-5.25 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5z"/>',
    "mail": '<path d="M3 5.5h18a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-11a1 1 0 0 1 1-1zm1.2 2 7.8 5.2 7.8-5.2M4 17.5l5.6-5.2m10.4 5.2-5.6-5.2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    "link": '<path d="M14 4h6v6m0-6-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "doc": '<path d="M7 3h7l5 5v12a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zm7 0v5h5M9 13h6M9 17h6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    "chart": '<path d="M4 20V4M4 20h16M8 16v-4m4 4V8m4 8v-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "book": '<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v15H5.5A1.5 1.5 0 0 0 4 20.5zM20 5.5A1.5 1.5 0 0 0 18.5 4H13v15h5.5a1.5 1.5 0 0 1 1.5 1.5z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    "download": '<path d="M12 4v11m0 0 4.5-4.5M12 15l-4.5-4.5M5 20h14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "sun": '<circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>',
}


def icon(name: str, size: int = 18) -> str:
    fill = ' fill="currentColor"' if name == "github" else ""
    return f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24"{fill} aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


def project_links(p: dict) -> dict[str, str]:
    base = f"https://github.com/{GITHUB_USER}/{p['repo']}"
    return {"dashboard": f"https://{GITHUB_USER.lower()}.github.io/{p['repo']}/", "repo": base, "memo": f"{base}/blob/main/docs/recommendation_memo.md"}


def case_url(p: dict, root: str = "") -> str:
    return f"{root}projects/{p['id']}/"


FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' "
           "fill='%231f63b8'/%3E%3Ctext x='32' y='45' font-family='Segoe UI,Arial,sans-serif' font-size='38' font-weight='700' "
           "text-anchor='middle' fill='white'%3EM%3C/text%3E%3C/svg%3E")


def shell(*, root: str, title: str, description: str, url: str, og: str, body: str, ld: dict | list, scripts: list[str], nav_home: bool) -> str:
    s = C.SITE
    nav = [("projects", "Projects"), ("skills", "Skills"), ("how", "How I work"), ("about", "About")]
    base = "" if nav_home else root
    links = "".join(f'<a href="{base}#{i}" data-section="{i}">{t}</a>' for i, t in nav)
    scripts_html = "".join(f'<script src="{root}assets/js/{name}" defer></script>' for name in scripts)
    brand_href = root or "#top"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#1f63b8">
  <link rel="canonical" href="{esc(url)}">
  <link rel="icon" href="{FAVICON}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(url)}">
  <meta property="og:image" content="{esc(og)}">
  <meta name="twitter:card" content="summary_large_image">
  <script>document.documentElement.classList.add("js"); try {{ var t = localStorage.getItem("theme"); if (t === "light" || t === "dark") document.documentElement.dataset.theme = t; }} catch (e) {{}}</script>
  <link rel="stylesheet" href="{root}assets/css/style.css">
  <link rel="stylesheet" href="{root}assets/css/case.css">
  <script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body>
  <a class="skip" href="#main">Skip to the content</a>
  <header class="site-header">
    <div class="wrap bar">
      <a class="brand" href="{brand_href}" aria-label="{esc(s['name'])}, home"><span class="mark" aria-hidden="true">M</span><span>{esc(s['name'])}</span></a>
      <button class="menu" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu">{icon('menu', 22)}</button>
      <nav id="site-nav" aria-label="Main">
        {links}
        <a class="btn small primary" href="{base}#contact">Contact</a>
      </nav>
      <button class="theme" type="button" aria-label="Switch between light and dark colours">
        <span class="when-light">{icon('moon', 20)}</span><span class="when-dark">{icon('sun', 20)}</span>
      </button>
    </div>
  </header>
{body}
  <footer class="site-footer">
    <div class="wrap">
      <p>© 2026 {esc(s['name'])}. Updated {esc(s['updated'])}. <a href="https://github.com/{GITHUB_USER}/{GITHUB_USER}.github.io">Source of this page</a></p>
      <p><a href="{root}assets/{PDF_NAME}">One-page summary (PDF)</a> <span aria-hidden="true">·</span> <a href="#top">Back to the top</a></p>
    </div>
  </footer>
{scripts_html}
</body>
</html>
"""


def matrix_rows() -> list[dict]:
    """Each matrix row with an id, and the projects that use it."""
    return [{"id": f"s{i}", "skill": r["skill"], "projects": [p["id"] for p in C.PROJECTS if p["id"] in r["cells"]]} for i, r in enumerate(K.MATRIX)]


def render_matrix() -> str:
    head = ""
    for i, p in enumerate(C.PROJECTS, start=1):
        head += (f'<th scope="col"><a href="{case_url(p)}" title="{esc(p["title"])}"><span class="mx-n" aria-hidden="true">{i}</span>'
                 f'<span class="sr-only">{esc(p["title"])}</span></a></th>')
    body = ""
    for row in matrix_rows():
        cells = ""
        for p in C.PROJECTS:
            if p["id"] in row["projects"]:
                label = esc(f"{p['title']}: uses {row['skill']}")
                cells += f'<td><a class="dot" href="{case_url(p)}" aria-label="{label}"><span aria-hidden="true">●</span></a></td>'
            else:
                cells += '<td><span class="sr-only">not shown</span></td>'
        body += (f'<tr data-row="{row["id"]}"><th scope="row"><span class="skill-name">{esc(row["skill"])}</span> '
                 f'<button class="skill-filter" type="button" data-row="{row["id"]}" hidden>Show projects</button></th>{cells}</tr>')
    legend = " ".join(f'<span><b>{i}</b> {esc(p["title"])}</span>' for i, p in enumerate(C.PROJECTS, start=1))
    cap = "Which project shows which skill. A dot means the project's README names it."
    return (f'<div class="matrix-wrap"><table class="matrix"><caption class="sr-only">{esc(cap)}</caption>'
            f'<thead><tr><th scope="col">Skill</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="matrix-legend">{legend}</p>')


def render_card(i: int, p: dict, covers: dict) -> str:
    links = project_links(p)
    cv = covers[p["id"]]
    rows_for = " ".join(r["id"] for r in matrix_rows() if p["id"] in r["projects"])
    findings = "".join(f"<li>{rich(f['text'])}</li>" for f in p["findings"])
    how = "".join(f"<li>{rich(h['text'])}</li>" for h in p["how"])
    made = "".join(f"<li>{rich(m['text'])}</li>" for m in p["made"])
    tags = "".join(f"<li>{esc(t)}</li>" for t in p["libs_display"] + p["topics"])
    return f"""
      <article class="project" id="{p['id']}" data-rows="{rows_for}" aria-labelledby="{p['id']}-title">
        <figure class="project-media">
          <a href="{case_url(p)}" class="media-link" aria-label="Read the {esc(p['title'])} case study">
            <img src="assets/img/{p['id']}.webp" width="{cv['width']}" height="{cv['height']}" alt="{esc(p['cover']['alt'])}" loading="lazy" decoding="async">
          </a>
          <figcaption>{esc(p['cover']['caption'])}</figcaption>
        </figure>
        <div class="project-body">
          <p class="eyebrow"><span class="num">{i:02d}</span> {esc(p['topic'])}</p>
          <h3 id="{p['id']}-title"><a class="title-link" href="{case_url(p)}">{esc(p['title'])}</a></h3>
          <p class="subtitle">{esc(p['subtitle'])}</p>
          <p class="pitch">{rich(p['pitch'])}</p>
          <h4 class="mini">What I found</h4>
          <ul class="findings">{findings}</ul>
          <p class="limit"><strong>Honest limit.</strong> {rich(p['limit']['text'])}</p>
          <ul class="tags" aria-label="Tools and topics">{tags}</ul>
          <div class="actions">
            <a class="btn primary" href="{case_url(p)}">{icon('book')}<span>Case study</span></a>
            <a class="btn" href="{links['dashboard']}">{icon('chart')}<span>Live dashboard</span></a>
            <a class="btn" href="{links['memo']}">{icon('doc')}<span>Memo</span></a>
            <a class="btn" href="{links['repo']}">{icon('github')}<span>Code</span></a>
          </div>
          <details class="more">
            <summary>How I did it, and what is in the repository</summary>
            <h4 class="mini">How</h4>
            <ul>{how}</ul>
            <h4 class="mini">What is in the repository</h4>
            <ul>{made}</ul>
          </details>
        </div>
      </article>"""


def render_home(covers: dict) -> str:
    s = C.SITE
    facts = "".join(f'<li><span class="fact-n">{esc(f["number"])}</span><span class="fact-l">{esc(f["label"])}</span></li>' for f in C.FACTS)
    projects = "".join(render_card(i, p, covers) for i, p in enumerate(C.PROJECTS, start=1))
    how = "".join(f'<li class="card"><h3>{esc(h["title"])}</h3><p>{rich(h["text"])}</p></li>' for h in C.HOW)
    skills = "".join(
        f'<div class="skill-group"><h3>{esc(g["group"])}</h3><ul class="chips">' + "".join(f"<li>{esc(x)}</li>" for x in g["items"]) + "</ul></div>"
        for g in C.SKILLS)
    about = "".join(f"<p>{rich(t)}</p>" for t in C.ABOUT)
    mail = f'<a class="btn primary" href="mailto:{esc(s["email"])}">{icon("mail")}<span>{esc(s["email"])}</span></a>' if s["email"] else ""
    linkedin = f'<a class="btn" href="{esc(s["linkedin"])}">{icon("link")}<span>LinkedIn</span></a>' if s["linkedin"] else ""
    body = f"""
  <main id="main">
    <section class="hero wrap" id="top">
      <div class="hero-text">
        <p class="eyebrow">{esc(s['name'])} <span aria-hidden="true">·</span> {esc(s['role'])}</p>
        <h1>{esc(s['tagline'])}</h1>
        <p class="lead">{esc(s['intro'])}</p>
        <div class="actions">
          <a class="btn primary big" href="#projects">See the five projects</a>
          <a class="btn big" href="{esc(s['github'])}">{icon('github')}<span>GitHub</span></a>
          <a class="btn big" href="#contact">{icon('mail')}<span>Get in touch</span></a>
        </div>
        <p class="open">{esc(s['open_to'])} <a class="dl" href="assets/{PDF_NAME}">{icon('download', 16)}<span>One-page summary (PDF)</span></a></p>
      </div>
      <ul class="facts" aria-label="The portfolio at a glance">{facts}</ul>
    </section>

    <section class="band wrap" id="projects" aria-labelledby="projects-h">
      <h2 id="projects-h">Five projects, each starting from a question people really ask</h2>
      <p class="section-lead">Public data in, something a decision-maker can use out: a dashboard to explore, a memo to read, and code anyone can rerun.
      Each project has a case-study page with an interactive chart. Every result quoted is taken from the project's own README; this site's build stops if one stops matching.</p>
      <p class="filter-status" id="filter-status" role="status" aria-live="polite" hidden></p>
      <div class="projects">{projects}
      </div>
    </section>

    <section class="band wrap" id="skills" aria-labelledby="skills-h">
      <h2 id="skills-h">Skills, and where each one is shown</h2>
      <p class="section-lead">A dot means the project's README names the skill. Choose "Show projects" on a row to filter the five projects above.</p>
      {render_matrix()}
      <h3 class="sub-h">Tools and data I have used</h3>
      <div class="skills">{skills}</div>
    </section>

    <section class="band wrap" id="how" aria-labelledby="how-h">
      <h2 id="how-h">How I work</h2>
      <ul class="cards">{how}</ul>
    </section>

    <section class="band wrap about" id="about" aria-labelledby="about-h">
      <h2 id="about-h">About me</h2>
      <div class="prose">{about}</div>
    </section>

    <section class="band wrap contact" id="contact" aria-labelledby="contact-h">
      <h2 id="contact-h">Let's talk</h2>
      <p class="section-lead">If you are hiring for a data analyst role, I would be glad to hear from you. The quickest way to see how I work is to open a dashboard and read a memo.</p>
      <div class="actions">
        {mail}
        <a class="btn" href="{esc(s['github'])}">{icon('github')}<span>github.com/{GITHUB_USER}</span></a>
        {linkedin}
        <a class="btn" href="assets/{PDF_NAME}">{icon('download')}<span>One-page summary (PDF)</span></a>
      </div>
    </section>
  </main>"""
    ld = {"@context": "https://schema.org", "@type": "Person", "name": s["name"], "jobTitle": s["role"], "url": s["url"],
          "sameAs": [s["github"]] + ([s["linkedin"]] if s["linkedin"] else [])}
    return shell(root="", title=s["title"], description=s["description"], url=s["url"], og=f"{s['url']}assets/og.png", body=body, ld=ld,
                 scripts=["site.js"], nav_home=True)


def plain(text: str) -> str:
    return re.sub(r"[*`]", "", text)


def render_case(idx: int, mf: dict) -> str:
    p = C.PROJECTS[idx]
    s = C.SITE
    case = K.CASES[p["id"]]
    repo = p["repo"]
    links = project_links(p)
    root = "../../"
    secs = case["sections"]
    figs_mf = mf["figures"][p["id"]]
    pb_mf = mf["powerbi"][p["id"]]

    def sec(key: str) -> str:
        return section_html(repo, secs[key])

    def block(key: str, title: str, inner: str, extra_class: str = "") -> str:
        return (f'<section class="band wrap" id="{key}" aria-labelledby="{key}-h"><h2 id="{key}-h">{title}</h2>{inner}</section>')

    jump = [("question", "The question"), ("explore", "Explore it"), ("found", "What I found")]
    parts = []
    note = intro_html(repo, [case["note"]]) if case["note"] else ""
    parts.append(block("question", "The question", f'<div class="readme">{intro_html(repo, case["intro"])}{note}</div>'))
    chart = case["chart"]
    pl = PAYLOADS[chart["kind"]](p["id"])
    data_json = json.dumps(pl, separators=(",", ":")).replace("</", "<\\/")
    parts.append(block("explore", f"Explore it: {esc(chart['title'])}",
                       f'<p class="section-lead">{esc(chart["how_to"])}</p>'
                       f'<div class="chart-card" data-chart="{chart["kind"]}"><p class="chart-fallback">The interactive chart needs JavaScript. '
                       f'The numbers it draws are in the table below.</p></div>'
                       f'<details class="numbers"><summary>View the numbers behind this chart</summary>{payload_tables(pl)}</details>'
                       f'<script type="application/json" id="chart-data">{data_json}</script>'))
    parts.append(block("found", SECTION_TITLES["found"], f'<div class="readme">{sec("found")}</div>'))
    if "shows" in secs:
        jump.append(("shows", "What it shows"))
        parts.append(block("shows", SECTION_TITLES["shows"], f'<div class="readme">{sec("shows")}</div>'))
    if "do" in secs:
        jump.append(("do", "What to do with it"))
        parts.append(block("do", SECTION_TITLES["do"], f'<div class="readme">{sec("do")}</div>'))
    figs = ""
    for f in case["figures"]:
        path = f'{root}assets/img/{p["id"]}/{Path(f).stem}.webp'
        cap = caption_of(repo, "figures", f)
        figs += (f'<figure><a href="{path}"><img src="{path}" width="{figs_mf[f]["width"]}" height="{figs_mf[f]["height"]}" alt="{esc(cap)}" '
                 f'loading="lazy" decoding="async"></a><figcaption>{esc(cap)}</figcaption></figure>')
    jump.append(("figures", "Figures"))
    parts.append(block("figures", "Figures", f'<div class="gallery">{figs}</div>'))
    if case["powerbi"]:
        shots = ""
        for f in case["powerbi"]:
            path = f'{root}assets/img/{p["id"]}/powerbi/{Path(f).stem}.webp'
            cap = caption_of(repo, "powerbi_pages", f)
            shots += (f'<figure><a href="{path}"><img src="{path}" width="{pb_mf[f]["width"]}" height="{pb_mf[f]["height"]}" '
                      f'alt="Power BI report, {esc(cap)}" loading="lazy" decoding="async"></a><figcaption>{esc(cap)}</figcaption></figure>')
        jump.append(("powerbi", "Power BI"))
        parts.append(block("powerbi", "The Power BI report", f'<div class="gallery two">{shots}</div>'))
    if "how" in secs:
        jump.append(("how", "How it was built"))
        parts.append(block("how", esc(case.get("how_title", SECTION_TITLES["how"])), f'<div class="readme">{sec("how")}</div>'))
    jump.append(("limits", "Honest limits"))
    parts.append(block("limits", SECTION_TITLES["limits"], f'<div class="readme">{sec("limits")}</div>'))
    faq = "".join(f'<details class="faq"><summary>{esc(q["q"])}</summary><p>{rich(q["a"])}</p></details>' for q in case["faq"])
    jump.append(("faq", "Questions"))
    parts.append(block("faq", "Questions I expect", f'<div class="faqs">{faq}</div>'))
    made = "".join(f"<li>{rich(m['text'])}</li>" for m in p["made"])
    jump.append(("reproduce", "Run it"))
    parts.append(block("reproduce", SECTION_TITLES["reproduce"],
                       f'<div class="readme">{sec("reproduce")}</div><h3 class="sub-h">What is in the repository</h3><ul class="plain">{made}</ul>'))
    prev_p = C.PROJECTS[idx - 1] if idx > 0 else None
    next_p = C.PROJECTS[idx + 1] if idx < len(C.PROJECTS) - 1 else None
    pager = ""
    for q, d, cls in ((prev_p, "Previous project", "prev"), (next_p, "Next project", "next")):
        if q:
            pager += (f'<a class="pager-card {cls}" href="{case_url(q, root)}"><span class="pager-dir">{d}</span><span class="pager-title">{esc(q["title"])}</span>'
                      f'<span class="pager-sub">{esc(q["subtitle"])}</span></a>')
    parts.append(f'<section class="band wrap pager" aria-label="More projects">{pager}</section>')
    jump_html = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in jump)
    tags = "".join(f"<li>{esc(t)}</li>" for t in p["libs_display"] + p["topics"])
    head = f"""
    <div class="wrap case-head" id="top">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{root}">Home</a><span aria-hidden="true"> / </span><a href="{root}#projects">Projects</a><span aria-hidden="true"> / </span><span aria-current="page">{esc(p['title'])}</span></nav>
      <p class="eyebrow"><span class="num">{idx + 1:02d}</span> {esc(p['topic'])}</p>
      <h1>{esc(p['title'])}</h1>
      <p class="subtitle">{esc(p['subtitle'])}</p>
      <div class="actions">
        <a class="btn primary" href="{links['dashboard']}">{icon('chart')}<span>Live dashboard</span></a>
        <a class="btn" href="{links['memo']}">{icon('doc')}<span>Memo</span></a>
        <a class="btn" href="{links['repo']}">{icon('github')}<span>Code</span></a>
      </div>
      <ul class="tags" aria-label="Tools and topics">{tags}</ul>
      <nav class="jump" aria-label="On this page"><span>On this page:</span><ul>{jump_html}</ul></nav>
    </div>"""
    body = f'\n  <main id="main">{head}\n    {"".join(parts)}\n  </main>'
    url = f"{s['url']}projects/{p['id']}/"
    desc = f"{p['title']}: {p['subtitle']}. {plain(p['pitch'])}"
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": s["url"]},
        {"@type": "ListItem", "position": 2, "name": "Projects", "item": f"{s['url']}#projects"},
        {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]},
        {"@context": "https://schema.org", "@type": "CreativeWork", "name": p["title"], "author": {"@type": "Person", "name": s["name"]},
         "url": url, "codeRepository": links["repo"]}]
    return shell(root=root, title=f"{p['title']}: case study | {s['name']}", description=desc[:300], url=url, og=f"{s['url']}assets/og/{p['id']}.png",
                 body=body, ld=ld, scripts=["site.js", "charts.js"], nav_home=False)


# ---------------------------------------------------------------------------------------------------------------------------------
# The one-page summary (printed to PDF by tools/make_pdf.py)
# ---------------------------------------------------------------------------------------------------------------------------------
def render_summary() -> str:
    s = C.SITE
    rows = ""
    for i, p in enumerate(C.PROJECTS, start=1):
        links = project_links(p)
        rows += (f'<section class="proj"><div class="n">{i}</div><div><h2>{esc(p["title"])} <span>{esc(p["subtitle"])}</span></h2>'
                 f'<p>{rich(p["pitch"])}</p><p class="res"><b>Key result.</b> {rich(p["findings"][0]["text"])}</p>'
                 f'<p class="lk">{esc(links["dashboard"].replace("https://", ""))} <span>·</span> {esc(links["repo"].replace("https://", ""))}</p></div></section>')
    tools = " · ".join(esc(x) for x in C.SKILLS[0]["items"] + ["Power BI and DAX", "Plotly", "Git and GitHub", "pytest"])
    methods = " · ".join(esc(x) for x in C.SKILLS[3]["items"])
    how = "".join(f'<p class="sk"><b>{esc(h["title"])}.</b> {rich(h["text"])}</p>' for h in C.HOW)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(s['name'])}: portfolio summary</title><style>
@page {{ size: A4; margin: 13mm 14mm 11mm 14mm; }}
* {{ box-sizing: border-box; }}
body {{ font: 9.1pt/1.38 "Segoe UI", Arial, sans-serif; color: #0e1a29; margin: 0; }}
header {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.5px solid #1f63b8; padding-bottom: 7px; }}
h1 {{ font-size: 21pt; margin: 0; letter-spacing: -.01em; }} .role {{ color: #1859a8; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; font-size: 8pt; }}
.contact {{ text-align: right; font-size: 8.6pt; color: #3c4d61; line-height: 1.5; }}
.tag {{ font-size: 11pt; font-weight: 600; margin: 9px 0 2px; }} .intro {{ color: #3c4d61; margin: 0 0 6px; }}
h3 {{ font-size: 8.4pt; text-transform: uppercase; letter-spacing: .09em; color: #1859a8; margin: 9px 0 4px; }}
.proj {{ display: flex; gap: 9px; padding: 5px 0; border-top: 1px solid #d6dfeb; break-inside: avoid; }}
.n {{ flex: none; width: 21px; height: 21px; border-radius: 6px; background: #1f63b8; color: #fff; font-weight: 700; display: grid; place-items: center; font-size: 9pt; }}
.proj h2 {{ font-size: 10.4pt; margin: 0; }} .proj h2 span {{ font-weight: 400; color: #3c4d61; font-size: 8.8pt; }}
.proj p {{ margin: 1.5px 0; }} .res {{ color: #0e1a29; }} .lk {{ color: #1859a8; font-size: 8pt; }} .lk span {{ color: #8a97a6; }}
.sk {{ margin: 2px 0; }} .sk b {{ color: #0e1a29; }}
footer {{ margin-top: 7px; border-top: 1px solid #d6dfeb; padding-top: 5px; color: #3c4d61; font-size: 8pt; display: flex; justify-content: space-between; }}
</style></head><body>
<header><div><div class="role">{esc(s['role'])}</div><h1>{esc(s['name'])}</h1></div>
<div class="contact">{esc(s['email'])}<br>github.com/{GITHUB_USER}<br>{esc(s['url'].replace('https://', ''))}</div></header>
<p class="tag">{esc(s['tagline'])}</p><p class="intro">{esc(s['intro'])}</p>
<h3>Five projects, each with a live dashboard, a memo and tested code</h3>{rows}
<h3>Skills</h3><p class="sk"><b>Tools.</b> {tools}</p><p class="sk"><b>Methods.</b> {methods}</p>
<h3>How I work</h3>{how}
<footer><span>{esc(s['open_to'])}</span><span>Every result above is quoted from the project's own README. Updated {esc(s['updated'])}.</span></footer>
</body></html>"""


# ---------------------------------------------------------------------------------------------------------------------------------
PRETTY = {"numpy": "NumPy", "pandas": "pandas", "scipy": "SciPy", "statsmodels": "statsmodels", "scikit-learn": "scikit-learn",
          "lightgbm": "LightGBM", "plotly": "Plotly", "matplotlib": "Matplotlib", "shapely": "Shapely", "yfinance": "yfinance"}
HIDE_AS_TAG = {"matplotlib", "numpy"}                                 # shown in the skills list instead


def prepare() -> dict:
    for p in C.PROJECTS:
        p["libs_display"] = [PRETTY.get(x, x) for x in p["libs"] if x not in HIDE_AS_TAG]
    return manifest()


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def build_all() -> list[Path]:
    mf = prepare()
    out = [ROOT / "index.html"]
    write(out[0], render_home(mf["covers"]))
    for i, p in enumerate(C.PROJECTS):
        path = ROOT / "projects" / p["id"] / "index.html"
        write(path, render_case(i, mf))
        out.append(path)
    write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {C.SITE['url']}sitemap.xml\n")
    urls = [C.SITE["url"]] + [f"{C.SITE['url']}projects/{p['id']}/" for p in C.PROJECTS]
    write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write(ROOT / ".nojekyll", "")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="copy READMEs, result tables, figures and cover pictures from this PC first")
    args = ap.parse_args()
    if args.refresh:
        refresh()
    bad = failed_checks(load_sources())
    if bad:
        print("The build stopped: a claim on the page is not backed by the project's README.\n  " + "\n  ".join(bad))
        return 1
    pages = build_all()
    print(f"ok: {len(collect_checks())} claims checked against the projects' READMEs; wrote {len(pages)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
