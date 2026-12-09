#!/usr/bin/env python3
"""Assemble CV versions from an achievement bank.

Workspace layout (default: current directory):
  bank.yaml                 achievements, profiles, headlines, labels, skills, gaps
  recipes/<name>.yaml       one recipe per CV version
  assets/fonts/*.woff2      optional: Literata.woff2, Literata_Bold.woff2, Literata_Display.woff2
  assets/avatar.jpg         optional photo
  assets/icons/*.svg        optional contact icon overrides

Output (default: <workspace>/out, or --out DIR). One folder per version; every PDF carries the same file name,
so the folder says which version and design it is:
  index.html                               the versions, how each design fits, and their PDFs
  achievement-bank/index.html              the bank as a browsable table
  <recipe>/index.html                      one version in every design that fits, with a design switcher
  <recipe>/<design>/<First>-<Last>-CV.pdf  design is blueprint, cards, newspaper, scrapbook, tall-name, plain or one of your own

Commands:
  build_cv.py cv recipes/default.yaml [--pdf] [--pdf-all] [--designs blueprint,plain]
                                                 build one version
  build_cv.py all [--pdf] [--pdf-all]            build every recipe, the bank page and the index
  build_cv.py serve [--port 8765]                build everything with PDFs, serve the output folder, and rebuild when
                                                 the bank, a recipe, an asset or this tool changes; open pages reload
  build_cv.py bank                               render the bank page only
  build_cv.py rank --jd job.md [--top 25]        score bank entries against a job description
  build_cv.py order [recipes/default.yaml]       each role's bullets in the order the build prints them, with their
                                                 ratings (one recipe, or all of them)
  build_cv.py lint                               check the bank for unknown ids, missing fields, untagged entries

Designs: blueprint (framed grid with a numbers band), cards (index cards and number tiles), news-a (newspaper
broadsheet), scrapbook (taped polaroid, lettered name), tn-b (tall name with a figures panel), plain (single column for
application portals), and any design of your own: two files in designs/ and assets/ (tools/cv-design/SKILL.md).
The page break is chosen per design.

Requires PyYAML. Fit-checking and PDF export use Playwright (pip install playwright && playwright install chromium);
without it the HTML is still built and the check is skipped.
"""
import argparse, base64, html, http.server, json, math, os, pathlib, re, shutil, sys, threading, time, traceback

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install pyyaml")

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
CSS_PATH = SKILL_DIR / "assets" / "cv.css"
GENERATOR = "cv-tailor recipe: "  # marks a page as built by this tool; only folders that carry it are ever pruned
FIGURE_STYLES = ("charts", "live", "plain")

# ---------- helpers ----------

def esc(s):
    return html.escape(str(s), quote=True)

def md(s):
    """Escape, then turn **x** into <strong>x</strong>."""
    s = esc(s or "")
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)

