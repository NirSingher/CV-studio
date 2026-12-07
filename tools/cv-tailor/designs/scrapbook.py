"""Scrapbook: a taped polaroid of the portrait, "Hello! I’m", the name in multicolour hand lettering, jobs in the main
column and a side column on the right. Styles: assets/scrapbook.css."""

NAME_COLOURS = ["var(--sb-coral)", "var(--sb-blue-2)", "var(--sb-ochre)", "var(--sb-green)", "var(--sb-pink)"]
HELLO = "Hello! I’m"


def register(cv):
    cv.add_design(
        "scrapbook", "Scrapbook: taped polaroid, hand-lettered name",
        lambda m, brk: design(cv, m, brk),
        fonts=[("Poppins", "600", "poppins-600.woff2"), ("Poppins", "700", "poppins-700.woff2"),
               ("DM Mono", "400", "dm-mono-400.woff2")])


def _name(cv, m):
    """The name as multicolour outlines over a text copy (for screen readers and PDF parsers); plain text without a name font."""
    name = cv.esc(m["b"]["name"])
    font = m["fonts"].get("caveat-brush")
    if not font:
        return f'<h1 class="sb-name">{name}</h1>'
    svg, _ = cv.name_svg(font["path"], [m["b"]["name"]], angle=-4, jitter=0.8, colors=NAME_COLOURS,
                         attrs='class="sb-name-art"')
    return f'<h1 class="sb-name"><span class="name-text">{name}</span>{svg}</h1>'


def design(cv, m, brk):
    L = m["labels"]
    first, second = cv._split(m, brk)

    def sec(label, body, hid, cls=""):
        return (f'<section class="sb-sec {cls}" aria-labelledby="{hid}"><h2 class="sb-h" id="{hid}"><span>{label}</span></h2>'
                f'{body}</section>')

    def exp(rs, hid, cont=False):
        if not rs:
            return ""
        label = cv.esc(L["experience"]) + (' <span class="sb-cont">continued</span>' if cont else "")
        return sec(label, "".join(cv._role_box(r) for r in rs), hid)

    avatar = cv._avatar(m, "sb-photo")
    polaroid = f'<figure class="sb-polaroid"><span class="sb-tape"></span>{avatar}</figure>' if avatar else ""
    status = f'<p class="sb-status">{m["status"]}</p>' if m["status"] else ""
    head = (f'<header class="sb-head{"" if avatar else " no-photo"}">{polaroid}'
            f'<p class="sb-hello">{HELLO}</p>{_name(cv, m)}'
            f'<div class="sb-intro"><p class="sb-title">{m["headline"]}</p><p class="sb-profile">{m["profile"]}</p>{status}</div>'
            f'<div class="sb-contact"><p class="sb-chip">Contact info</p><p class="contact">{m["contact"]}</p></div></header>')

    def aside(*parts):
        return f'<aside class="sb-side">{"".join(parts)}</aside>'

    skills = sec(cv.esc(L["skills"]), f'<dl class="sb-facts">{cv._fact_rows(m["skills"])}</dl>', "sb-h-skills") if m["skills"] else ""
    edu = sec(cv.esc(L["education"]), f'<div class="sb-edu">{cv._edu(m)}</div>', "sb-h-edu")
    nums = sec("By the numbers", '<ul class="sb-nums">' + "".join(
        f'<li><span class="v">{v}</span> <span class="l">{l}</span></li>' for v, l in m["numbers"]) + "</ul>",
        "sb-h-nums") if m["numbers"] else ""
    extras = "".join(sec(cv.esc(k), f"<p>{v}</p>", f"sb-h-x{i}") for i, (k, v) in enumerate(m["extras"]))

    def cols(main, side, cls=""):
        return f'<div class="sb-cols{cls}"><div class="sb-main">{main}</div>{side}</div>'

    if m["pages"] < 2:
        return [head + cols(exp(first, "sb-h-exp"), aside(edu, skills, nums, extras))]
    return [head + cols(exp(first, "sb-h-exp"), aside(edu, skills)) + cv._foot(m, 1),
            cols(exp(second, "sb-h-exp2", cont=True), aside(nums, extras), "") + cv._foot(m, 2)]
