#!/usr/bin/env python3
"""Convert public/case-studies/*.html into content fragments for the Next.js app router.

Run from the project root:   python3 scripts/migrate-case-studies.py
It is safe to re-run. It (re)generates files under src/content/case-studies and
src/app/case-studies/case-study.css, and rewrites old /case-studies/*.html links in src/**/*.ts(x)
to the clean URLs. It never deletes anything.

Outputs
  src/content/case-studies/<slug>.html   body fragment (inner of <main class="wrap">)
  src/content/case-studies/manifest.json slug, title, description for each page
  src/app/case-studies/case-study.css    the old stylesheets, scoped under .cs so they
                                         cannot leak into the rest of the site
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "public" / "case-studies"
OUT = ROOT / "src" / "content" / "case-studies"
CSS_OUT = ROOT / "src" / "app" / "case-studies" / "case-study.css"
AVATAR_OLD, AVATAR_NEW = "/images/profile-hero-blazer.jpg", "/images/avatar-96.jpg"

# (page slug or "*", old text, new text). Reported if not found, so edits never fail silently.
CONTENT_FIXES = [
    ("centralized-security-assessment",
     "Metrics reflect the reported assessment period, not a continuously updated dashboard.",
     "Metrics reflect project status as reported during the engagement period. A successful scan is not the same as remediated or cleared findings."),
]

def scope_css(css: str) -> str:
    """Prefix every selector with .cs so the rules only apply inside the case-study wrapper."""
    out, i = [], 0
    def block(text):
        res, pos = [], 0
        while pos < len(text):
            m = re.compile(r"\s*([^{}]+)\{").match(text, pos)
            if not m:
                break
            sel = m.group(1).strip()
            depth, j = 1, m.end()
            while depth:
                depth += {"{": 1, "}": -1}.get(text[j], 0); j += 1
            body = text[m.end():j - 1]
            if sel.startswith("@media"):
                res.append(f"{sel}{{{block(body)}}}")
            else:
                sels = []
                # Commas inside :is(...) are not selector separators.
                for s in re.split(r",(?![^()]*\))", sel):
                    s = s.strip()
                    if s.startswith('[data-theme='):
                        theme, rest = s.split(" ", 1)
                        s = f"{theme} .cs {rest}"
                    else:
                        s = ".cs" if s == "body" else ".cs *" if s == "*" else f".cs {s}"
                    sels.append(s)
                res.append(f"{','.join(sels)}{{{body.strip()}}}")
            pos = j
        return "\n".join(res)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return block(css)

def main():
    if not SRC.is_dir():
        sys.exit(f"missing {SRC}")
    OUT.mkdir(parents=True, exist_ok=True)
    manifest, problems = [], []
    for f in sorted(SRC.glob("*.html")):
        html = f.read_text(encoding="utf-8")
        slug = f.stem
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
        desc = re.search(r'<meta name="description" content="(.*?)"', html, re.S).group(1).strip()
        main_m = re.search(r'<main class="wrap">(.*)</main>', html, re.S)
        if not main_m:
            problems.append(f"{f.name}: no <main class=\"wrap\">"); continue
        frag = main_m.group(1).strip()
        frag = frag.replace("/case-studies/index.html", "/case-studies")
        frag = re.sub(r"/case-studies/([a-z0-9-]+)\.html", r"/case-studies/\1", frag)
        frag = frag.replace(AVATAR_OLD, AVATAR_NEW)
        for page, old, new in CONTENT_FIXES:
            if page in ("*", slug):
                if old in frag: frag = frag.replace(old, new)
                elif new in frag: pass
                else: problems.append(f"{f.name}: content fix not found: {old[:60]}...")
        (OUT / f"{slug}.html").write_text(frag + "\n", encoding="utf-8")
        manifest.append({"slug": slug, "title": title, "description": desc})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    css = "\n".join(scope_css(p.read_text(encoding="utf-8")) for p in
                    [SRC / "project-case-study.css", SRC / "architecture-diagram.css"] if p.exists())
    css = ".cs{min-height:100vh}\n" + css
    CSS_OUT.parent.mkdir(parents=True, exist_ok=True)
    CSS_OUT.write_text(css + "\n", encoding="utf-8")
    changed = []
    for ext in ("*.tsx", "*.ts"):
        for src_file in (ROOT / "src").rglob(ext):
            t = src_file.read_text(encoding="utf-8")
            n = t.replace("/case-studies/index.html", "/case-studies")
            n = re.sub(r"/case-studies/([a-z0-9-]+)\.html", r"/case-studies/\1", n)
            if n != t:
                src_file.write_text(n, encoding="utf-8"); changed.append(str(src_file.relative_to(ROOT)))
    if changed: print("rewrote case-study links in:", ", ".join(sorted(changed)))
    print(f"wrote {len(manifest)} fragments, manifest.json and scoped CSS ({len(css)} bytes)")
    for p in problems: print("WARNING:", p)

main()
