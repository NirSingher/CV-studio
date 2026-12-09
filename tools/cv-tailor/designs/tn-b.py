"""Tall name: upward lettering, a framed contact column and an optional figures panel."""

import math
import random


def register(cv):
    cv.add_design("tn-b", "Tall name", lambda m, brk: design(cv, m, brk), folder="tall-name")


def _live_line(seed, base, start, end, amplitude, n=36):
    """Deterministic illustrative drift, pinned at both endpoints."""
    rng = random.Random(seed)
    drift, points = 0.0, []
    for i in range(n):
        t = i / (n - 1)
        drift = 0.55 * drift + rng.uniform(-1, 1)
        pin = min(1.0, i / 3, (n - 1 - i) / 3)
        points.append((start + t * (end - start), min(29, max(3.5, base(t) + drift * amplitude(t) * pin))))
    commands = [f"M{points[0][0]:.1f} {points[0][1]:.1f}"]
    for i, (x, y) in enumerate(points[:-1]):
        px, py = points[max(i - 1, 0)]
        nx, ny = points[i + 1]
        qx, qy = points[min(i + 2, n - 1)]
        commands.append(f"C{x + (nx - px) / 6:.1f} {y + (ny - py) / 6:.1f} "
                        f"{nx - (qx - x) / 6:.1f} {ny - (qy - y) / 6:.1f} {nx:.1f} {ny:.1f}")
    return " ".join(commands)


def _chart(cv, c, seed):
    if not c:
        return ""
    head = '<svg class="tn-chart" viewBox="0 0 120 32" aria-hidden="true" focusable="false">'
    kind = c.get("type")
    if kind == "ring":
        pct = min(100, max(0, float(c["pct"])))
        arc = "M5 26 A15 15 0 0 1 35 26"
        return (head + f'<path class="track" d="{arc}"/><path class="gauge" d="{arc}" '
                f'pathLength="100" stroke-dasharray="{pct:g} 100"/>'
                f'<text x="5" y="32" text-anchor="middle">0</text><text x="35" y="32" text-anchor="middle">100</text>'
                f'<text x="42" y="27" class="end">{pct:g}%</text></svg>')
    if kind not in ("step", "growth"):
        return ""

    x0, x1 = 3, 90
    start_label, end_label = "", ""
    if kind == "step":
        a, b = float(c["a"]), float(c["b"])
        span = abs(b - a) or 1
        low = min(a, b) - 0.55 * span
        extent = max(a, b) + 0.12 * span - low
        ya, yb = (27 - (v - low) / extent * 20 for v in (a, b))
        event = 50
        if seed is not None:
            def ramp(t):
                return 1 / (1 + math.exp(-(x0 + t * (x1 - x0) - event - 3) / 3.2))
            r0, r1 = ramp(0), ramp(1)
            line = _live_line(seed, lambda t: ya + (yb - ya) * (ramp(t) - r0) / (r1 - r0), x0, x1, lambda t: 1.7)
        else:
            line = f"M{x0} {ya:.1f} L42 {ya:.1f} C49 {ya:.1f} 51 {yb:.1f} 58 {yb:.1f} L{x1} {yb:.1f}"
        guides = f'<line class="event" x1="{event}" y1="3" x2="{event}" y2="30"/>'
        if c.get("event"):
            pos, anchor = (event - 2, "end") if b >= a else (event + 2, "start")
            guides += f'<text x="{pos}" y="5.5" class="event-label" text-anchor="{anchor}">{cv.esc(c["event"])}</text>'
        if c.get("al"):
            start_label = f'<text x="{x0}" y="{ya - 3:.1f}">{cv.esc(c["al"])}</text>'
    else:
        ya, yb = 28, 6
        line = (_live_line(seed, lambda t: ya + (yb - ya) * t ** 2.2, x0, x1, lambda t: 0.3 + 1.5 * t)
                if seed is not None else f"M{x0} {ya} C49 27 64 18 {x1} {yb}")
        guides = ""
        if c.get("start"):
            start_label = f'<text x="{x0}" y="7">{cv.esc(c["start"])}</text>'
        if c.get("end"):
            end_label = f'<text x="{x1 + 4}" y="{yb + 11}">{cv.esc(c["end"])}</text>'
    grid = '<path class="grid" d="M2 9H118 M2 17H118 M2 25H118"/>'
    return (head + grid + f'<path class="area" d="{line} L{x1} 30 L{x0} 30 Z"/>{guides}'
            f'<path class="trace" d="{line}"/><circle cx="{x1}" cy="{yb:.1f}" r="2.2"/>'
            f'{start_label}<text x="{x1 + 4}" y="{yb + 2.6:.1f}" class="end">{cv.esc(c.get("bl", ""))}</text>{end_label}</svg>')