def plain(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", s or "")

def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()

def load_yaml(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)

class Bank:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.d = load_yaml(self.path)
        self.ach = {a["id"]: a for a in self.d.get("achievements", [])}

    def text(self, aid, voice):
        a = self.ach.get(aid)
        if a is None:
            raise KeyError(f"unknown achievement id: {aid}")
        if voice == "aod":
            return a.get("aod")
        return a.get(voice) or a.get("i")

# ---------- icons ----------

GENERIC_ICONS = {
    "pin": '<path d="M12 21s-6.5-5.7-6.5-11.2a6.5 6.5 0 0 1 13 0C18.5 15.3 12 21 12 21z"/><circle cx="12" cy="9.8" r="2.3"/>',
    "phone": '<path d="M6.2 3.5h2.9l1.5 4.1-2.1 1.4a11.5 11.5 0 0 0 6.5 6.5l1.4-2.1 4.1 1.5v2.9a2 2 0 0 1-2.1 2A16.5 16.5 0 0 1 4.2 5.6a2 2 0 0 1 2-2.1z"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.8 7 12 13l8.2-6"/>',
    "linkedin": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8.8" cy="10.6" r="2.1"/><path d="M5.6 16c.6-1.5 1.8-2.3 3.2-2.3s2.6.8 3.2 2.3M14.5 10h4M14.5 13.5h3"/>',
    "github": '<path d="M8.5 7.5 4 12l4.5 4.5M15.5 7.5 20 12l-4.5 4.5M13.3 5.5l-2.6 13"/>',
    "whatsapp": '<path d="M4 5h16v12H9l-5 4z"/><path d="M8 11h.01m4 0h.01m4 0h.01"/>',
    "instagram": '<rect x="3" y="6" width="18" height="13" rx="2"/><circle cx="12" cy="12.5" r="3.3"/>',
}

def icon(name, ws):
    """User-supplied assets/icons/<name>.svg wins; otherwise the generic glyph."""
    custom = ws / "assets" / "icons" / f"{name}.svg"
    if custom.exists():
        svg = custom.read_text(encoding="utf-8")
        svg = re.sub(r"<\?xml.*?\?>|<!--.*?-->", "", svg, flags=re.S).strip()
        # An id (a gradient, a clip path) gets the icon's name here and the design's in main_block(): a page holds one
        # copy of the icon per design, and a copy pointing at a gradient inside a hidden design is not painted.
        svg = re.sub(r'(?<![\w-])id="([^"]+)"', rf'id="ic-{name}-\1"', svg)
        svg = re.sub(r"url\(#([^)]+)\)", rf"url(#ic-{name}-\1)", svg)
        return re.sub(r"<svg\b", '<svg class="ic-custom" aria-hidden="true" focusable="false"', svg, count=1)
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{GENERIC_ICONS[name]}</svg>'

# ---------- CV rendering ----------
#
# A CV is built in two steps:
#   1. build_model() turns bank + recipe into finished pieces of HTML (masthead parts, roles, skills ...)
#   2. a design function arranges those pieces into A4 sheets.
# Designs: blueprint, cards, news-a (newspaper broadsheet), plain (single column, ATS-safe), and the modules in designs/.
# Every requested design is fit-checked; the page break is chosen per design; the output HTML
# carries all designs that fit, with a switcher in the toolbar.

DESIGN_TITLES = {
    "plain": "Plain (ATS-safe)",
}
NAME_ANGLE = -12          # degrees; the whole name climbs
HAND_DESIGNS = ("blueprint",)  # designs that letter the name by hand with a name font from the bank: the toolbar offers the font menu for them

# ---------- hand-lettered name ----------

NAME_TILT = [-4, 3, -2, 5, -3, 2, -5, 4, -1, 3, -2, 4]
NAME_LIFT = [0.03, -0.05, 0.02, -0.03, 0.05, -0.02, 0.04, -0.06, 0.01, -0.03, 0.04, -0.02]

def name_svg(font_path, lines, angle=NAME_ANGLE, line_gap=0.92, indent=0.18, jitter=1.0, attrs="", thin=0,
             colors=None, par="xMinYMid meet"):
    """Draw text lines as SVG paths: whole block tilted up by `angle` degrees, each glyph nudged and turned
    a little. Returns (svg_markup, aspect). No text in the output, so PDF extraction is unaffected."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(font_path)
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm; hmtx = f["hmtx"]
    asc = f["hhea"].ascent
    paths, pts = [], []
    k = 0
    for li, text in enumerate(lines):
        x = indent * upm * li
        base = li * line_gap * upm + asc
        for ch in text:
            g = cmap.get(ord(ch))
            if g is None:
                continue
            adv = hmtx[g][0]
            bp = BoundsPen(gs); gs[g].draw(bp)
            if bp.bounds and ch != " ":
                x0, y0, x1, y1 = bp.bounds
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                t = math.radians(NAME_TILT[k % len(NAME_TILT)] * jitter)
                dy = NAME_LIFT[k % len(NAME_LIFT)] * upm * jitter
                # glyph space (y up) -> rotate about centre -> flip y -> place at (x, base + dy)
                c, s = math.cos(t), math.sin(t)
                # affine: [a b c d e f] maps (gx, gy) -> (a*gx + c*gy + e, b*gx + d*gy + f)
                a, b_, c_, d = c, -s, s, c          # rotation in glyph space then y flip below
                # translate glyph centre to origin, rotate, back, then flip y and move to baseline
                e0 = cx - (c * cx - s * cy)
                f0 = cy - (s * cx + c * cy)
                # rotation R = [[c, -s],[s, c]] applied in y-up space; then flip: (X, Y) -> (x + X, base + dy - Y)
                A, B, C, D = c, -s, -s, -c
                E = x + e0
                F = base + dy - f0
                pen = SVGPathPen(gs)
                gs[g].draw(TransformPen(pen, (A, B, C, D, E, F)))
                paths.append(pen.getCommands())
                for gx, gy in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
                    pts.append((A * gx + C * gy + E, B * gx + D * gy + F))
            x += adv
            k += 1
    th = math.radians(angle)
    ca, sa = math.cos(th), math.sin(th)
    rp = [(ca * px - sa * py, sa * px + ca * py) for px, py in pts]
    xs, ys = [p[0] for p in rp], [p[1] for p in rp]
    pad = 0.04 * upm
    vx, vy, vw, vh = min(xs) - pad, min(ys) - pad, max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad
    d = " ".join(re.sub(r"(\d+\.\d)\d+", r"\1", p) for p in paths)
    # thin > 0 shaves the outline (a background-coloured stroke over the fill) for a lighter weight
    thin_style = f' style="stroke: var(--name-ghost, var(--color-paper)); stroke-width: {thin}; stroke-linejoin: round"' if thin else ""
    if colors:  # one path per glyph, colours cycling (playful multicolour lettering)
        short = [re.sub(r"(\d+\.\d)\d+", r"\1", g) for g in paths]
        body = "".join(f'<path style="fill: {colors[i % len(colors)]}" d="{g}"/>' for i, g in enumerate(short))
        inner = f'<g transform="rotate({angle})">{body}</g>'
    else:
        inner = f'<path fill="currentColor"{thin_style} transform="rotate({angle})" d="{d}"/>'
    svg = (f'<svg {attrs} viewBox="{vx:.0f} {vy:.0f} {vw:.0f} {vh:.0f}" aria-hidden="true" focusable="false" '
           f'preserveAspectRatio="{par}">{inner}</svg>')
    return svg, vw / vh

def name_fonts(bank, ws):
    """Fonts available for the hand-lettered name: bank.yaml → name_fonts, files in assets/fonts/name/."""
    out = {}
    for fid, spec in (bank.d.get("name_fonts") or {}).items():
        f = ws / "assets" / "fonts" / "name" / spec["file"]
        if f.exists():
            out[fid] = {"label": spec.get("label", fid), "path": f, "thin": spec.get("thin", 0)}
    return out

def name_svgs(fonts, name):
    """One rendering per font: the name on two staggered lines, drawn as outlines (blueprint)."""
    try:
        import fontTools  # noqa: F401
    except ImportError:
        return {}
    out = {}
    for fid, f in fonts.items():
        attrs = f'data-font="{fid}" aria-hidden="true" focusable="false"'
        out[fid] = name_svg(f["path"], name.split(" ", 1), attrs=attrs, thin=f["thin"])[0]
    return out

def render_items(bank, ids, voice):
    lis = "".join(f"<li>{md(bank.text(i, voice))}</li>" for i in ids)
    return f"<ul>{lis}</ul>"

def aod_rows(bank, ids):
    rows = []
    for i in ids:
        a = bank.text(i, "aod")
        if not a:
            a = {"achievement": plain(bank.text(i, "i")), "outcome": "", "drivers": ""}
        rows.append('<div role="row">'
                    f'<span role="cell" class="a">{md(a["achievement"])}</span>'
                    f'<span role="cell" class="o">{md(a["outcome"])}</span>'
                    f'<span role="cell" class="d">{md(a["drivers"])}</span></div>')
    return rows

def aod_wrap(rows, labels):
    head = '<div class="aod-h" role="row">' + "".join(f'<span role="columnheader">{esc(l)}</span>' for l in labels) + "</div>"
    return f'<div class="aod" role="table">{head}{"".join(rows)}</div>'

def render_aod(bank, ids, labels):
    return aod_wrap(aod_rows(bank, ids), labels)

def by_rating(bank, ids, opening=3, close=True):
    """Bullets in print order by their bank `rating`: the `opening` strongest first, the strongest of the rest last
    (`close`), the others between, strongest first. Up to four bullets simply run strongest first. Equal ratings keep
    the recipe's order. An entry with `after: <id>` prints right after that entry when both are listed, and the two
    move as one; such a pair never closes, so the last bullet is always a point that stands on its own."""
    def rating(i):
        return bank.ach[i].get("rating", 0)
    listed = set(ids)
    follows = {i: bank.ach[i]["after"] for i in ids if bank.ach[i].get("after") in listed}
    units = sorted(([i] + [j for j in ids if follows.get(j) == i] for i in ids if i not in follows), key=lambda u: -rating(u[0]))
    head = []
    while units and sum(map(len, head)) < opening:
        head.append(units.pop(0))
    if close and len(units) > 1:
        last = next((u for u in units if len(u) == 1), None)
        if last:
            units.remove(last)
            units.append(last)
    return [i for u in head + units for i in u]


def ordered_groups(bank, spec):
    """A role's bullets as the build prints them: [(group or None, ids)]. A flat role opens with its three strongest
    points and closes with the fourth. Groups keep the recipe's order and their bullets: the first opens with its three
    strongest, a middle one runs strongest first, the last closes on its strongest (after leading with its best when it
    has three or more)."""
    groups = spec.get("groups")
    if not groups:
        return [(None, by_rating(bank, spec.get("items", [])))]
    out = []
    for n, g in enumerate(groups):
        first, last = n == 0, n == len(groups) - 1
        if first:
            ids = by_rating(bank, g["items"], 3, last)
        elif last:
            ids = by_rating(bank, g["items"], 1 if len(g["items"]) >= 3 else 0, True)
        else:
            ids = by_rating(bank, g["items"], len(g["items"]), False)
        out.append((g, ids))
    return out

def role_parts(bank, spec, recipe):
    role = bank.d["roles"][spec["id"]]
    voice = spec.get("voice", recipe.get("voice", "i"))
    ckey = "context_consulting" if voice == "consulting" and role.get("context_consulting") else "context"
    context = role.get(ckey) or ""
    note = f' {esc(role["note"])}' if role.get("note") else ""
    head = f'<div class="head"><h3>{esc(role["company"])}</h3><p class="pos">{note}, {esc(role["title"])}</p></div>'
    # the scope reads as a subtitle under the job title, before the company description;
    # a recipe picks another of the role's scope lines with `scope: <key>`, which prints `scope_<key>`
    scope = "" if spec.get("hide_scope") else role.get(f'scope_{spec["scope"]}' if spec.get("scope") else "scope") or ""
    ctx = f'<p class="scope">{esc(scope)}</p>' if scope else ""
    ctx += f'<p class="context">{esc(context)}</p>' if context and not spec.get("hide_context") else ""
    labels = recipe.get("aod_labels", ["Achievement", "Outcome", "Drivers"])
    # `chunks` are the pieces a role may be split between pages: bullets (flat) or whole groups.
    structure = spec.get("structure", "flat")
    chunks, kind = [], "block"
    if structure == "groups":
        for g, ids in ordered_groups(bank, spec):
            inner = render_aod(bank, ids, labels) if g.get("aod") else render_items(bank, ids, voice)
            chunks.append(f'<p class="group">{esc(g["label"])}</p>{inner}')
    elif structure == "aod":
        kind = "aod"
        chunks = aod_rows(bank, by_rating(bank, spec["items"]))
    elif spec.get("items"):
        kind = "li"
        chunks = [f"<li>{md(bank.text(i, voice))}</li>" for i in by_rating(bank, spec["items"])]
    d1 = role["dates"][1]
    return {"id": spec["id"], "company": esc(role["company"]), "head": head, "ctx": ctx,
            "body": _join(chunks, kind, labels), "chunks": chunks, "kind": kind, "labels": labels,
            "d0": esc(role["dates"][0]), "d1": esc(d1),
            # raw pieces for layouts that arrange the role heading themselves
            "title": esc(role["title"]), "note": esc(role.get("note") or ""),
            "context_txt": esc(context) if not spec.get("hide_context") else "",
            "scope_txt": esc(scope),
            "span": esc(f'{role["dates"][0]} – {d1[3:] if d1.startswith("to ") else d1}'),
            "cont": False}

def _join(chunks, kind, labels=None):
    if not chunks:
        return ""
    if kind == "li":
        return f"<ul>{''.join(chunks)}</ul>"
    if kind == "aod":
        return aod_wrap(chunks, labels)
    return "".join(chunks)

def split_role(r, j):
    """First j chunks stay on page 1; the rest continue on page 2 under a 'continued' heading."""
    a = dict(r, body=_join(r["chunks"][:j], r["kind"], r["labels"]), chunks=r["chunks"][:j])
    b = dict(r, head=f'<div class="head"><h3>{r["company"]}</h3><p class="pos">, continued</p></div>', ctx="", cont=True,
             context_txt="", scope_txt="",
             body=_join(r["chunks"][j:], r["kind"], r["labels"]), chunks=r["chunks"][j:])
    return a, b

def build_model(bank, recipe, ws):
    b = bank.d["basics"]
    labels = dict(bank.d["labels"][recipe.get("labels", "formal")])
    labels.setdefault("additional", "Additional")
    avatar = ws / "assets" / "avatar.jpg"
    nums = bank.d.get("numbers", [])
    by_id = {n["id"]: n for n in nums}
    default_ids = (bank.d.get("number_sets") or {}).get("default") or [n["id"] for n in nums]
    picked = [by_id[i] for i in recipe.get("numbers", default_ids[:4]) if i in by_id]
    # the figures shown in the newspaper's figures pane
    pane_ids = recipe.get("numbers_pane") or recipe.get("numbers") or default_ids
    pane = [by_id[i] for i in pane_ids if i in by_id]
    place = esc(b["location"]) + (f' · {esc(b["work_auth"])}' if b.get("work_auth") else "")
    def bare(url):  # a link as printed text, so parsers and paper keep it
        return esc(re.sub(r"^https?://(www\.)?", "", url).rstrip("/"))
    def social(k):
        url = b[k]
        return f'<a href="{esc(url)}">{icon(k, ws)}<span>{bare(url)}</span></a>'
    contact_items = [
        f'<span>{icon("pin", ws)}{place}</span>',
        f'<a href="tel:{esc(b["phone_tel"])}">{icon("phone", ws)}{esc(b["phone"])}</a>',
        f'<a href="mailto:{esc(b["email"])}">{icon("mail", ws)}{esc(b["email"])}</a>',
        *(social(k) for k in ("linkedin", "github") if b.get(k)),
    ]
    contact = "".join(contact_items)
    contact_items.extend(social(k) for k in ("whatsapp", "instagram") if b.get(k))
    def source(n):  # the company a figure comes from, printed on its card
        a = bank.ach.get(n.get("from")) or {}
        role = bank.d["roles"].get(a.get("role"))
        return esc(role["company"]) if role else ""
    figures = [
        {"id": n["id"], "value": esc(n["value"]), "label": esc(n["label"]), "company": source(n), "chart": n.get("chart")}
        for n in pane
    ]
    skills = [(bank.d["skills"][k]["label"], md(bank.d["skills"][k]["text"])) for k in recipe.get("skills", [])]
    skills_short = recipe.get("skills_short")
    if skills_short is None:
        skills_short = bank.d.get("skills_short", [])
    extras = []
    sections = recipe.get("sections", ["languages", "interests"])
    for key in sections:
        if key == "additional":
            extras += [(labels["languages"], md(b["languages"])), (labels["interests"], md(b["interests"]))]
        else:
            extras.append((labels[key], md(b[key])))
    # the designed layouts print the same closing sections the plain one does
    closing = [k for k in ("languages", "interests") if "additional" in sections or k in sections]
    fonts = name_fonts(bank, ws) if recipe.get("name_style", "hand") == "hand" else {}
    svgs = name_svgs(fonts, b["name"])
    return {
        "ws": ws,
        "skills_short": [esc(x) for x in skills_short],
        "b": b, "labels": labels, "recipe": recipe,
        "hand": recipe.get("name_style", "hand") == "hand" and bool(svgs),
        "name_svgs": svgs,
        "fonts": fonts,
        "name_font": recipe.get("name_font") if recipe.get("name_font") in svgs else next(iter(svgs), None),
        "headline": esc(bank.d["headlines"][recipe["headline"]]),
        "profile": md(bank.d["profiles"][recipe["profile"]]["text"]),
        "contact": contact,
        "contact_items": contact_items,
        "status": esc(recipe["status"]) if recipe.get("status") else "",
        "avatar": data_uri(avatar, "image/jpeg") if (recipe.get("photo", True) and avatar.exists()) else "",
        "roles": [role_parts(bank, s, recipe) for s in recipe["roles"]],
        "roles_full": [role_parts(bank, s, recipe) for s in recipe["roles"]],
        "skills": skills,
        "education": [(esc(e["degree"]), esc(e["school"]), esc(e["years"])) for e in b["education"]],
        "extras": extras, "closing": closing,
        "numbers": [(esc(n["value"]), esc(n["label"])) for n in picked],
        "numbers_pane": [(f["value"], f["label"], f["company"]) for f in figures],
        "figures": figures, "figures_style": recipe.get("figures", "charts"),
        "kicker": recipe.get("kicker", True),
        "figure_order": [esc(bank.d["roles"][s["id"]]["company"]) for s in recipe["roles"]],
        "pages": recipe.get("pages", 2),
    }

def _foot(m, n):
    if m["pages"] < 2:
        return ""
    return f'<p class="foot"><span>{esc(m["b"]["name"])}, CV</span><span>{n} of {m["pages"]}</span></p>'

def _avatar(m, cls="avatar"):
    if not m["avatar"]:
        return ""
    return f'<img class="{cls}" src="{m["avatar"]}" alt="Illustrated portrait of {esc(m["b"]["name"])}" width="240" height="240">'

def _name_block(m, meta):
    """Name (vector lettering plus a text copy for screen readers and PDF parsers) and the title block under it."""
    name = esc(m["b"]["name"])
    if m["hand"]:
        svgs = "".join(m["name_svgs"].values())
        h1 = f'<h1 class="name nm hand-name"><span class="name-text">{name}</span>{svgs}</h1>'
    else:
        h1 = f'<h1 class="name nm">{name.replace(" ", "<br>", 1)}</h1>'
    return f'<div class="nmwrap">{h1}<div class="nm-meta">{meta}</div></div>'

def _split(m, brk):
    roles = m["roles"]
    if m["pages"] < 2 or brk is None:
        return roles, []
    return roles[:brk + 1], roles[brk + 1:]

# --- ledger and plain (the original layout) ---

def _fact_rows(pairs):
    return "".join(f'<div><dt>{esc(label)}</dt><dd>{text}</dd></div>' for label, text in pairs)


def design_ledger(m, brk, plain_style=False):
    L = m["labels"]
    def role_html(r):
        cls = "role cont" if r["cont"] else "role"  # `cont`: narrow screens join a continued role to its first half
        if plain_style:
            return (f'<div class="{cls}"><div class="rhead">{r["head"]}<p class="when">{r["d0"]} {r["d1"]}</p></div>'
                    f'{r["ctx"]}{r["body"]}</div>')
        return (f'<div class="{cls}"><p class="when"><span>{r["d0"]}</span><span>{r["d1"]}</span></p>'
                f'<div>{r["head"]}{r["ctx"]}{r["body"]}</div></div>')
    def exp(rs, hid, first):
        if not rs:
            return ""
        cls = "section exp first" if first else "section exp"
        return (f'<section class="{cls}" aria-labelledby="{hid}"><h2 id="{hid}">{esc(L["experience"])}</h2>'
                f'<div class="roles">{"".join(role_html(r) for r in rs)}</div></section>')
    status = f'<p class="status">{m["status"]}</p>' if m["status"] and not plain_style else ""
    masthead = (f'<header class="masthead"><div><h1 class="name">{esc(m["b"]["name"])}</h1>'
                f'<p class="title">{m["headline"]}</p><p class="contact">{m["contact"]}</p>{status}</div>'
                f'{"" if plain_style else _avatar(m)}</header>')
    profile = (f'<section class="section ledger profile" aria-labelledby="h-profile"><h2 id="h-profile">{esc(L["profile"])}</h2>'
               f'<div class="section-body"><p>{m["profile"]}</p></div></section>')
    skills = _fact_rows(m["skills"])
    tail = (f'<section class="section ledger" aria-labelledby="h-skills"><h2 id="h-skills">{esc(L["skills"])}</h2><dl class="section-body facts">{skills}</dl></section>' if skills else "")
    edu = "".join(f'<div class="pair"><p><strong>{d}</strong>, {s}</p><p class="when">{y}</p></div>' for d, s, y in m["education"])
    tail += f'<section class="section ledger" aria-labelledby="h-edu"><h2 id="h-edu">{esc(L["education"])}</h2><div class="section-body facts">{edu}</div></section>'
    if m["recipe"].get("sections") == ["additional"]:
        rows = _fact_rows(m["extras"])
        tail += f'<section class="section ledger" aria-labelledby="h-add"><h2 id="h-add">{esc(L["additional"])}</h2><dl class="section-body facts">{rows}</dl></section>'
    else:
        for i, (k, v) in enumerate(m["extras"]):
            tail += f'<section class="section ledger" aria-labelledby="h-x{i}"><h2 id="h-x{i}">{esc(k)}</h2><div class="section-body"><p>{v}</p></div></section>'
    first, second = _split(m, brk)
    p1 = masthead + profile + exp(first, "h-exp", False)
    if m["pages"] < 2:
        return [p1 + tail]
    p2 = exp(second, "h-exp2", True) + tail if second else tail.replace('class="section ledger"', 'class="section ledger first"', 1)
    return [p1 + _foot(m, 1), p2 + _foot(m, 2)]

def design_plain(m, brk):
    return design_ledger(m, brk, plain_style=True)

DESIGNS = {"plain": design_plain}
DESIGN_DIRS = {"blueprint": "blueprint", "cards": "cards", "news-a": "newspaper", "plain": "plain"}  # design key → its folder in the output

# ---------- display fonts (embedded as woff2 from assets/fonts/display/) ----------

DISPLAY_FONTS = [  # (family, weight or range, file)
    ("Montserrat", "100 900", "montserrat-var.woff2"), ("Playfair Display", "400 900", "playfair-var.woff2"),
    ("Archivo Black", "400", "archivo-black.woff2"),
]

def _font_faces(ws):
    d = ws / "assets" / "fonts" / "display"
    out = ""
    for fam, w, fn in DISPLAY_FONTS:
        f = d / fn
        if f.exists():
            out += f'@font-face {{ font-family: "{fam}"; src: url("{data_uri(f, "font/woff2")}") format("woff2"); font-weight: {w}; font-style: normal; font-display: swap; }}\n'
    return out

# ---------- helpers shared by the final designs ----------

SHARED_CSS_PATH = SKILL_DIR / "assets" / "shared.css"

def _li(items):
    return "".join(f"<li>{x}</li>" for x in items)


def _sidebar_skills(m, list_class, facts_class):
    if m["skills_short"]:
        return f'<ul class="{list_class}">{_li(m["skills_short"][:10])}</ul>'
    return f'<dl class="facts {facts_class}">{_fact_rows(m["skills"])}</dl>'


def _ctx(r, cls):
    out = f'<p class="{cls}-scope">{r["scope_txt"]}</p>' if r["scope_txt"] else ""
    out += f'<p class="{cls}-ctx">{r["context_txt"]}</p>' if r["context_txt"] else ""
    return out


def _co(r):
    return r["company"] + (f' {r["note"]}' if r["note"] else "")


def _photo_img(m, cls, src=None, alt=None):
    src = src or m["avatar"]
    if not src:
        return ""
    return f'<img class="{cls}" src="{src}" alt="{esc(alt or "Illustrated portrait of " + m["b"]["name"])}" width="240" height="240">'


# ---------- newspaper broadsheet (news-a) ----------
# Brief: summary intro on page 1, a slim career strip (not the focus), detailed experience starting right under
# the intro as the main read, everything else in a side pane. Figures grouped by company.

NEWS = {
    "news-a": "Newspaper broadsheet",
}
NEWS_CSS_PATH = SKILL_DIR / "assets" / "news.css"

def _career(m):
    out = []
    for r in m["roles_full"]:
        y0 = re.search(r"\d{4}", html.unescape(r["d0"]))
        y1 = "now" if "present" in r["d1"] else (re.search(r"\d{4}", r["d1"]) or [""])[0]
        out.append((r["company"], r["title"], f'{y0[0] if y0 else ""}–{y1}'))
    return out

def _nw_strip(m):
    cells = "".join(f'<li><span class="y">{y}</span><strong>{c}</strong><span class="t">{t}</span></li>' for c, t, y in _career(m))
    return f'<section class="nw-strip" aria-label="Career at a glance"><ol>{cells}</ol></section>'

def _nw_sec(label, body, hid, cls=""):
    return f'<section class="nw-sec {cls}" aria-labelledby="{hid}"><h2 class="nw-h" id="{hid}">{esc(label)}</h2>{body}</section>'

def _nw_figures(m, hid, per=3):
    """Figures under the company they come from, in career order."""
    groups = {}
    for v, l, c in m["numbers_pane"]:
        groups.setdefault(c, []).append((v, l))
    order = m["figure_order"]
    body = ""
    for c in sorted(groups, key=lambda c: order.index(c) if c in order else len(order)):
        body += (f'<h3 class="nw-fk">{c}</h3><ul class="nw-figs">'
                 + "".join(f'<li><span class="v">{v}</span><span class="l">{l}</span></li>' for v, l in groups[c][:per]) + "</ul>")
    return _nw_sec("in figures", body, hid, "nw-figures") if body else ""

def _nw_pane(m, kinds, uid):
    L = m["labels"]
    out = ""
    for k in kinds:
        hid = f"nw-{uid}-{k}"
        if k == "figures":
            out += _nw_figures(m, hid)
        elif k == "skills":
            out += _nw_sec("skills", _sidebar_skills(m, "nw-list", "nw-item"), hid)
        elif k == "education":
            out += _nw_sec("education", "".join(f'<p class="nw-item"><strong>{d}</strong><br>{s}<br><span class="nw-d">{y}</span></p>' for d, s, y in m["education"]), hid)
        elif k == "languages":
            out += _nw_sec("languages", f'<p class="nw-item">{md(m["b"]["languages"])}</p>', hid)
        elif k == "interests":
            out += _nw_sec("off work", f'<p class="nw-item">{md(m["b"]["interests"])}</p>', hid)
    return out

def _nw_role(r):
    if r["cont"]:
        head = f'<h3 class="nw-rt">{r["company"]} <span class="nw-cont">continued</span></h3>'
    else:
        head = f'<h3 class="nw-rt">{_co(r)}</h3><p class="nw-rs">{r["title"]} <span aria-hidden="true">|</span> <span class="nw-when">{r["span"]}</span></p>'
    return f'<article class="nw-role{" cont" if r["cont"] else ""}"><div class="nw-rhead">{head}{_ctx(r, "nw")}</div>{r["body"]}</article>'

def _nw_exp(rs, uid, cont=False):
    if not rs:
        return ""
    lab = 'experience' + (' <span class="nw-cont">continued</span>' if cont else "")
    return (f'<section class="nw-exp" aria-labelledby="nw-{uid}-exp"><h2 class="nw-h nw-h-big" id="nw-{uid}-exp">{lab}</h2>'
            f'<div class="nw-flow">{"".join(_nw_role(r) for r in rs)}</div></section>')

def _nw_mast(m, compact=False):
    b = m["b"]
    kicker = ""
    if m["kicker"]:
        import datetime
        edition = datetime.date.today().strftime("%B %Y")
        kicker = f'<p class="nw-kicker"><span>Curriculum vitae</span><span>{esc(b["location"])}, {edition}</span></p>'
    av = f'<figure class="nw-av bx-photo">{_photo_img(m, "nw-img")}</figure>' if m["avatar"] else ""
    return (f'<header class="nw-mast{" nw-mast-compact" if compact else ""}">{kicker}'
            f'<div class="nw-nameplate">{av}<h1 class="nw-name">{esc(b["name"])}</h1></div>'
            f'<p class="contact nw-dateline">{m["contact"]}</p></header>')

def _nw_lede(m):
    status = f'<p class="nw-status">{m["status"]}</p>' if m["status"] else ""
    return (f'<div class="nw-lede"><p class="nw-headline">{m["headline"]}</p>'
            f'<p class="nw-lede-p">{m["profile"]}</p>{status}</div>')

def design_news_a(m, brk):
    first, second = _split(m, brk)
    p1 = (_nw_mast(m) + _nw_lede(m) + _nw_strip(m)
          + f'<div class="nw-body"><div class="nw-main">{_nw_exp(first, "a1")}</div><aside class="nw-pane">{_nw_pane(m, ["figures"], "a1")}</aside></div>')
    if m["pages"] < 2:
        return [p1]
    p2 = f'<div class="nw-body"><div class="nw-main">{_nw_exp(second, "a2", True)}</div><aside class="nw-pane">{_nw_pane(m, ["skills", "education"] + m["closing"], "a2")}</aside></div>'
    return [p1 + _foot(m, 1), p2 + _foot(m, 2)]

for _k, _t in NEWS.items():
    DESIGN_TITLES[_k] = _t
DESIGNS.update({"news-a": design_news_a})

# ---------- blueprint and cards ----------
# Two boxed layouts. The name is lettered by hand when the bank lists name fonts (bank.yaml → name_fonts, files in
# assets/fonts/name/). The figures of the recipe's `numbers` sit in a band (blueprint) or a row of tiles (cards).

BOXED = {
    "blueprint": "Blueprint: framed grid, numbers band",
    "cards": "Index cards: number tiles, a card for each job",
}
DESIGN_CSS_PATH = SKILL_DIR / "assets" / "designs.css"

def _role_box(r, cls="r"):
    cont = " cont" if r["cont"] else ""  # `cont`: narrow screens join a continued role to its first half
    return (f'<article class="{cls}{cont}"><header class="r-head">{r["head"]}<p class="r-when">{r["d0"]} {r["d1"]}</p></header>'
            f'{r["ctx"]}{r["body"]}</article>')

def _edu(m):
    return "".join(f'<p><strong>{d}</strong><br>{s}<br><span class="yr">{y}</span></p>' for d, s, y in m["education"])

def _closing_sections(m, tag, cls):
    """Languages and interests, one box each, in the order the recipe lists them."""
    return "".join(f'<section class="{cls}" aria-labelledby="{tag}-h-x{i}"><h2 id="{tag}-h-x{i}">{esc(k)}</h2><p>{v}</p></section>'
                   for i, (k, v) in enumerate(m["extras"]))

def design_blueprint(m, brk):
    """Framed grid: the name beside a profile box, a two-column body, a band of figures at the foot of page 1."""
    L = m["labels"]
    first, second = _split(m, brk)
    status = f'<p class="status">{m["status"]}</p>' if m["status"] else ""
    title_meta = f'<p class="title">{m["headline"]}</p>{status}'
    top = (f'<div class="bp-top"><div class="bp-name">{_name_block(m, title_meta)}</div>'
           f'<section class="bp-box bp-profile" aria-labelledby="bp-h-profile"><h2 id="bp-h-profile">{esc(L["profile"])}</h2>'
           f'<div class="bp-profile-body">{_avatar(m, "bp-avatar")}<p>{m["profile"]}</p></div></section></div>')
    contact = f'<p class="contact bp-contact">{m["contact"]}</p>'
    def main(rs, hid):
        return (f'<section class="bp-main" aria-labelledby="{hid}"><h2 id="{hid}">{esc(L["experience"])}</h2>'
                f'{"".join(_role_box(r) for r in rs)}</section>')
    skills = (f'<section aria-labelledby="bp-h-skills"><h2 id="bp-h-skills">{esc(L["skills"])}</h2>'
              f'<dl class="bp-facts">{_fact_rows(m["skills"])}</dl></section>') if m["skills"] else ""
    rest = (f'<section aria-labelledby="bp-h-edu"><h2 id="bp-h-edu">{esc(L["education"])}</h2>{_edu(m)}</section>'
            + _closing_sections(m, "bp", ""))
    dials = "".join(f'<div class="dial"><span class="v">{v}</span><span class="l">{l}</span></div>' for v, l in m["numbers"])
    band = (f'<section class="bp-band" aria-labelledby="bp-h-num"><h2 id="bp-h-num">By the numbers</h2>'
            f'<div class="bp-dials">{dials}</div></section>') if dials else ""
    if m["pages"] < 2:
        body = f'<div class="bp-body">{main(first, "bp-h-exp")}<aside class="bp-side">{skills}{rest}</aside></div>'
        return [f'<div class="bp-frame">{top}{contact}{body}{band}</div>']
    p1 = f'<div class="bp-frame">{top}{contact}<div class="bp-body">{main(first, "bp-h-exp")}<aside class="bp-side">{skills}</aside></div>{band}</div>'
    p2 = (f'<div class="bp-frame bp-cont"><div class="bp-body">{main(second, "bp-h-exp2") if second else ""}'
          f'<aside class="bp-side">{rest}</aside></div></div>')
    return [p1 + _foot(m, 1), p2 + _foot(m, 2)]

def design_cards(m, brk):
    """A header card, a row of number tiles, and every job on its own card."""
    L = m["labels"]
    first, second = _split(m, brk)
    meta = f'<p class="title">{m["headline"]}</p><p class="contact">{m["contact"]}</p>'
    name = f'<div class="nmwrap"><h1 class="name">{esc(m["b"]["name"])}</h1><div class="nm-meta">{meta}</div></div>'
    head = f'<header class="cd-head">{_avatar(m, "cd-avatar")}{name}</header>'
    tiles = ('<div class="cd-tiles" role="list" aria-label="Key numbers">'
             + "".join(f'<div class="cd-tile" role="listitem"><span class="v">{v}</span><span class="l">{l}</span></div>' for v, l in m["numbers"])
             + "</div>") if m["numbers"] else ""
    status = f'<p class="cd-status">{m["status"]}</p>' if m["status"] else ""
    profile = (f'<section class="cd-card cd-profile" aria-labelledby="cd-h-profile"><h2 id="cd-h-profile">{esc(L["profile"])}</h2>'
               f'<p>{m["profile"]}</p>{status}</section>')
    def exp(rs, hid):
        if not rs:
            return ""
        return (f'<section aria-labelledby="{hid}"><h2 id="{hid}" class="cd-sec">{esc(L["experience"])}</h2>'
                f'{"".join(_role_box(r, "r cd-card") for r in rs)}</section>')
    skills = (f'<section class="cd-card" aria-labelledby="cd-h-skills"><h2 id="cd-h-skills">{esc(L["skills"])}</h2>'
              f'<dl class="cd-facts">{_fact_rows(m["skills"])}</dl></section>') if m["skills"] else ""
    side = (f'<div class="cd-stack"><section class="cd-card" aria-labelledby="cd-h-edu"><h2 id="cd-h-edu">{esc(L["education"])}</h2>{_edu(m)}</section>'
            + _closing_sections(m, "cd", "cd-card") + "</div>")
    tail = f'<div class="cd-tail">{skills}{side}</div>'
    if m["pages"] < 2:
        return [head + tiles + profile + exp(first, "cd-h-exp") + tail]
    return [head + tiles + profile + exp(first, "cd-h-exp") + _foot(m, 1),
            exp(second, "cd-h-exp2") + tail + _foot(m, 2)]

DESIGN_TITLES.update(BOXED)
DESIGNS.update({"blueprint": design_blueprint, "cards": design_cards})
DESIGNS = {d: DESIGNS[d] for d in ("blueprint", "cards", "news-a", "plain")}  # the order of the switcher and the index

# ---------- designs of your own ----------
# A design of your own is two files in this tool's folder: designs/<key>.py, which arranges the model's pieces into A4
# sheets and registers itself, and assets/<key>.css. Every designs/*.py is loaded and every assets/*.css is embedded, so
# adding a design never means editing this file. The cv-design skill (tools/cv-design/SKILL.md) walks through it.

def add_design(key, title, fn, folder=None, fonts=()):
    """Register a design. `fn(m, brk)` returns the design's sheets, one string per A4 page; `title` is what the switcher
    shows; `folder` names the design's folder in the output (default: the key); `fonts` lists (family, weight or range,
    file in assets/fonts/display/) to embed."""
    if key in DESIGNS:
        raise ValueError(f"design {key!r} is already registered")
    DESIGNS[key] = fn
    DESIGN_TITLES[key] = title
    DESIGN_DIRS[key] = folder or key
    DISPLAY_FONTS.extend(f for f in fonts if f not in DISPLAY_FONTS)

def load_designs():
    import importlib.util
    this = sys.modules[__name__]
    for path in sorted((SKILL_DIR / "designs").glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"cv_design_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.register(this)

load_designs()
DESIGNS["plain"] = DESIGNS.pop("plain")  # plain stays last
DESIGN_DIRS = {d: DESIGN_DIRS[d] for d in DESIGNS}

def page_css(ws):
    base = [CSS_PATH, SHARED_CSS_PATH, NEWS_CSS_PATH, DESIGN_CSS_PATH]
    extra = [p for p in sorted((SKILL_DIR / "assets").glob("*.css")) if p not in base]  # a design of your own brings its own
    css = "\n".join(p.read_text(encoding="utf-8") for p in base + extra if p.exists())
    css += "\n" + _font_faces(ws)
    fonts = ws / "assets" / "fonts"
    for key, fn in (("FONT_REG", "Literata.woff2"), ("FONT_BOLD", "Literata_Bold.woff2"), ("FONT_DISPLAY", "Literata_Display.woff2")):
        f = fonts / fn
        css = css.replace("{{%s}}" % key, data_uri(f, "font/woff2") if f.exists() else "")
    return css

def main_block(m, design, sheets, hidden):
    cls = ["sheets", f"d-{design}"]
    if design == "plain":
        cls.append("plain")
    if m["recipe"].get("compact"):
        cls.append("compact")
    if m["hand"] and design in HAND_DESIGNS:
        cls.append("hand")
    if design in NEWS:
        cls += ["rm", "nw"]
    arts = "".join(f'<article class="sheet" aria-label="Page {i+1}">{s}</article>' for i, s in enumerate(sheets))
    arts = re.sub(r'((?<![\w-])id="ic-|url\(#ic-)', rf"\g<1>{design}-", arts)  # one copy of each icon per design: see icon()
    return f'<main class="{" ".join(cls)}" data-design="{design}"{" hidden" if hidden else ""}>{arts}</main>'

def assemble(m, css, blocks, default, notes, recipe_name, *, measuring=False):
    """blocks: {design: sheets}; notes: {design: text for designs left out}."""
    order = [d for d in DESIGNS if d in blocks]
    mains = "".join(main_block(m, d, blocks[d], d != default) for d in order)
    def _opt(d):
        return f'<option value="{d}"{" selected" if d == default else ""}>{esc(DESIGN_TITLES[d])}</option>'
    def _na(d):
        return f'<option disabled>{esc(DESIGN_TITLES[d])}: {esc(notes[d])}</option>'
    groups = (("Designs", [d for d in DESIGNS if d != "plain"]),
              ("For application portals", ["plain"]))
    opts = ""
    for label, ds in groups:
        inner = "".join(_opt(d) for d in ds if d in blocks) + "".join(_na(d) for d in ds if d in notes)
        if inner:
            opts += f'<optgroup label="{label}">{inner}</optgroup>'

    has_photo = bool(m["avatar"])
    photo_hidden = not measuring and m["recipe"].get("photo_position") == "none"
    nf = m["name_font"] or ""
    font_opts = "".join(f'<option value="{k}"{" selected" if k == nf else ""}>{esc(v["label"])}</option>' for k, v in m["fonts"].items() if k in m["name_svgs"])
    font_css = "\n".join(f'body[data-nf="{k}"] .hand-name svg[data-font="{k}"] {{ display: block; }}' for k in m["name_svgs"])
    hand_designs = " ".join(d for d in order if d in HAND_DESIGNS)
    title = f'{m["b"]["name"]}, {plain(m["headline"])}, CV'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="generator" content="{GENERATOR}{esc(recipe_name)}">
<meta name="description" content="CV of {esc(m['b']['name'])}: {m['headline']}.">
<title>{esc(title)}</title>
<style>
{css}
{font_css}
</style>
</head>
<body class="ph-{"none" if photo_hidden else "classic"}" data-nf="{esc(nf)}" data-hand-designs="{hand_designs}">
<div class="bar" role="toolbar" aria-label="CV view options">
  <label class="pick"><span class="pick-l">Design</span><select id="design">{opts}</select></label>
  {f'<label class="pick hand-only"><span class="pick-l">Name</span><select id="nf">{font_opts}</select></label>' if font_opts else ''}
  {f'<label class="pick check"><input type="checkbox" id="photo"{"" if photo_hidden else " checked"}>Photo</label>' if has_photo else ''}
  <button type="button" class="primary" id="print">Save as PDF</button>
</div>
{mains}
<script>
(() => {{
  const body = document.body;
  const store = {{
    get(k) {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }},
    set(k, v) {{ try {{ localStorage.setItem(k, v); }} catch (e) {{}} }},
  }};
  const sel = document.getElementById('design');
  const mains = [...document.querySelectorAll('main.sheets')];
  const handDesigns = (body.dataset.handDesigns || '').split(' ');
  function updateScrollRegions() {{
    document.querySelectorAll('main:not([hidden]) [data-scroll-region]').forEach(region => {{
      if (region.scrollWidth > region.clientWidth + 1) {{
        region.tabIndex = 0;
        region.setAttribute('role', 'group');
        region.setAttribute('aria-label', region.dataset.scrollRegion);
      }} else {{
        region.removeAttribute('tabindex');
        region.removeAttribute('role');
        region.removeAttribute('aria-label');
      }}
    }});
  }}
  function show(d) {{
    mains.forEach(x => {{ x.hidden = x.dataset.design !== d; }});
    document.querySelectorAll('.hand-only').forEach(l => {{ l.hidden = !handDesigns.includes(d); }});
    store.set('cv-design', d);
    updateScrollRegions();
  }}
  const savedD = store.get('cv-design');
  if (savedD && mains.some(x => x.dataset.design === savedD)) sel.value = savedD;
  show(sel.value);
  sel.addEventListener('change', () => show(sel.value));
  addEventListener('resize', updateScrollRegions);

  const nf = document.getElementById('nf');
  if (nf) {{
    const savedF = store.get('cv-name-font');
    if (savedF && [...nf.options].some(o => o.value === savedF)) nf.value = savedF;
    body.dataset.nf = nf.value;
    nf.addEventListener('change', () => {{ body.dataset.nf = nf.value; store.set('cv-name-font', nf.value); }});
  }}

  const photo = document.getElementById('photo');
  function place(v) {{
    body.className = body.className.replace(/\\bph-\\S+/g, '').trim() + ' ph-' + v;
    store.set('cv-photo', v);
  }}
  if (photo) {{
    const savedP = store.get('cv-photo');
    if (savedP === 'classic' || savedP === 'none') photo.checked = savedP === 'classic';
    place(photo.checked ? 'classic' : 'none');
    photo.addEventListener('change', () => place(photo.checked ? 'classic' : 'none'));
  }}
  document.getElementById('print').addEventListener('click', () => window.print());
}})();
</script>
</body>
</html>
'''

# ---------- fit check / PDF ----------

class Measurer:
    """Measures sheet overflow with Playwright; falls back to 'unchecked' without it."""
    def __init__(self):
        self.ok = False
        try:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            self._browser = self._pw.chromium.launch()
            self._page = self._browser.new_page(viewport={"width": 1100, "height": 1400})
            self.ok = True
        except Exception as e:  # ImportError or missing browser
            self.reason = str(e).splitlines()[0] if str(e) else "playwright not installed"

    def overflow(self, html_doc):
        self._page.set_content(html_doc, wait_until="load")
        self._page.wait_for_timeout(150)
        return self._page.evaluate("""() => [...document.querySelectorAll('main.sheets:not([hidden]) .sheet')]
            .map(s => Math.max(0, s.scrollHeight - s.clientHeight))""")

    def pdf(self, html_path, pdf_path, design):
        self._page.goto(pathlib.Path(html_path).resolve().as_uri())
        self._page.evaluate("d => { for (const x of document.querySelectorAll('main.sheets')) x.hidden = x.dataset.design !== d; }", design)
        self._page.emulate_media(media="print")
        self._page.pdf(path=str(pdf_path), format="A4", print_background=True, prefer_css_page_size=True)
        self._page.emulate_media(media="screen")

    def close(self):
        if self.ok:
            self._browser.close()
            self._pw.stop()

def render_design(m, css, design, brk, recipe_name):
    # Measure with the photo shown: readers can reveal it even if the recipe starts with it hidden.
    return assemble(m, css, {design: DESIGNS[design](m, brk)}, design, {}, recipe_name, measuring=True)

def best_break(m, css, design, recipe, meas, recipe_name):
    """Choose where page 1 ends. Tries the recipe's break_after, then every role boundary (latest first),
    then splitting a role's bullets across the pages. Returns (model, brk, overflow)."""
    n = len(m["roles"])
    if m["pages"] < 2:
        over = meas.overflow(render_design(m, css, design, None, recipe_name)) if meas.ok else None
        return m, None, over
    ids = [r["id"] for r in m["roles"]]
    preferred = ids.index(recipe["break_after"]) if recipe.get("break_after") in ids else n - 2
    if not meas.ok:
        return m, preferred, None
    tried = {}
    def fill(k, over):
        """Page 1 fits with a break after role k: pull the next role's first chunks onto page 1 if they fit,
        so page 1 does not end in white space. Needs at least two chunks moved and one left behind."""
        if k + 1 >= n:
            return m, k, over
        r = m["roles"][k + 1]
        for j in range(len(r["chunks"]) - 1, 1, -1):
            a, b = split_role(r, j)
            m2 = dict(m, roles=m["roles"][:k + 1] + [a, b] + m["roles"][k + 2:])
            o2 = meas.overflow(render_design(m2, css, design, k + 1, recipe_name))
            if all(o <= 2 for o in o2):
                return m2, k + 1, o2
        return m, k, over
    for k in [preferred] + [i for i in range(n - 2, -1, -1) if i != preferred]:
        over = meas.overflow(render_design(m, css, design, k, recipe_name))
        tried[k] = over
        if all(o <= 2 for o in over):
            return fill(k, over)
    # split a flat role: the one that overflows page 1 when included, overflows page 2 when pushed
    for k in range(n - 1):
        if tried.get(k, [0])[0] > 2 and (k == 0 or tried.get(k - 1, [0, 0])[-1] > 2) and len(m["roles"][k]["chunks"]) > 1:
            r = m["roles"][k]
            for j in range(len(r["chunks"]) - 1, 0, -1):
                a, b = split_role(r, j)
                m2 = dict(m, roles=m["roles"][:k] + [a, b] + m["roles"][k + 1:])
                over = meas.overflow(render_design(m2, css, design, k, recipe_name))
                if all(o <= 2 for o in over):
                    return m2, k, over
    k = min(tried, key=lambda x: sum(tried[x]))
    return m, k, tried[k]

