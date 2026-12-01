#!/usr/bin/env python3
"""Fail if a local href/src/url() in the HTML/CSS points to a missing file, or an absolute path is used."""
import re, sys, pathlib
from urllib.parse import urlparse, unquote
root = pathlib.Path(__file__).resolve().parent.parent
bad = []
def check(src, ref):
    ref = ref.strip()
    if not ref or ref.startswith(("#", "data:", "mailto:", "tel:", "http:", "https:", "//")):
        return
    if ref.startswith("/"):
        bad.append(f"{src}: absolute path {ref}"); return
    p = unquote(urlparse(ref).path)
    if p and not (src.parent / p).exists():
        bad.append(f"{src}: missing {ref}")
for f in [*root.glob("*.html"), *root.glob("*.css")]:
    t = f.read_text(encoding="utf-8")
    refs = re.findall(r'(?:href|src)="([^"]*)"', t) if f.suffix == ".html" else []
    refs += re.findall(r'url\(\s*["\']?([^)"\']+)', t)
    for r in refs: check(f, r)
print("\n".join(bad) or "all local references OK")
sys.exit(1 if bad else 0)
