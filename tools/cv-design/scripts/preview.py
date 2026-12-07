#!/usr/bin/env python3
"""Build one recipe in one design and write pictures of it, so a design can be judged while it is being made.

  uv run -q --with pyyaml --with fonttools --with brotli --with playwright==1.65.2 \\
      python tools/cv-design/scripts/preview.py <design-key> [--recipe default] [--workspace bank] [--out /tmp/cv-preview]

What it does
  1. Copies the recipe into a scratch workspace with `design: <key>` and `designs: [<key>]`, so the page is written even
     when the design overflows (the normal build leaves an overflowing design out of the switcher).
  2. Builds it (HTML and PDF) with tools/cv-tailor/scripts/build_cv.py and prints the fit line: fits, or by how many
     pixels each page overflows.
  3. Writes, into --out:  page-1.png, page-2.png (the A4 sheets as on screen),  nophoto-1.png (page 1 with the Photo
     toggle off),  phone-top.png and phone.png (a 390 px wide screen: the top of the page, and all of it),  and the PDF.
  4. Prints the first lines `pdftotext` finds in the PDF, so you can check the reading order and that the name is text.

Open the PNGs (or show them to the person you are designing for) after every round of changes.
"""
import argparse, pathlib, shutil, subprocess, sys, tempfile

import yaml

TOOLS = pathlib.Path(__file__).resolve().parents[2]   # the repository's tools/ folder
BUILD = TOOLS / "cv-tailor" / "scripts" / "build_cv.py"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("key", help="the design's key, as registered by designs/<key>.py")
    ap.add_argument("--recipe", default="default", help="recipe name in <workspace>/recipes (default: default)")
    ap.add_argument("--workspace", default="bank")
    ap.add_argument("--out", default="/tmp/cv-preview")
    a = ap.parse_args()
    ws = pathlib.Path(a.workspace).resolve()
    recipe = yaml.safe_load((ws / "recipes" / f"{a.recipe}.yaml").read_text(encoding="utf-8"))
    recipe["design"], recipe["designs"] = a.key, [a.key]

    scratch = pathlib.Path(tempfile.mkdtemp(prefix="cv-preview-ws-"))
    (scratch / "recipes").mkdir()
    (scratch / "bank.yaml").symlink_to(ws / "bank.yaml")
    (scratch / "assets").symlink_to(ws / "assets")
    (scratch / "recipes" / f"{a.recipe}.yaml").write_text(yaml.safe_dump(recipe, sort_keys=False, allow_unicode=True), encoding="utf-8")
    out = pathlib.Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)

    done = subprocess.run([sys.executable, str(BUILD), "cv", str(scratch / "recipes" / f"{a.recipe}.yaml"), "--workspace", str(scratch),
                           "--out", str(out / "site"), "--designs", a.key, "--pdf"], capture_output=True, text=True)
    print(done.stdout.strip())
    if done.returncode not in (0, 2) or not (out / "site" / a.recipe / "index.html").exists():
        sys.exit(done.stderr.strip() or f"build failed ({done.returncode})")
    print("fit: " + ("fits" if done.returncode == 0 else "OVERFLOWS (see the pixels above; the pictures show what is clipped)"))

    from playwright.sync_api import sync_playwright
    page_html = (out / "site" / a.recipe / "index.html").as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(viewport={"width": 1100, "height": 1400})
        pg.goto(page_html)
        pg.wait_for_timeout(300)
        sheets = pg.query_selector_all("main.sheets:not([hidden]) .sheet")
        for n, s in enumerate(sheets, 1):
            s.screenshot(path=str(out / f"page-{n}.png"))
        pg.evaluate("document.body.className = document.body.className.replace(/\\bph-\\S+/g, '') + ' ph-none'")
        if sheets:
            sheets[0].screenshot(path=str(out / "nophoto-1.png"))
        phone = browser.new_page(viewport={"width": 390, "height": 900}, device_scale_factor=1.5)
        phone.goto(page_html)
        phone.wait_for_timeout(300)
        phone.screenshot(path=str(out / "phone.png"), full_page=True)
        phone.screenshot(path=str(out / "phone-top.png"), full_page=True, clip={"x": 0, "y": 0, "width": 390, "height": 1500})
        wide = phone.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
        browser.close()
    print("phone: " + ("scrolls sideways: a column is wider than the screen" if wide else "fits the width"))

    pdfs = sorted((out / "site" / a.recipe).glob("*/*.pdf"))
    if pdfs:
        shutil.copy(pdfs[0], out / "preview.pdf")
        if shutil.which("pdftotext"):
            text = subprocess.run(["pdftotext", "-l", "1", str(pdfs[0]), "-"], capture_output=True, text=True).stdout
            print("\nfirst lines of the PDF text:\n  " + "\n  ".join([l for l in text.splitlines() if l.strip()][:10]))
    shutil.rmtree(scratch, ignore_errors=True)
    print(f"\nwrote {', '.join(sorted(f.name for f in out.glob('*.png')))} and preview.pdf in {out}")

if __name__ == "__main__":
    main()