# ---------- bank viewer ----------

def render_bank(bank, ws):
    d = bank.d
    tax = d.get("taxonomy", {})
    caps, fits = tax.get("caps", {}), tax.get("fits", {})
    roles = d["roles"]
    fonts = ws / "assets" / "fonts"
    ff = ""
    for fam, w, fn in (("Literata", 400, "Literata.woff2"), ("Literata", 700, "Literata_Bold.woff2")):
        f = fonts / fn
        if f.exists():
            ff += f'@font-face {{ font-family: "{fam}"; src: url("{data_uri(f, "font/woff2")}") format("woff2"); font-weight: {w}; font-display: swap; }}\n'

    def chips(vals, kind):
        return "".join(f'<span class="chip {kind}">{esc(v)}</span>' for v in vals)

    cards = []
    for n, a in enumerate(d["achievements"]):
        role = roles.get(a.get("role")) if a.get("role") else None
        rname = role["company"] if role else "Any role"
        variants = ""
        for key, label in (("we", "Team framing"), ("consulting", "Consulting")):
            if a.get(key):
                variants += f'<div class="v"><p class="vl">{label}</p><p>{md(a[key])}</p></div>'
        if a.get("aod"):
            x = a["aod"]
            variants += ('<div class="v"><p class="vl">Achievement, outcome, drivers</p>'
                         f'<p><strong>{md(x["achievement"])}</strong></p><p>{md(x["outcome"])}</p><p class="muted">{md(x["drivers"])}</p></div>')
        missing = f'<p class="missing">To strengthen: {esc(a["missing"])}</p>' if a.get("missing") else ""
        search = " ".join([a["id"], rname, plain(a.get("i", "")), " ".join(a.get("keywords", []))]).lower()
        cards.append(
            f'<article class="card" data-fits="{esc(" ".join(a.get("fits", [])))}" data-caps="{esc(" ".join(a.get("caps", [])))}" '
            f'data-status="{esc(a.get("status", ""))}" data-rating="{a.get("rating", 0)}" data-n="{n}" data-search="{esc(search)}">'
            f'<header><span class="id">{esc(a["id"])}</span><span class="role">{esc(rname)}</span>'
            f'<span class="rate" title="How strong the point is on a CV, from 1 to 10">{a.get("rating", "?")}/10</span>'
            f'<span class="status s-{esc(a.get("status", ""))}">{esc(a.get("status", "").replace("-", " "))}</span></header>'
            f'<p class="main">{md(a.get("i", ""))}</p>'
            + (f'<details><summary>Other versions</summary>{variants}</details>' if variants else "")
            + f'<div class="tags">{chips(a.get("caps", []), "cap")}{chips(a.get("fits", []), "fit")}</div>'
            f'<p class="kw">{esc(", ".join(a.get("keywords", [])))}</p>{missing}</article>')

    profiles = "".join(f'<article class="card"><header><span class="id">{esc(k)}</span><span class="role">Profile</span></header>'
                       f'<p class="main">{md(v["text"])}</p><div class="tags">{chips(v.get("fits", []), "fit")}</div></article>'
                       for k, v in d["profiles"].items())
    heads = "".join(f'<li><span class="id">{esc(k)}</span> {esc(v)}</li>' for k, v in d["headlines"].items())
    gaps = "".join(f'<li><p>{esc(g["ask"])}</p><div class="tags">{chips(g.get("for", []), "cap")}</div></li>' for g in d.get("gaps", []))
    fit_btns = "".join(f'<button type="button" class="f" data-k="fits" data-v="{esc(k)}" aria-pressed="false" title="{esc(v)}">{esc(k)}</button>' for k, v in fits.items())
    cap_opts = "".join(f'<option value="{esc(k)}">{esc(v)}</option>' for k, v in caps.items())
    n = len(d["achievements"])
    verified = sum(1 for a in d["achievements"] if a.get("status") == "verified")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Achievement bank, {esc(d["basics"]["name"])}</title>
