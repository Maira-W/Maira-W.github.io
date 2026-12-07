#!/usr/bin/env python3
"""Build the portfolio page (index.html) from content.py.

    python build.py            check every claim against sources/, then write index.html, robots.txt, sitemap.xml
    python build.py --refresh  first copy the five projects' READMEs, requirements and cover figures from this PC (needs Pillow)

Nothing about a project's results is typed into the page by hand: each statement in content.py carries "proof", exact text that
must occur in that project's own README (a copy is kept in sources/, so the check also runs on GitHub). A missing proof stops the build.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))          # so that `python -P build.py` finds content.py
import content as C  # noqa: E402

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "sources"
IMG = ROOT / "assets" / "img"
DESKTOP = Path(r"C:\Users\maira\OneDrive\Desktop")          # where the five projects live on this PC (used only by --refresh)
GITHUB_USER = "Maira-W"
COVER_WIDTH = 1100


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text)


# ---------------------------------------------------------------------------------------------------------------------------------
# Sources: copies of the projects' READMEs, so that every claim can be checked (also on GitHub, where the projects are not on disk)
# ---------------------------------------------------------------------------------------------------------------------------------
def load_sources() -> dict[str, dict[str, str]]:
    out = {}
    for path in sorted(SRC.glob("*.README.md")):
        repo = path.name[: -len(".README.md")]
        req = SRC / f"{repo}.requirements.txt"
        out[repo] = {"readme": norm(path.read_text(encoding="utf-8")), "requirements": req.read_text(encoding="utf-8") if req.exists() else ""}
    return out


def collect_checks() -> list[tuple[str, str, str]]:
    """Every (where in content.py, repo, text that must occur in that repo's README)."""
    checks = []
    for f in C.FACTS:
        checks += [(f"fact '{f['label']}'", repo, text) for repo, text in f["proof"]]
    for p in C.PROJECTS:
        r = p["repo"]
        checks += [(f"{p['id']}: pitch", r, t) for t in p["pitch_proof"]]
        for kind in ("findings", "how", "made"):
            for i, item in enumerate(p[kind]):
                checks += [(f"{p['id']}: {kind}[{i}]", r, t) for t in item["proof"]]
        checks += [(f"{p['id']}: limit", r, t) for t in p["limit"]["proof"]]
    for h in C.HOW:
        checks += [(f"how-I-work '{h['title']}'", repo, text) for repo, text in h["proof"]]
    for g in C.SKILLS:
        checks += [(f"skills '{g['group']}'", repo, text) for repo, text in g["proof"]]
    return checks


def failed_checks(sources: dict) -> list[str]:
    bad = []
    for where, repo, text in collect_checks():
        if repo not in sources:
            bad.append(f"{where}: no source copy for '{repo}'")
        elif norm(text) not in sources[repo]["readme"]:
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


def refresh() -> None:
    """Copy the READMEs, requirements and cover figures from this PC."""
    from PIL import Image

    SRC.mkdir(exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    manifest: dict = {"projects": {}, "covers": {}}
    for p in C.PROJECTS:
        repo_dir = DESKTOP / p["repo"]
        readme = (repo_dir / "README.md").read_bytes()
        (SRC / f"{p['repo']}.README.md").write_bytes(readme)
        (SRC / f"{p['repo']}.requirements.txt").write_bytes((repo_dir / "requirements.txt").read_bytes())
        sha = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        manifest["projects"][p["repo"]] = {"commit": sha, "readme_sha256": hashlib.sha256(readme.replace(b"\r\n", b"\n")).hexdigest()}
        fig = repo_dir / "docs" / "figures" / p["cover"]["figure"]
        im = Image.open(fig).convert("RGB")
        if im.width > COVER_WIDTH:
            im = im.resize((COVER_WIDTH, round(im.height * COVER_WIDTH / im.width)), Image.LANCZOS)
        out = IMG / f"{p['id']}.webp"
        im.save(out, "WEBP", quality=84, method=6)
        manifest["covers"][p["id"]] = {"figure": f"{p['repo']}/docs/figures/{p['cover']['figure']}", "width": im.width, "height": im.height,
                                       "source_sha256": hashlib.sha256(fig.read_bytes()).hexdigest()}
    (SRC / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"refreshed {len(C.PROJECTS)} projects")


# ---------------------------------------------------------------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------------------------------------------------------------
def esc(text: str) -> str:
    return html.escape(text, quote=True)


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
    "sun": '<circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
}


def icon(name: str, size: int = 18) -> str:
    fill = ' fill="currentColor"' if name == "github" else ""
    return f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24"{fill} aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


def project_links(p: dict) -> dict[str, str]:
    base = f"https://github.com/{GITHUB_USER}/{p['repo']}"
    return {"dashboard": f"https://{GITHUB_USER.lower()}.github.io/{p['repo']}/", "repo": base,
            "memo": f"{base}/blob/main/docs/recommendation_memo.md"}


def render_project(i: int, p: dict, covers: dict) -> str:
    links = project_links(p)
    cv = covers[p["id"]]
    findings = "".join(f"<li>{rich(f['text'])}</li>" for f in p["findings"])
    how = "".join(f"<li>{rich(h['text'])}</li>" for h in p["how"])
    made = "".join(f"<li>{rich(m['text'])}</li>" for m in p["made"])
    tags = "".join(f"<li>{esc(t)}</li>" for t in p["libs_display"] + p["topics"])
    return f"""
      <article class="project" id="{p['id']}" aria-labelledby="{p['id']}-title">
        <figure class="project-media">
          <a href="{links['dashboard']}" class="media-link" aria-label="Open the {esc(p['title'])} dashboard">
            <img src="assets/img/{p['id']}.webp" width="{cv['width']}" height="{cv['height']}" alt="{esc(p['cover']['alt'])}" loading="lazy" decoding="async">
          </a>
          <figcaption>{esc(p['cover']['caption'])}</figcaption>
        </figure>
        <div class="project-body">
          <p class="eyebrow"><span class="num">{i:02d}</span> {esc(p['topic'])}</p>
          <h3 id="{p['id']}-title">{esc(p['title'])}</h3>
          <p class="subtitle">{esc(p['subtitle'])}</p>
          <p class="pitch">{rich(p['pitch'])}</p>
          <h4 class="mini">What I found</h4>
          <ul class="findings">{findings}</ul>
          <p class="limit"><strong>Honest limit.</strong> {rich(p['limit']['text'])}</p>
          <ul class="tags" aria-label="Tools and topics">{tags}</ul>
          <div class="actions">
            <a class="btn primary" href="{links['dashboard']}">{icon('chart')}<span>Live dashboard</span></a>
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


def render(covers: dict) -> str:
    s = C.SITE
    nav = [("projects", "Projects"), ("how", "How I work"), ("skills", "Skills"), ("about", "About")]
    facts = "".join(f'<li><span class="fact-n">{esc(f["number"])}</span><span class="fact-l">{esc(f["label"])}</span></li>' for f in C.FACTS)
    projects = "".join(render_project(i, p, covers) for i, p in enumerate(C.PROJECTS, start=1))
    how = "".join(f'<li class="card"><h3>{esc(h["title"])}</h3><p>{rich(h["text"])}</p></li>' for h in C.HOW)
    skills = "".join(
        f'<div class="skill-group"><h3>{esc(g["group"])}</h3><ul class="chips">' + "".join(f"<li>{esc(x)}</li>" for x in g["items"]) + "</ul></div>"
        for g in C.SKILLS)
    about = "".join(f"<p>{rich(t)}</p>" for t in C.ABOUT)
    mail = f'<a class="btn primary" href="mailto:{esc(s["email"])}">{icon("mail")}<span>{esc(s["email"])}</span></a>' if s["email"] else ""
    linkedin = f'<a class="btn" href="{esc(s["linkedin"])}">{icon("link")}<span>LinkedIn</span></a>' if s["linkedin"] else ""
    ld = {"@context": "https://schema.org", "@type": "Person", "name": s["name"], "jobTitle": s["role"], "url": s["url"],
          "sameAs": [s["github"]] + ([s["linkedin"]] if s["linkedin"] else [])}
    favicon = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' "
               "fill='%231f63b8'/%3E%3Ctext x='32' y='45' font-family='Segoe UI,Arial,sans-serif' font-size='38' font-weight='700' "
               "text-anchor='middle' fill='white'%3EM%3C/text%3E%3C/svg%3E")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(s['title'])}</title>
  <meta name="description" content="{esc(s['description'])}">
  <meta name="theme-color" content="#1f63b8">
  <link rel="canonical" href="{esc(s['url'])}">
  <link rel="icon" href="{favicon}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(s['title'])}">
  <meta property="og:description" content="{esc(s['description'])}">
  <meta property="og:url" content="{esc(s['url'])}">
  <meta property="og:image" content="{esc(s['url'])}assets/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <script>try {{ var t = localStorage.getItem("theme"); if (t === "light" || t === "dark") document.documentElement.dataset.theme = t; }} catch (e) {{}}</script>
  <link rel="stylesheet" href="assets/css/style.css">
  <script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body>
  <a class="skip" href="#main">Skip to the content</a>
  <header class="site-header">
    <div class="wrap bar">
      <a class="brand" href="#top" aria-label="{esc(s['name'])}, back to the top"><span class="mark" aria-hidden="true">M</span><span>{esc(s['name'])}</span></a>
      <nav aria-label="Main">
        {''.join(f'<a href="#{i}">{esc(t)}</a>' for i, t in nav)}
        <a class="btn small primary" href="#contact">Contact</a>
      </nav>
      <button class="theme" type="button" aria-label="Switch between light and dark colours">
        <span class="when-light">{icon('moon', 20)}</span><span class="when-dark">{icon('sun', 20)}</span>
      </button>
    </div>
  </header>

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
        <p class="open">{esc(s['open_to'])}</p>
      </div>
      <ul class="facts" aria-label="The portfolio at a glance">{facts}</ul>
    </section>

    <section class="band wrap" id="projects" aria-labelledby="projects-h">
      <h2 id="projects-h">Five projects, each starting from a question people really ask</h2>
      <p class="section-lead">Public data in, something a decision-maker can use out: a dashboard to explore, a memo to read, and code anyone can rerun.
      Every result quoted below is taken from the project's own README; this page's build stops if one stops matching.</p>
      <div class="projects">{projects}
      </div>
    </section>

    <section class="band wrap" id="how" aria-labelledby="how-h">
      <h2 id="how-h">How I work</h2>
      <ul class="cards">{how}</ul>
    </section>

    <section class="band wrap" id="skills" aria-labelledby="skills-h">
      <h2 id="skills-h">Skills I have used in these projects</h2>
      <div class="skills">{skills}</div>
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
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>© 2026 {esc(s['name'])}. Updated {esc(s['updated'])}. <a href="https://github.com/{GITHUB_USER}/{GITHUB_USER}.github.io">Source of this page</a></p>
      <p><a href="#top">Back to the top</a></p>
    </div>
  </footer>
  <script src="assets/js/site.js" defer></script>
</body>
</html>
"""


def prepare() -> dict:
    for p in C.PROJECTS:
        p["libs_display"] = [PRETTY.get(x, x) for x in p["libs"] if x not in HIDE_AS_TAG]
    manifest = json.loads((SRC / "MANIFEST.json").read_text(encoding="utf-8"))
    return manifest["covers"]


PRETTY = {"numpy": "NumPy", "pandas": "pandas", "scipy": "SciPy", "statsmodels": "statsmodels", "scikit-learn": "scikit-learn",
          "lightgbm": "LightGBM", "plotly": "Plotly", "matplotlib": "Matplotlib", "shapely": "Shapely", "yfinance": "yfinance"}
HIDE_AS_TAG = {"matplotlib", "numpy"}                                 # shown in the skills list instead


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="copy READMEs, requirements and cover figures from this PC first")
    args = ap.parse_args()
    if args.refresh:
        refresh()
    sources = load_sources()
    bad = failed_checks(sources)
    if bad:
        print("The build stopped: a claim on the page is not backed by the project's README.\n  " + "\n  ".join(bad))
        return 1
    covers = prepare()
    (ROOT / "index.html").write_text(render(covers), encoding="utf-8", newline="\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {C.SITE['url']}sitemap.xml\n", encoding="utf-8", newline="\n")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      f"  <url><loc>{C.SITE['url']}</loc></url>\n</urlset>\n", encoding="utf-8", newline="\n")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"ok: {len(collect_checks())} claims checked against the projects' READMEs; wrote index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
