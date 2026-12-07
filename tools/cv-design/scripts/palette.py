#!/usr/bin/env python3
"""Find accent colours that work with a paper colour, and check their contrast.

  palette.py --paper "#f7f2e4"                  # cream or tan paper: ask two colour APIs, then make each suggestion text-safe
  palette.py --paper "#f7f2e4" --card "#fdfbf6" # also check the colours against a lighter card surface
  palette.py --paper "#f7f2e4" --accent "#8a4f7d"   # check one colour of your own and print the CSS variables for it

What it does
  1. Asks Colormind (colormind.io, models `default` and `ui`) for a five-colour palette built around the paper colour,
     and The Color API (thecolorapi.com) for colour schemes seeded by the paper colour.
  2. For each suggestion keeps its hue, then moves its lightness in OKLCH until the colour reads on the paper at the
     contrast you ask for (WCAG 2.x ratio, default 4.5 for text), and derives a soft tint for fills behind that text.
  3. Prints a table (hue, contrast on paper and card, the text-safe colour, the tint) and, for the colour you pick with
     --accent or --pick N, the CSS custom properties to paste into a design's stylesheet.

Both services are free and keyless; if one cannot be reached the script says so and continues with the other. It never
invents suggestions: with neither reachable, use --accent to check a colour you chose yourself.
"""
import argparse, json, math, sys, urllib.request

def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)

def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def _gam(c):
    c = max(0.0, min(1.0, c))
    return 255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)