<style>
/* Hallmark · shape: Ledger index · genre: editorial · theme: Ink · job: browse and pick · signature: filter chips over ruled cards · v2.0.0 */
{ff}
:root {{
  color-scheme: light;
  --paper: oklch(99.5% 0.003 100); --paper-2: oklch(96.5% 0.004 100); --ink: oklch(16% 0 0); --ink-2: oklch(30% 0 0);
  --muted: oklch(45% 0 0); --rule: oklch(87% 0.004 100); --accent: oklch(50% 0.095 188); --accent-soft: oklch(93% 0.05 190);
  --accent-ink: oklch(27% 0.045 190); --warn-soft: oklch(94% 0.05 85); --warn-ink: oklch(35% 0.06 70);
  --font: "Literata", Georgia, serif;
  box-sizing: border-box; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px);
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  color-scheme: dark; --paper: oklch(19% 0 0); --paper-2: oklch(24% 0 0); --ink: oklch(96% 0 0); --ink-2: oklch(86% 0 0);
  --muted: oklch(72% 0 0); --rule: oklch(34% 0 0); --accent: oklch(76% 0.1 188); --accent-soft: oklch(32% 0.05 190);
  --accent-ink: oklch(92% 0.04 190); --warn-soft: oklch(33% 0.05 80); --warn-ink: oklch(92% 0.05 85); }} }}
