#!/usr/bin/env python3
"""Scaffold a design of your own for the CV studio build tool.

  new_design.py <key> "<title>"  [--prefix xx] [--feel "calm, editorial"] [--root tools/cv-tailor]

Writes two files and nothing else, from the starter templates in tools/cv-design/assets/:
  <root>/designs/<key>.py     the design: register() plus a function that arranges the model's pieces into A4 sheets
  <root>/assets/<key>.css     its styles, every rule scoped under .d-<key>

The starter is a working two-column design (name and contact on top, profile, a row of figures, jobs on the left, a
side column on the right) with a colour block to replace, so the first build already shows a page. Build it with
tools/cv-design/scripts/preview.py <key>, then change it one decision at a time (see SKILL.md).

<key> is lowercase letters, digits and hyphens. --prefix is the short class prefix of the stylesheet (default: the
first two letters of the key, so "atelier" gives at-head, at-side ...).
"""
import argparse, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent / "assets"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("key")
    ap.add_argument("title")
    ap.add_argument("--prefix")
    ap.add_argument("--feel", default="(write the feel in a few words: for example calm, editorial, warm)")
    ap.add_argument("--root", default="tools/cv-tailor", help="the cv-tailor folder (default: tools/cv-tailor)")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z][a-z0-9-]*", a.key):
        sys.exit("key: lowercase letters, digits and hyphens, starting with a letter")
    prefix = a.prefix or re.sub(r"[^a-z]", "", a.key)[:2] or "dz"
    root = pathlib.Path(a.root)
    out = {root / "designs" / f"{a.key}.py": "starter.py.tmpl", root / "assets" / f"{a.key}.css": "starter.css.tmpl"}
    for target in out:
        if target.exists():
            sys.exit(f"{target} exists; pick another key or delete it")
    for target, tmpl in out.items():
        target.parent.mkdir(exist_ok=True)
        text = (HERE / tmpl).read_text(encoding="utf-8")
        text = text.replace("%TITLE%", a.title).replace("%KEY%", a.key).replace("%FEEL%", a.feel).replace("@@", prefix)
        target.write_text(text, encoding="utf-8")
        print(f"wrote {target}")
    print(f"next: uv run -q --with pyyaml --with fonttools --with brotli --with playwright==1.65.2 "
          f"python tools/cv-design/scripts/preview.py {a.key}")

if __name__ == "__main__":
    main()