def luminance(rgb):
    r, g, b = (_lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def rgb_to_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360

def _oklch_to_linear(L, C, H):
    A, B = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

def oklch_to_rgb(L, C, H):
    return tuple(_gam(c) for c in _oklch_to_linear(L, C, H))

def fit_chroma(L, C, H):
    """The colour at lightness L and hue H with as much of chroma C as sRGB can show."""
    while C > 0 and not all(-0.0005 <= c <= 1.0005 for c in _oklch_to_linear(L, C, H)):
        C -= 0.004
    return oklch_to_rgb(L, max(C, 0), H)

def text_safe(rgb, backgrounds, target):
    """Keep the hue and as much chroma as the gamut allows; darken until every background gives `target` contrast."""
    L, C, H = rgb_to_oklch(rgb)
    while L > 0.12:
        cand = fit_chroma(L, C, H)
        if all(contrast(cand, bg) >= target for bg in backgrounds):
            return cand
        L -= 0.005
    return fit_chroma(0.12, C, H)

def tint(rgb, paper):
    """A fill for chips and card headings: the colour's hue at the paper's lightness band, so text in the colour reads on it."""
    _, C, H = rgb_to_oklch(rgb)
    Lp = rgb_to_oklch(paper)[0]
    return fit_chroma(min(0.95, Lp - 0.025), min(C, 0.026), H)

def get_json(url, data=None, timeout=20):
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "cv-design-palette"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def suggestions(paper):
    out = []
    for model in ("default", "ui"):
        try:
            body = json.dumps({"model": model, "input": [list(paper), "N", "N", "N", "N"]}).encode()
            for rgb in get_json("http://colormind.io/api/", body)["result"]:
                out.append((f"colormind/{model}", tuple(rgb)))
        except Exception as e:
            print(f"colormind ({model}) not reachable: {e}", file=sys.stderr)
    seed = rgb_to_hex(paper).lstrip("#")
    for mode in ("analogic", "complement", "triad", "quad"):
        try:
            for c in get_json(f"https://www.thecolorapi.com/scheme?hex={seed}&mode={mode}&count=5&format=json")["colors"]:
                out.append((f"thecolorapi/{mode}", hex_to_rgb(c["hex"]["value"])))
        except Exception as e:
            print(f"thecolorapi ({mode}) not reachable: {e}", file=sys.stderr)
    return out

def hue_name(h):
    names = [(15, "red"), (45, "orange"), (75, "yellow"), (105, "lime"), (165, "green"), (200, "teal"), (250, "blue"),
             (285, "violet"), (332, "purple/plum"), (356, "rose/magenta"), (361, "red")]
    return next(n for lim, n in names if h < lim)

def css(accent, tint_rgb, paper, card, ink):
    return "\n".join([
        f"  --accent: {rgb_to_hex(accent)};      /* headings, rules, numbers: {contrast(accent, paper):.1f}:1 on the paper */",
        f"  --accent-soft: {rgb_to_hex(tint_rgb)};  /* fills behind accent text: {contrast(accent, tint_rgb):.1f}:1 */",
        f"  --paper: {rgb_to_hex(paper)};",
        f"  --card: {rgb_to_hex(card)};",
        f"  --ink: {rgb_to_hex(ink)};         /* body text: {contrast(ink, paper):.1f}:1 */",
    ])

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--paper", required=True, help="the page background, hex")
    ap.add_argument("--card", help="a lighter surface on the page (cards, boxes), hex; default: the paper")
    ap.add_argument("--accent", help="check this colour instead of asking the APIs")
    ap.add_argument("--min-contrast", type=float, default=4.5, help="WCAG ratio the accent must reach (4.5 text, 3 large text)")
    ap.add_argument("--pick", type=int, help="print the CSS variables for suggestion N of the table")
    a = ap.parse_args()
    paper = hex_to_rgb(a.paper)
    card = hex_to_rgb(a.card) if a.card else paper
    surfaces = [paper, card]
    paper_h = rgb_to_oklch(paper)[2]

    if a.accent:
        acc = hex_to_rgb(a.accent)
        L, C, H = rgb_to_oklch(acc)
        safe = text_safe(acc, surfaces, a.min_contrast)
        print(f"{a.accent}: hue {H:.0f} ({hue_name(H)}), contrast {contrast(acc, paper):.2f}:1 on the paper, {contrast(acc, card):.2f}:1 on the card")
        if rgb_to_hex(safe) != rgb_to_hex(acc):
            print(f"text-safe at {a.min_contrast}:1 → {rgb_to_hex(safe)}")
        ink = fit_chroma(0.24, min(C, 0.03), H)
        print(css(safe, tint(safe, paper), paper, card, ink))
        return

    rows, seen = [], set()
    for source, rgb in suggestions(paper):
        L, C, H = rgb_to_oklch(rgb)
        if C < 0.02 or abs(((H - paper_h + 180) % 360) - 180) < 12 and C < 0.06:   # greys and paper-coloured suggestions
            continue
        safe = text_safe(rgb, surfaces, a.min_contrast)
        key = rgb_to_hex(safe)
        if key in seen:
            continue
        seen.add(key)
        rows.append((source, rgb, safe, H))
    if not rows:
        sys.exit("No suggestions: neither service answered. Check a colour you chose with --accent.")
    print(f"paper {rgb_to_hex(paper)}" + (f", card {rgb_to_hex(card)}" if a.card else "") + f"; accents darkened to {a.min_contrast}:1 where needed\n")
    print(f"{'#':>2}  {'source':22s} {'api colour':10s} {'hue':>4}  {'family':12s} {'text-safe':10s} {'on paper':>8} {'on card':>7}  tint")
    for n, (source, rgb, safe, H) in enumerate(rows, 1):
        print(f"{n:>2}  {source:22s} {rgb_to_hex(rgb):10s} {H:4.0f}  {hue_name(H):12s} {rgb_to_hex(safe):10s} {contrast(safe, paper):7.1f}: {contrast(safe, card):6.1f}:  {rgb_to_hex(tint(safe, paper))}")
    if a.pick:
        source, rgb, safe, H = rows[a.pick - 1]
        print(f"\nsuggestion {a.pick} ({source}):")
        print(css(safe, tint(safe, paper), paper, card, fit_chroma(0.24, 0.03, H)))

if __name__ == "__main__":
    main()