:root[data-theme="dark"] {{ color-scheme: dark; --paper: oklch(19% 0 0); --paper-2: oklch(24% 0 0); --ink: oklch(96% 0 0); --ink-2: oklch(86% 0 0);
  --muted: oklch(72% 0 0); --rule: oklch(34% 0 0); --accent: oklch(76% 0.1 188); --accent-soft: oklch(32% 0.05 190);
  --accent-ink: oklch(92% 0.04 190); --warn-soft: oklch(33% 0.05 80); --warn-ink: oklch(92% 0.05 85); }}
*, *::before, *::after {{ box-sizing: border-box; }}
html {{ scroll-padding-top: calc(env(safe-area-inset-top, 0px) + 120px); scrollbar-color: var(--muted) var(--paper); }}
html, body {{ overflow-x: clip; }}
body {{ margin: 0; background: var(--paper); color: var(--ink-2); font-family: var(--font); font-size: 16px; line-height: 1.55; -webkit-font-smoothing: antialiased; }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--paper); }}
:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
h1, h2 {{ color: var(--ink); margin: 0; line-height: 1.2; text-wrap: balance; }}
h1 {{ font-size: clamp(28px, 5vw, 40px); }}
h2 {{ font-size: 22px; margin: 40px 0 12px; padding-top: 10px; border-top: 1.5px solid var(--ink); }}
p {{ margin: 0; text-wrap: pretty; }}
strong {{ color: var(--ink); }}
.wrap {{ max-width: 1080px; margin: 0 auto; padding: 24px 20px 64px; }}
.lede {{ margin-top: 8px; color: var(--muted); max-width: 70ch; }}
.filters {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--paper); padding: 12px 0; border-bottom: 1px solid var(--rule); display: grid; grid-template-columns: minmax(0, 1fr); gap: 10px; }}
.row > * {{ min-width: 0; max-width: 100%; }}
.row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
input[type=search], select {{ font: inherit; font-size: 15px; color: var(--ink); background: var(--paper-2); border: 1px solid var(--rule); border-radius: 10px; padding: 8px 12px; min-width: 0; }}
input[type=search] {{ flex: 1 1 220px; }}
select {{ flex: 1 1 220px; width: 100%; cursor: pointer; text-overflow: ellipsis; }}
input[type=search]:hover, select:hover {{ border-color: var(--ink); }}
button.f {{ font: inherit; font-size: 14px; padding: 6px 12px; border-radius: 999px; border: 1px solid var(--rule); background: var(--paper-2); color: var(--ink); cursor: pointer; transition: background-color 120ms ease-out, border-color 120ms ease-out; }}
button.f:hover {{ border-color: var(--ink); }}
button.f[aria-pressed="true"] {{ background: var(--accent-soft); color: var(--accent-ink); border-color: var(--accent); }}
.count {{ font-size: 14px; color: var(--muted); }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr)); gap: 16px; }}
.card {{ border-top: 1px solid var(--rule); padding: 14px 0 6px; display: grid; gap: 8px; align-content: start; min-width: 0; }}
.card[hidden] {{ display: none; }}
.card header {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; font-size: 13px; }}
.id {{ font-family: ui-monospace, "SF Mono", Menlo, monospace; font-size: 12.5px; color: var(--muted); }}
.role {{ font-weight: 700; color: var(--ink); }}
.rate {{ font-weight: 700; font-variant-numeric: tabular-nums; color: var(--ink-2); }}
.status {{ margin-left: auto; padding: 1px 8px; border-radius: 999px; background: var(--accent-soft); color: var(--accent-ink); }}
.status.s-needs-number, .status.s-needs-confirm {{ background: var(--warn-soft); color: var(--warn-ink); }}
.main {{ color: var(--ink); }}
details {{ font-size: 15px; }}
summary {{ cursor: pointer; color: var(--ink); font-weight: 700; font-size: 14px; }}
.v {{ margin-top: 10px; display: grid; gap: 2px; }}
.vl {{ font-size: 13px; font-weight: 700; color: var(--muted); }}
.muted {{ color: var(--muted); font-size: 14px; }}
.tags {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.chip {{ font-size: 12.5px; padding: 1px 8px; border-radius: 999px; border: 1px solid var(--rule); color: var(--ink-2); }}
.chip.fit {{ background: var(--paper-2); }}
.kw {{ font-size: 13.5px; color: var(--muted); }}
.missing {{ font-size: 14px; color: var(--warn-ink); background: var(--warn-soft); padding: 6px 10px; border-radius: 8px; }}
ul.plainlist {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 10px; }}
ul.plainlist li {{ border-top: 1px solid var(--rule); padding-top: 10px; display: grid; gap: 6px; }}
.empty {{ color: var(--muted); padding: 24px 0; }}
/* a phone: the filters scroll away with the page instead of covering a third of it, and the controls are touch-sized */
@media (max-width: 700px) {{ .filters {{ position: static; }} }}
@media (pointer: coarse) {{
  input[type=search], select {{ font-size: 16px; min-height: 44px; }}
  button.f {{ min-height: 44px; padding-inline: 16px; }}
  summary {{ padding-block: 12px; }}
}}
</style>
</head>
<body>
<main class="wrap">
  <h1>Achievement bank</h1>
  <p class="lede">{n} achievements ({verified} verified) for {esc(d["basics"]["name"])}’s CV. Every CV version is assembled from these entries; filter by the kind of role you are applying for, then pick.</p>
  <div class="filters" role="search">
    <div class="row">
      <input type="search" id="q" placeholder="Search text or keywords" aria-label="Search achievements">
      <select id="cap" aria-label="Filter by capability"><option value="">All capabilities</option>{cap_opts}</select>
      <button type="button" class="f" id="sort" aria-pressed="false">Strongest first</button>
    </div>
    <div class="row" aria-label="Filter by role type">{fit_btns}<span class="count" id="count" aria-live="polite"></span></div>
  </div>
  <h2 id="achievements">Achievements</h2>
  <div class="grid" id="cards">{"".join(cards)}</div>
  <p class="empty" id="empty" hidden>No entries match. Clear a filter or search for a different word.</p>
  <h2 id="profiles">Profiles</h2>
  <div class="grid">{profiles}</div>
  <h2 id="headlines">Headlines</h2>
  <ul class="plainlist">{heads}</ul>
  <h2 id="gaps">Open questions</h2>
  <p class="lede">Evidence the bank does not have yet. Answering these unlocks stronger bullets.</p>
  <ul class="plainlist">{gaps}</ul>