def _figures(cv, m):
    if not m["figures"]:
        return ""
    style = m["figures_style"]
    cards, has_curve = [], False
    for f in m["figures"][:8]:
        chart = ""
        if style != "plain":
            chart = _chart(cv, f["chart"], f["id"] if style == "live" else None)
            has_curve |= bool(chart and f["chart"]["type"] in ("step", "growth"))
        cards.append(f'<div class="tn-card"><p class="tn-source">{f["company"]}</p>'
                     f'<p class="tn-value">{f["value"]}</p><p class="tn-label">{f["label"]}</p>{chart}</div>')
    note = ('<p class="tn-note">Curves are illustrative; only the labelled values are data.</p>'
            if style == "live" and has_curve else "")
    region = ' data-scroll-region="Figures; scroll horizontally for more"' if style != "plain" else ""
    return ('<section class="tn-figures" aria-labelledby="tn-h-fig"><h2 id="tn-h-fig" class="tn-h">In figures</h2>'
            f'<div class="tn-fig-grid tn-fig-{cv.esc(style)}"{region}>{"".join(cards)}</div>{note}</section>')


def _mast(cv, m):
    # The same two text runs read upward on paper and horizontally on narrow screens.
    parts = m["b"]["name"].split(maxsplit=1)
    text = " ".join(f"<span>{cv.esc(part)}</span>" for part in parts)
    name = f'<h1 class="tn-name">{text}</h1>'
    avatar = cv._avatar(m, "tn-avatar")
    photo = f'<figure class="tn-photo">{avatar}</figure>' if avatar else ""
    # Fit the lettering to the length of the longer name run, without font metrics or special cases.
    size = min(48, 235 / max(map(len, parts)))
    status = f'<p class="tn-status">{m["status"]}</p>' if m["status"] else ""
    contacts = "".join(f"<li>{item}</li>" for item in m["contact_items"])
    return (f'<header class="tn-intro"><div class="tn-lettering" style="--tn-name-size:{size:.2f}pt">{name}{photo}</div>'
            f'<div class="tn-statement"><p class="tn-headline">{m["headline"]}</p><p class="tn-profile">{m["profile"]}</p>{status}</div>'
            f'<ul class="tn-contact" aria-label="Contact information">{contacts}</ul></header>')


def _experience(cv, m, roles, page):
    if not roles:
        return ""
    label = cv.esc(m["labels"]["experience"]) + (' <span class="tn-cont-label">continued</span>' if page == 2 else "")
    jobs = []
    for r in roles:
        if r["cont"]:
            head = f'<h3><span class="tn-company">{r["company"]}</span> continued</h3>'
        else:
            head = (f'<h3><span class="tn-company">{cv._co(r)}</span>, {r["title"]}</h3>'
                    f'<p class="tn-when">[{r["span"]}]</p>')
        jobs.append(f'<article class="tn-role{" cont" if r["cont"] else ""}"><header class="tn-rhead">{head}</header>'
                    f'{cv._ctx(r, "tn")}{r["body"]}</article>')
    return (f'<section class="tn-exp" aria-labelledby="tn-h-exp{page}"><h2 id="tn-h-exp{page}" class="tn-h">{label}</h2>'
            f'{"".join(jobs)}</section>')


def _details(cv, m):
    labels = m["labels"]
    sections = []
    if m["skills_short"] or m["skills"]:
        sections.append((labels["skills"], cv._sidebar_skills(m, "tn-list", "tn-skill-facts")))
    if m["education"]:
        sections.append((labels["education"], f'<div class="tn-education">{cv._edu(m)}</div>'))
    sections.extend((label, f"<p>{value}</p>") for label, value in m["extras"])
    return '<aside class="tn-details">' + "".join(
        f'<section aria-labelledby="tn-h-detail{i}"><h2 id="tn-h-detail{i}">{cv.esc(label)}</h2>{body}</section>'
        for i, (label, body) in enumerate(sections)) + "</aside>"


def design(cv, m, brk):
    first, second = cv._split(m, brk)
    p1 = f'<div class="tn-start">{_mast(cv, m)}{_experience(cv, m, first, 1)}</div>'
    figures, details = _figures(cv, m), _details(cv, m)
    if m["pages"] < 2:
        return [p1 + f'<div class="tn-next tn-single">{figures}{details}</div>']
    p2 = f'<div class="tn-next">{_experience(cv, m, second, 2)}{figures}{details}</div>'
    return [p1 + cv._foot(m, 1), p2 + cv._foot(m, 2)]
