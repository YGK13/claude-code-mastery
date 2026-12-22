"""Fail on a broken relative link in the lessons: python -I scripts/check_links.py"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "site", "src", "content", "docs")
bad = []
for path in glob.glob(os.path.join(ROOT, "**", "*.md*"), recursive=True):
    if "node_modules" in path:
        continue
    with open(path, encoding="utf-8") as f:
        text = re.sub(r"(?ms)^```.*?^```", "", f.read())  # links inside code samples are examples
    on_site = path.startswith(DOCS)
    for url in re.findall(r"\]\(([^)\s]+)\)|^\s*(?:link|href):\s*(\S+)|href=\"([^\"]+)\"", text, re.M):
        url = next(u for u in url if u).split("#")[0]
        if not url or url.startswith(("http:", "https:", "mailto:")):
            continue
        if on_site:
            # A site page is served at /section/name/, so only site-absolute links resolve.
            slug = os.path.join(DOCS, url.strip("/"))
            ok = url.startswith("/") and any(os.path.exists(slug + e) for e in (".md", ".mdx", "/index.md"))
        else:
            ok = os.path.exists(os.path.join(os.path.dirname(path), url))
        if not ok:
            bad.append(f"{os.path.relpath(path, ROOT)}: {url}")
print("\n".join(bad) or "links ok")
sys.exit(1 if bad else 0)