</main>
<script>
(() => {{
  const cards = [...document.querySelectorAll('#cards .card')];
  const q = document.getElementById('q'), cap = document.getElementById('cap');
  const btns = [...document.querySelectorAll('button.f[data-v]')];
  const grid = document.getElementById('cards'), sort = document.getElementById('sort');
  sort.addEventListener('click', () => {{  // by rating, or back to the order of the bank
    const on = sort.getAttribute('aria-pressed') !== 'true';
    sort.setAttribute('aria-pressed', String(on));
    [...cards].sort((a, b) => (on && b.dataset.rating - a.dataset.rating) || a.dataset.n - b.dataset.n).forEach(c => grid.appendChild(c));
  }});
  const count = document.getElementById('count'), empty = document.getElementById('empty');
  function apply() {{
    const term = q.value.trim().toLowerCase();
    const fits = btns.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.v);
    let shown = 0;
    for (const c of cards) {{
      const ok = (!term || c.dataset.search.includes(term))
        && (!cap.value || c.dataset.caps.split(' ').includes(cap.value))
        && (!fits.length || fits.some(f => c.dataset.fits.split(' ').includes(f)));
      c.hidden = !ok; if (ok) shown++;
    }}
    count.textContent = shown + ' of ' + cards.length + ' shown';
    empty.hidden = shown !== 0;
  }}
  btns.forEach(b => b.addEventListener('click', () => {{
    b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); apply();
  }}));
  q.addEventListener('input', apply); cap.addEventListener('change', apply); apply();
}})();
</script>
</body>
</html>
'''

# ---------- ranking against a job description ----------

def rank(bank, jd_text, top):
    jd = jd_text.lower()
    words = set(re.findall(r"[a-z0-9][a-z0-9+/.-]*", jd))
    cap_hits = {}
    caps = bank.d.get("taxonomy", {}).get("caps", {})
    for c, desc in caps.items():
        terms = [t for t in re.findall(r"[a-z0-9]+", desc.lower()) if len(t) > 3]
        cap_hits[c] = sum(1 for t in terms if t in words)
    results = []
    for a in bank.d["achievements"]:
        kw = [k for k in a.get("keywords", []) if k.lower() in jd]
        score = 3 * len(kw) + sum(cap_hits.get(c, 0) for c in a.get("caps", []))
        results.append((score, a["id"], kw, a.get("status"), a.get("rating", "?")))
    results.sort(reverse=True)
    print("Capability signal in the job description (term hits):")
    for c, h in sorted(cap_hits.items(), key=lambda x: -x[1]):
        print(f"  {c:24s} {h}")
    print(f"\nTop {top} entries:")
    for s, i, kw, st, rt in results[:top]:
        print(f"  {s:3d}  {i:24s} [{st}, {rt}/10]  matched: {', '.join(kw) or '-'}")
    weak = [c for c, h in cap_hits.items() if h >= 2 and not any(c in a.get("caps", []) and a.get("status") == "verified" for a in bank.d["achievements"])]
    if weak:
        print("\nCapabilities the job stresses with no verified evidence:", ", ".join(weak))

# ---------- bullet order ----------

def order_report(bank, recipes):
    """Each role of each recipe: its bullets in the order the build prints them, with their ratings. Flags a role
    whose groups keep the four strongest points from the first three places and the last. Returns how many."""
    rating = {a["id"]: a.get("rating", 0) for a in bank.d["achievements"]}
    flagged = 0
    for path in recipes:
        rec = load_yaml(path)
        print(pathlib.Path(path).stem)
        for spec in rec["roles"]:
            parts = ordered_groups(bank, spec)
            ids = [i for _, g in parts for i in g]
            if not ids:
                continue
            rs = [rating[i] for i in ids]
            ends = rs[:3] + rs[-1:] if len(rs) > 4 else rs[:1]
            ok = sorted(ends, reverse=True) == sorted(rs, reverse=True)[:len(ends)]
            flagged += not ok
            line = " | ".join(("" if g is None else f'{g["label"]}: ') + "  ".join(f"{rating[i]} {i}" for i in part) for g, part in parts)
            print(f"  {spec['id']:9s} {'     ' if ok else 'NOTE '}  {line}")
    return flagged

# ---------- lint ----------

def lint(bank, ws):
    problems = []
    roles = set(bank.d["roles"])
    for a in bank.d["achievements"]:
        for f in ("id", "i", "caps", "fits", "status"):
            if not a.get(f):
                problems.append(f"{a.get('id', '?')}: missing {f}")
        if not isinstance(a.get("rating"), int) or not 1 <= a["rating"] <= 10:
            problems.append(f"{a.get('id', '?')}: rating must be a whole number from 1 to 10")
        if a.get("role") and a["role"] not in roles:
            problems.append(f"{a['id']}: unknown role {a['role']}")
        if a.get("after"):
            t = bank.ach.get(a["after"])
            if not t or t.get("role") != a.get("role") or t.get("after"):
                problems.append(f"{a['id']}: after must name an entry of the same role that has no `after` of its own")
    for r in sorted((ws / "recipes").glob("*.yaml")):
        rec = load_yaml(r)
        for k, table in (("headline", "headlines"), ("profile", "profiles"), ("labels", "labels")):
            if rec.get(k) and rec[k] not in bank.d[table]:
                problems.append(f"{r.name}: unknown {k} {rec[k]}")
        if rec.get("figures", "charts") not in FIGURE_STYLES:
            problems.append(f"{r.name}: unknown figures style {rec['figures']}")
        for spec in rec.get("roles", []):
            if spec.get("scope") and not bank.d["roles"].get(spec["id"], {}).get(f'scope_{spec["scope"]}'):
                problems.append(f"{r.name}: role {spec['id']} has no scope_{spec['scope']}")
            ids = spec.get("items", []) + [i for g in spec.get("groups", []) for i in g["items"]]
            for i in ids:
                if i not in bank.ach:
                    problems.append(f"{r.name}: unknown achievement {i}")
        nids = {n["id"] for n in bank.d.get("numbers", [])}
        for key in ("numbers", "numbers_pane"):
            for i in rec.get(key, []) or []:
                if i not in nids:
                    problems.append(f"{r.name}: unknown number {i}")
        for s in rec.get("skills", []):
            if s not in bank.d["skills"]:
                problems.append(f"{r.name}: unknown skills line {s}")
    print("\n".join(problems) if problems else "Bank and recipes look consistent.")
    return not problems

# ---------- output ----------

def pdf_name(bank):
    """Every exported CV carries the same file name; its folder says which version and design it is."""
    return "-".join(bank.d["basics"]["name"].split()) + "-CV.pdf"

def build_one(bank, ws, out, recipe_path, pdf, designs=None, pdf_all=False, meas=None):
    """Build one version into <out>/<recipe>/. Returns its row for the index: id, name, default design, fit per design."""
    recipe = load_yaml(recipe_path)
    name = pathlib.Path(recipe_path).stem
    vdir = out / name
    vdir.mkdir(parents=True, exist_ok=True)
    m = build_model(bank, recipe, ws)
    css = page_css(ws)
    default = recipe.get("design") or ("plain" if recipe.get("style") == "plain" else "blueprint")
    wanted = designs or recipe.get("designs") or list(DESIGNS)
    if default not in wanted:
        wanted = [default] + wanted
    own = meas is None
    meas = meas or Measurer()
    blocks, notes, states, report = {}, {}, {}, []
    for d in wanted:
        md_, brk, over = best_break(m, css, d, recipe, meas, name)
        fits = over is None or all(o <= 2 for o in over)
        if fits or d == default:
            blocks[d] = DESIGNS[d](md_, brk)
        if not fits and d != default:
            notes[d] = f"does not fit {m['pages']} page{'s' if m['pages'] > 1 else ''}"
        states[d] = "unchecked" if over is None else ("fits" if fits else "OVERFLOWS " + ", ".join(f"p{i+1} +{o}px" for i, o in enumerate(over) if o > 2))
        split = len(md_["roles"]) > len(m["roles"])
        where = "" if brk is None or m["pages"] < 2 else (f", {md_['roles'][brk]['id']} continues on page 2" if split else f", page 2 starts after {m['roles'][brk]['id']}")
        report.append(f"  {d:10s} {states[d]}{where}")
    html_path = vdir / "index.html"
    html_path.write_text(assemble(m, css, blocks, default, notes, name), encoding="utf-8")
    print(f"{name}: {name}/index.html (default design: {default})")
    print("\n".join(report), flush=True)
    if meas.ok and (pdf or pdf_all):
        fname = pdf_name(bank)
        if pdf_all:  # the export is the full set: a design that stopped fitting must not leave its last PDF behind
            for old in vdir.glob(f"*/{fname}"):
                old.unlink()
        for d in (blocks if pdf_all else [default]):
            target = vdir / DESIGN_DIRS[d] / fname
            target.parent.mkdir(exist_ok=True)
            meas.pdf(html_path, target, d)
        for sub in vdir.iterdir():
            if sub.is_dir() and not any(sub.iterdir()):
                sub.rmdir()
    elif (pdf or pdf_all) and not meas.ok:
        print(f"  PDF skipped: {meas.reason}")
    if own:
        meas.close()
    return {"id": name, "name": recipe.get("name", name), "default": default, "states": states,
            "ok": not states[default].startswith("OVERFLOWS")}

INDEX_CSS = """
body { font: 15px/1.5 system-ui, sans-serif; margin: 2rem auto; max-width: 58rem; padding: 0 1rem; color: #1a1a1a; }
h1 { font-size: 1.4rem; margin: 0 0 .4rem; }
table { border-collapse: collapse; width: 100%; margin-top: 1.2rem; }
th, td { text-align: left; padding: .5rem .75rem; border-bottom: 1px solid #ddd; vertical-align: baseline; }
thead th { font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; color: #555; }
th small { display: block; font-weight: 400; color: #666; }
td span { color: #555; font-size: .9em; }
td.own a::before { content: "\\25CF\\00A0"; }
td.bad span { color: #a11; }
code { background: #f1f1f1; padding: .1em .35em; border-radius: 3px; }
"""

def render_index(bank, out, rows):
    """Home page of the output folder: every version, how each design fits, and its PDFs."""
    name, fname = esc(bank.d["basics"]["name"]), pdf_name(bank)
    cols = [d for d in DESIGN_DIRS if d in DESIGNS and any(d in r["states"] for r in rows)]
    def cell(r, d):
        state = r["states"].get(d)
        if state is None:
            return "<td>not built</td>"
        rel = f'{r["id"]}/{DESIGN_DIRS[d]}/{fname}'
        link = f'<a href="{esc(rel)}">PDF</a> ' if (out / rel).exists() else ""
        cls = " ".join(c for c, on in (("own", d == r["default"]), ("bad", state.startswith("OVERFLOWS"))) if on)
        return f'<td class="{cls}">{link}<span>{esc(state.lower())}</span></td>'
    body = "".join(
        f'<tr><th scope="row"><a href="{esc(r["id"])}/">{esc(r["name"])}</a><small>{esc(r["id"])}</small></th>'
        + "".join(cell(r, d) for d in cols) + "</tr>" for r in rows)
    heads = "".join(f"<th>{esc(DESIGN_DIRS[d])}</th>" for d in cols)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}: CV versions</title>
<style>{INDEX_CSS}</style>
</head>
<body>
<h1>{name}: CV versions</h1>
<p>Every PDF is named <code>{esc(fname)}</code>; its folder says which version and design it is. A dot marks the design a version was made for. See also the <a href="achievement-bank/">achievement bank</a>.</p>
<table>
<thead><tr><th>Version</th>{heads}</tr></thead>
<tbody>{body}</tbody>
</table>
</body>
</html>
'''

def write_site(bank, ws, out, rows):
    """The pages around the versions: the home page and the bank."""
    page = out / "achievement-bank" / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(render_bank(bank, ws), encoding="utf-8")
    (out / "index.html").write_text(render_index(bank, out, rows), encoding="utf-8")

def prune_versions(out, live):
    """Remove the folder of every version whose recipe is gone, so a retired CV cannot be sent by mistake."""
    for d in out.iterdir():
        page = d / "index.html"
        if d.is_dir() and d.name not in live and page.is_file() and f'content="{GENERATOR}' in page.read_text(encoding="utf-8")[:2000]:
            shutil.rmtree(d)
            print(f"removed {d.name}/: its recipe is gone", flush=True)

# ---------- live site ----------

# Added to pages by `serve` only, never written to disk: reload when a rebuild lands, show the error when one fails.
RELOAD_SNIPPET = """<script>
(() => {
  let seen = null;
  const bar = document.createElement('pre');
  bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;margin:0;padding:10px 14px;background:#7a1c1c;color:#fff;font:12px/1.4 ui-monospace,monospace;white-space:pre-wrap;z-index:99;display:none';
  document.body.appendChild(bar);
  setInterval(async () => {
    try {
      const s = await (await fetch('/__state', {cache: 'no-store'})).json();
      bar.textContent = s.error;
      bar.style.display = s.error ? 'block' : 'none';
      if (seen !== null && s.stamp !== seen) location.reload();
      seen = s.stamp;
    } catch (e) {}
  }, 1000);
})();
</script>"""

def serve(ws, out, port):
    """Build everything with PDFs, serve <out> on localhost, and rebuild whenever an input changes."""
    tool = pathlib.Path(__file__).resolve()
    design_dir = SKILL_DIR / "designs"
    recipe_dir = ws / "recipes"
    state = {"stamp": 0, "error": ""}
    rows = {}

    def inputs():
        files = [ws / "bank.yaml", tool, *recipe_dir.glob("*.yaml"), *(SKILL_DIR / "assets").glob("*.css"), *design_dir.glob("*.py")]
        files += [p for p in (ws / "assets").rglob("*") if p.is_file()]
        return {p: p.stat().st_mtime_ns for p in files if p.exists()}

    def rebuild(recipes=None):
        """Everything, or only the given recipes. A failed build keeps the last good output and reports the error."""
        try:
            bank = Bank(ws / "bank.yaml")
            meas = Measurer()
            try:
                for r in recipes or sorted(recipe_dir.glob("*.yaml")):
                    row = build_one(bank, ws, out, r, True, None, True, meas)
                    rows[row["id"]] = row
            finally:
                meas.close()
            live = {p.stem for p in recipe_dir.glob("*.yaml")}
            for gone in set(rows) - live:
                del rows[gone]
            prune_versions(out, live)
            write_site(bank, ws, out, [rows[k] for k in sorted(rows)])
            state["error"] = ""
        except Exception:
            state["error"] = traceback.format_exc(limit=4)
            print(state["error"], flush=True)
        state["stamp"] += 1
        print(f"build {state['stamp']} {'failed' if state['error'] else 'done'}", flush=True)

    def watch():
        seen = inputs()
        rebuild()
        while True:
            time.sleep(0.5)
            if inputs() == seen:
                continue
            time.sleep(0.3)  # let the editor finish writing
            now = inputs()
            changed = {p for p in now.keys() | seen.keys() if now.get(p) != seen.get(p)}
            seen = now
            code = {p for p in changed if p == tool or p.parent == design_dir}  # the tool and designs of your own are code: restart
            if code:
                try:
                    for p in code:
                        if p.exists():
                            compile(p.read_text(encoding="utf-8"), str(p), "exec")
                except SyntaxError:
                    state["error"] = traceback.format_exc(limit=0)
                    state["stamp"] += 1
                    continue
                print("tool changed: restarting", flush=True)
                os.execv(sys.executable, [sys.executable] + sys.argv)
            only_recipes = all(p.parent == recipe_dir and p.exists() for p in changed)
            rebuild(sorted(changed) if only_recipes else None)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(out), **kwargs)

        def log_message(self, *args):  # the build log is the useful output
            pass

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def _send(self, body, ctype):
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/__state":
                return self._send(json.dumps(state).encode(), "application/json")
            f = pathlib.Path(self.translate_path(self.path))
            if f.is_dir() and path.endswith("/"):
                f = f / "index.html"
            if f.suffix == ".html" and f.is_file():
                head, sep, tail = f.read_bytes().rpartition(b"</body>")
                return self._send(head + RELOAD_SNIPPET.encode() + sep + tail, "text/html; charset=utf-8")
            super().do_GET()

    out.mkdir(parents=True, exist_ok=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"serving {out} at http://localhost:{port}/", flush=True)
    threading.Thread(target=watch, daemon=True).start()
    server.serve_forever()

# ---------- CLI ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["cv", "all", "serve", "bank", "rank", "order", "lint"])
    ap.add_argument("recipe", nargs="?")
    ap.add_argument("--workspace", default=".")
    ap.add_argument("--out", help="output folder (default: <workspace>/out)")
    ap.add_argument("--pdf", action="store_true", help="export a PDF of the default design")
    ap.add_argument("--pdf-all", action="store_true", help="export a PDF for every design that fits")
    ap.add_argument("--designs", help="comma-separated designs to include (default: all)")
    ap.add_argument("--port", type=int, default=8765, help="port for serve (default: 8765)")
    ap.add_argument("--jd")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    ws = pathlib.Path(a.workspace).resolve()
    out = pathlib.Path(a.out).resolve() if a.out else ws / "out"
    if a.cmd == "serve":
        return serve(ws, out, a.port)
    bank = Bank(ws / "bank.yaml")
    designs = [d.strip() for d in a.designs.split(",")] if a.designs else None
    if designs:
        bad = [d for d in designs if d not in DESIGNS]
        if bad:
            sys.exit(f"unknown design(s): {', '.join(bad)}; choose from {', '.join(DESIGNS)}")
    if a.cmd == "cv":
        if not a.recipe:
            sys.exit("give a recipe path")
        sys.exit(0 if build_one(bank, ws, out, a.recipe, a.pdf, designs, a.pdf_all)["ok"] else 2)
    if a.cmd == "all":
        meas = Measurer()
        rows = [build_one(bank, ws, out, r, a.pdf, designs, a.pdf_all, meas) for r in sorted((ws / "recipes").glob("*.yaml"))]
        meas.close()
        prune_versions(out, {r["id"] for r in rows})
        write_site(bank, ws, out, rows)
        sys.exit(0 if all(r["ok"] for r in rows) else 2)
    if a.cmd == "bank":
        write_site(bank, ws, out, [])
        print(f"wrote {out / 'achievement-bank' / 'index.html'}")
    if a.cmd == "rank":
        if not a.jd:
            sys.exit("give --jd <file>")
        rank(bank, pathlib.Path(a.jd).read_text(encoding="utf-8"), a.top)
    if a.cmd == "order":
        off = order_report(bank, [a.recipe] if a.recipe else sorted((ws / "recipes").glob("*.yaml")))
        print(f"\n{off} role(s) where groups, or a bullet that follows another, keep a strong point from the opening"
              " or the close." if off else "\nIn every role the strongest points open and close.")
    if a.cmd == "lint":
        sys.exit(0 if lint(bank, ws) else 1)

if __name__ == "__main__":
    main()
