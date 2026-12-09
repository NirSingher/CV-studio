#!/usr/bin/env python3
"""Check, build and review cover letters written from the cv-tailor achievement bank.

Workspace (the cv-tailor workspace, e.g. bank/):
  bank.yaml                achievements, stories, views (motivations among them), letter (logistics, sign_off, never), basics, roles
  jobs/<job>.md            the posting a letter answers
  recipes/<recipe>.yaml    the CV version sent with it
  letters/<slug>.md        one letter: front matter (its market among it), then paragraphs, each ending in <!-- src: ids -->

Output (--out, default <workspace>/out/letters), one folder per letter:
  <slug>/index.html, <slug>/<First>-<Last>-Cover-Letter.pdf and .txt   the letter to send or paste
  <slug>/review/rubric.md, cv.md              round 0: the reviewer's rubric and the CV read alone, shared by every run
  <slug>/review/run-R/round-N.txt             what round N's two reviewers read
  <slug>/review/run-R/round-N-a.md, -b.md     their notes and scores, averaged per round (run 1 had one reviewer: round-N.md)
  <slug>/review/run-R/round-N.source.md       the letter's source at round N, to restore the best round

Commands:
  letter.py check  letters/x.md                         errors (exit 1) and warnings for one letter
  letter.py build  letters/x.md [--round N] [--run R]   check, then write the txt, html and pdf; --round N also
                                                        saves what round N's reviewers read, and the source
  letter.py brief  rubric letters/x.md                  the rubric brief, paths filled in
  letter.py brief  score letters/x.md --round N --reviewer a|b [--run R]   the scoring brief for one of round N's two
  letter.py rounds letters/x.md [--run R]               scores per round (two reviewers averaged, less the penalty for
                                                        lines repeated from the CV), the best round, whether it is
                                                        good enough, and its path to 100
  letter.py lint                                        the bank's stories, views and letter section, and every letter

A run is up to five rounds. Start run 2 after the candidate’s answers change the bank; the rubric stays. --run defaults to 1
(build, brief) or the latest run (rounds). bank.yaml → letter sets good_enough, cv_lines_free and cv_line_penalty;
the yaml block in references/markets.md sets each market's default form, its length and its motivation's share of the score.

--cvs is the CV output folder (default <workspace>/out); the reviewer reads <cvs>/<recipe>/<design>/<Name>-CV.pdf.
Requires PyYAML. The PDF and the one-page check use Playwright; without it the txt and html are still written.
"""
import argparse, base64, functools, html, json, math, pathlib, re, shlex, sys

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install pyyaml")

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
REVIEWER = SKILL_DIR / "references" / "reviewer.md"
CSS_PATH = SKILL_DIR / "assets" / "letter.css"
MARKETS_PATH = SKILL_DIR / "references" / "markets.md"
MOTIVATION_FLOOR = 3  # as for craft: a letter is good enough only with a motivation scored this or more
MAX_ROUNDS = 5
REVIEWERS = ("a", "b")  # every round is read by two fresh reviewers and their scores are averaged
REVIEW_RE = re.compile(r"round-(\d+)(?:-([a-z]))?\.md")
VERDICTS = ["reject", "hold", "interview", "interview-immediately"]
CRAFT = ["hook", "evidence", "adds", "direct", "together", "for-them", "practical", "brief"]
VARIANTS = ("i", "we", "consulting", "deployed", "technical")
STORY_TEXT = ("situation", "call", "with", "result", "shows")
CV_DESIGNS = ("plain", "tall-name", "newspaper")  # the reviewer reads plain first: its text survives extraction

# Refused: stock openings and closes, hype, self-given labels. Matched on lower case with straight apostrophes.
BANNED = {
    "i am writing": "stock opening: start with the reason for this company and role",
    "i'm writing": "stock opening: start with the reason for this company and role",
    "dear sir": "formal salutation: use a name or the team",
    "madam": "formal salutation: use a name or the team",
    "to whom it may concern": "formal salutation: use a name or the team",
    "passionate": "hype: show it with evidence",
    "passion for": "hype: show it with evidence",
    "visionary": "hype", "rockstar": "hype", "rock star": "hype", "ninja": "hype", "guru": "hype",
    "thought leader": "self-given label",
    "world-class": "superlative", "world class": "superlative",
    "best-in-class": "superlative", "best in class": "superlative",
    "cutting-edge": "buzzword", "cutting edge": "buzzword",
    "game-changer": "buzzword", "game changer": "buzzword", "game-changing": "buzzword",
    "revolutionary": "buzzword", "revolutionise": "buzzword", "revolutionize": "buzzword",
    "disruptive": "buzzword", "synergy": "buzzword", "synergies": "buzzword",
    "dream job": "about the candidate, not the team", "dream company": "about the candidate, not the team",
    "perfect fit": "the reader decides fit", "great fit": "the reader decides fit",
    "perfect candidate": "the reader decides fit", "ideal candidate": "the reader decides fit",
    "unique opportunity": "generic", "innovative culture": "generic: name something specific",
    "great opportunity": "generic: say what draws the candidate to this team", "exciting opportunity": "generic: say what draws the candidate to this team",
    "excited to apply": "enthusiasm, not a reason: give the candidate’s reason", "resonates with me": "a feeling, not a reason: say what and why",
    "always admired": "flattery, not a reason",
    "hard-working": "self-given adjective", "hardworking": "self-given adjective",
    "self-starter": "self-given adjective", "go-getter": "self-given adjective", "team player": "self-given adjective",
    "results-driven": "self-given adjective", "detail-oriented": "self-given adjective",
    "outside the box": "cliché", "out of the box": "cliché",
    "track record": "a claim: show the record",
    "i would be honoured": "grovelling close", "i would be honored": "grovelling close",
    "thank you for your time and consideration": "grovelling close", "thank you for considering": "grovelling close",
    "i hope to hear": "grovelling close", "i would welcome the opportunity": "grovelling close",
    "single-handedly": "lone hero: name the collaborators", "singlehandedly": "lone hero: name the collaborators",
}
# Warned: weak or vague words the reviewer will discount.
WEAK = ["i believe", "i think", "i feel", "i am confident", "i'm confident", "very", "really", "extremely", "highly",
        "incredibly", "excellent", "exceptional", "amazing", "outstanding", "strong", "excited", "thrilled",
        "leverage", "utilise", "utilize", "spearheaded", "leader", "expert", "seamless", "robust", "deeply",
        "i look forward to hearing"]

NUMBER_WORDS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split()) if i >= 2}
NUMBER_WORDS.update(thirty="30", forty="40", fifty="50", sixty="60", seventy="70", eighty="80", ninety="90",
                    hundred="100", thousand="1000", million="1000000", dozen="12")
MULTIPLIERS = {
    "doubled": ("doubled", "2x", "twice"), "twice": ("twice", "doubled", "2x"),
    "tripled": ("tripled", "3x", "three times", "threefold"), "threefold": ("threefold", "tripled", "3x"),
    "quadrupled": ("quadrupled", "4x", "four times", "fourfold"), "fourfold": ("fourfold", "quadrupled", "4x"),
    "fivefold": ("fivefold", "5x", "five times"), "tenfold": ("tenfold", "10x", "ten times"),
    "halved": ("halved", "half", "50%"),
}
NUM_RE = re.compile(r"\d+(?:[.,]\d+)*(?:%|x\b)?")  # 4x is not 4%: a figure keeps its unit

# ---------- loading ----------

def load_yaml(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)

@functools.cache
def norms():
    """The forms and markets from the yaml block in references/markets.md, next to the prose that explains them."""
    m = re.search(r"```yaml\n(.*?)\n```", MARKETS_PATH.read_text(encoding="utf-8"), re.S)
    if not m:
        sys.exit(f"{MARKETS_PATH}: no yaml block with forms and markets")
    return yaml.safe_load(m.group(1))

def market(front):
    """The market a letter is read in (its `market` key), or None when it names none or one the table lacks."""
    return norms()["markets"].get(str(front.get("market") or "").lower())

def form(front):
    """The letter's form: its own `form`, else its market's; a round saved before markets were set is a letter."""
    return front.get("form") or (market(front) or {}).get("form") or "letter"

def motivation_share(front):
    """M: the share of the letter score, out of 100, its motivation carries in its market."""
    return (market(front) or {}).get("motivation", 0)

def plain(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(s or ""))

def lower(s):
    return plain(s).replace("’", "'").replace("‘", "'").lower()

class Bank:
    def __init__(self, ws):
        self.ws = ws
        self.d = load_yaml(ws / "bank.yaml")
        self.ach = {a["id"]: a for a in self.d.get("achievements", [])}
        self.stories = {s["id"]: s for s in self.d.get("stories", []) or []}
        self.views = {v["id"]: v for v in self.d.get("views", []) or []}
        self.letter = self.d.get("letter") or {}

    def role_text(self, key):
        r = self.d["roles"].get(key) or {}
        parts = [r.get("company"), r.get("note"), r.get("title"), " ".join(r.get("dates") or [])]
        parts += [v for k, v in r.items() if k.startswith(("context", "scope"))]
        return " ".join(str(p) for p in parts if p)

    def ach_text(self, a):
        parts = [a.get(v) for v in VARIANTS]
        if isinstance(a.get("aod"), dict):
            parts += list(a["aod"].values())
        return " ".join(plain(p) for p in parts if p) + " " + self.role_text(a.get("role"))

    def story_text(self, s):
        own = " ".join(str(s.get(f) or "") for f in STORY_TEXT)
        return own + " " + " ".join(self.ach_text(self.ach[i]) for i in s.get("entries", []) if i in self.ach)

    def logistics_text(self):
        b = self.d["basics"]
        vals = [v for v in (self.letter.get("logistics") or {}).values() if v]
        return " ".join(str(v) for v in vals + [b.get("location"), b.get("work_auth"), b.get("languages")] if v)

def read_letter(path):
    raw = pathlib.Path(path).read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        sys.exit(f"{path}: no front matter (--- ... ---)")
    front = yaml.safe_load(m.group(1)) or {}
    paras, problems = [], []
    for block in re.split(r"\n\s*\n", m.group(2).strip()):
        srcs = []
        for s in re.findall(r"<!--\s*src:(.*?)-->", block, re.S):
            srcs += [x for x in re.split(r"[,\s]+", s.strip()) if x]
        text = " ".join(re.sub(r"<!--.*?-->", "", block, flags=re.S).split())
        if text:
            paras.append({"text": text, "src": srcs})
        elif srcs:
            problems.append("a src comment stands alone: keep it inside its paragraph, with no blank line before it")
    return front, paras, problems

def job_title(job_text):
    """The posting's title from its front matter."""
    m = re.match(r"^---\n(.*?)\n---", job_text, re.S)
    return str((yaml.safe_load(m.group(1)) or {}).get("title", "")) if m else ""

def resolve(bank, front, job_text, sid):
    """The text a source id stands for, or an error. Only verified entries, stories and views can be cited."""
    facts = {f.get("id"): f for f in front.get("facts") or []}
    if sid == "job":
        return job_text, None
    if sid == "logistics":
        return bank.logistics_text(), None
    if sid == "basics":
        b = bank.d["basics"]
        return " ".join([b.get("location", ""), b.get("languages", "")] + [" ".join(e.values()) for e in b.get("education", [])]), None
    kind, _, key = sid.partition(":")
    if key:
        if kind == "fact":
            return (facts[key].get("fact", ""), None) if key in facts else ("", f"no fact `{key}` in the front matter")
        if kind == "profile":
            p = bank.d.get("profiles", {}).get(key)
            return (plain(p["text"]), None) if p else ("", f"unknown profile `{key}`")
        if kind == "role":
            return (bank.role_text(key), None) if key in bank.d["roles"] else ("", f"unknown role `{key}`")
        return "", f"unknown source kind `{kind}:`"
    for table, text in ((bank.ach, bank.ach_text), (bank.stories, bank.story_text), (bank.views, lambda v: v.get("text", ""))):
        if sid in table:
            item = table[sid]
            if item.get("status") != "verified":
                return "", f"`{sid}` is {item.get('status', 'unrated')}: only verified entries can be cited"
            return text(item), None
    return "", f"unknown source `{sid}`"

def untraced(text, source):
    """Figures in `text` that `source` does not state: digits, number words (two to twenty, tens) and multipliers."""
    src = lower(source)
    src_nums = {n.replace(",", "") for n in NUM_RE.findall(src)}
    src_words = set(re.findall(r"[a-z0-9%]+", src))
    out = []
    for n in NUM_RE.findall(lower(text)):
        if n.replace(",", "") not in src_nums:
            out.append(n)
    for w in re.findall(r"[a-z]+", lower(text)):
        if w in NUMBER_WORDS and w not in src_words and NUMBER_WORDS[w] not in src_nums:
            out.append(w)
        elif w in MULTIPLIERS and not any(re.search(rf"(?<![\w]){re.escape(f)}(?![\w])", src) for f in MULTIPLIERS[w]):
            out.append(w)
    return out

def ngrams(text, n=8):
    w = re.findall(r"[a-z0-9]+", lower(text))
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

# ---------- check ----------

def word_range(front):
    """The form's words (the market sets the default form); a form's own limit (`words`) wins."""
    forms = norms()["forms"]
    return front.get("words") or forms.get(form(front), forms["letter"])["words"]

def word_count(text):
    return len([w for w in text.split() if re.search(r"\w", w)])

def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9“‘(])", text) if s]

def cv_lines(bank, recipe):
    """The lines of the CV version a letter goes with: the headline, each profile sentence, each role's scope and
    context, each bullet in the recipe's voice and each skills line."""
    p = bank.ws / "recipes" / f"{recipe}.yaml"
    if not recipe or not p.is_file():
        return []
    rec = load_yaml(p)
    voice = rec.get("voice", "i")
    out = []
    if rec.get("headline") in bank.d.get("headlines", {}):
        out.append(("headline", bank.d["headlines"][rec["headline"]]))
    profile = (bank.d.get("profiles", {}).get(rec.get("profile")) or {}).get("text", "")
    out += [(f"profile {i}", s) for i, s in enumerate(sentences(plain(profile)), 1)]
    for spec in rec.get("roles", []):
        role = bank.d["roles"].get(spec["id"], {})
        scope = role.get(f"scope_{spec['scope']}") if spec.get("scope") else role.get("scope")
        context = None if spec.get("hide_context") else role.get("context")
        out += [(f"{spec['id']} {k}", t) for k, t in (("scope", scope), ("context", context)) if t]
        for i in spec.get("items", []) + [i for g in spec.get("groups", []) for i in g.get("items", [])]:
            a = bank.ach.get(i) or {}
            t = a.get("aod") if voice == "aod" else (a.get(voice) or a.get("i"))
            t = " ".join(str(v) for v in t.values()) if isinstance(t, dict) else t
            if t:
                out.append((i, plain(t)))
    for k in rec.get("skills") or []:
        if k in bank.d.get("skills", {}):
            out.append((f"skills {k}", bank.d["skills"][k].get("text", "")))
    return out

def cv_repeats(text, lines):
    """The CV lines the text repeats: eight words in a row from the same line."""
    grams = ngrams(text)
    return [label for label, t in lines if grams & ngrams(t)]

def repeat_penalty(bank, n):
    free, per = bank.letter.get("cv_lines_free", 3), bank.letter.get("cv_line_penalty", 5)
    return max(0, n - free) * per

def check(bank, path):
    """Returns (errors, warnings, letter model)."""
    front, paras, errs = read_letter(path)
    warns = []
    ws = bank.ws
    for k in ("job", "recipe", "company", "to"):
        if not front.get(k):
            errs.append(f"front matter: `{k}` is missing")
    job = ws / "jobs" / f"{front.get('job')}.md"
    job_text = job.read_text(encoding="utf-8") if job.is_file() else ""
    if front.get("job") and not job.is_file():
        errs.append(f"front matter: no posting at {job}")
    if front.get("recipe") and not (ws / "recipes" / f"{front['recipe']}.yaml").is_file():
        errs.append(f"front matter: no recipe {front['recipe']} (build the CV version first: cv-tailor Workflow A)")
    for f in front.get("facts") or []:
        if not (f.get("id") and f.get("fact") and str(f.get("source", "")).startswith("http") and f.get("checked")):
            errs.append(f"front matter: fact {f.get('id', '?')} needs id, fact, an http source and the date it was checked")
    forms = norms()["forms"]
    if not market(front):
        errs.append(f"front matter: `market` is {front.get('market')!r}: give where the job is, one of {', '.join(norms()['markets'])}"
                    " (references/markets.md; a market not listed is researched and added there first)")
    fm = form(front)
    if fm not in forms:
        errs.append(f"front matter: form `{fm}` is not one of {', '.join(forms)}")
        fm = "letter"
    lo, hi = word_range(front)
    body = " ".join(p["text"] for p in paras)
    words = word_count(body)
    if not lo <= words <= hi:
        errs.append(f"{words} words: keep the body of this {fm} between {lo} and {hi}")
    if not paras:
        errs.append("no paragraphs")
    whole = lower(" ".join([str(front.get("to", "")), body]))
    for phrase, why in BANNED.items():
        if re.search(rf"(?<![\w-]){re.escape(phrase)}(?![\w-])", whole):
            errs.append(f"“{phrase}”: {why}")
    for phrase in bank.letter.get("never") or []:
        if lower(phrase) in whole:
            errs.append(f"“{phrase}” is on the bank’s never list (letter.never)")
    for phrase in WEAK:
        if re.search(rf"(?<![\w-]){re.escape(phrase)}(?![\w-])", whole):
            warns.append(f"“{phrase}”: weak or vague; the reviewer will discount it")
    if re.search(r"['\"]", " ".join([str(front.get("to", "")), body])):
        errs.append("straight quotes or apostrophes: use ’ “ ”")
    lines = cv_lines(bank, front.get("recipe"))
    repeats = {}
    for n, p in enumerate(paras, 1):
        if not p["src"]:
            errs.append(f"paragraph {n}: no <!-- src: ... --> comment; cite what every fact in it rests on")
        source = []
        for sid in p["src"]:
            text, problem = resolve(bank, front, job_text, sid)
            if problem:
                errs.append(f"paragraph {n}: {problem}")
            source.append(text)
        if p["src"]:
            for x in untraced(p["text"], " ".join(source)):
                errs.append(f"paragraph {n}: “{x}” is not in its sources ({', '.join(p['src'])})")
        for s in sentences(p["text"]):
            if word_count(s) > 32:
                warns.append(f"paragraph {n}: a {word_count(s)}-word sentence; split it for a phone screen")
        for label in cv_repeats(p["text"], lines):
            repeats.setdefault(label, n)
    if paras:
        first = paras[0]
        if front.get("company") and lower(front["company"]) not in lower(first["text"]):
            errs.append(f"paragraph 1: name {front['company']}; the opening says why this company")
        if not any(s == "job" or s.startswith("fact:") for s in first["src"]):
            warns.append("paragraph 1 cites neither the posting nor a company fact: is the hook specific to them?")
        if re.match(r"(I am|I’m|My name)\b", first["text"]):
            warns.append("paragraph 1 opens with “I am” or “My name”: open with them")
    if not any("logistics" in p["src"] for p in paras):
        (warns if fm == "note" else errs).append("no paragraph cites `logistics`: state the candidate’s location and right to work")
    if motivation_share(front):
        cited = {s for p in paras for s in p["src"]}
        if not any((bank.views.get(s) or {}).get("kind") == "motivation" and bank.views[s].get("job") == front.get("job")
                   for s in cited):
            errs.append(f"no motivation for this job: cite the candidate’s own reason for {front.get('company') or 'them'} and this role,"
                        f" a verified `kind: motivation` view with `job: {front.get('job')}`. None in the bank: ask the candidate"
                        " (references/motivation.md); never supply a reason on the candidate’s behalf")
    city = str(bank.d["basics"].get("location", "")).split(",")[0].strip()
    if city and city.lower() not in body.lower():
        warns.append(f"{city} is not mentioned")
    sents = [s for p in paras for s in sentences(p["text"])]
    if sents and sum(1 for s in sents if re.match(r"I\b|I’", s)) > len(sents) / 2:
        warns.append("more than half the sentences start with “I”: name the collaborators")
    plo, phi = forms[fm]["paragraphs"]
    if paras and not plo <= len(paras) <= phi:
        warns.append(f"{len(paras)} paragraphs: a {fm} has {plo} to {phi}")
    if repeats:
        free, pen = bank.letter.get("cv_lines_free", 3), repeat_penalty(bank, len(repeats))
        listed = ", ".join(f"{k} (paragraph {v})" for k, v in repeats.items())
        warns.append(f"{len(repeats)} line(s) repeated from the CV, eight words in a row: {listed}. "
                     + (f"Beyond {free} each costs points: −{pen}." if pen else f"Up to {free} are free."))
    model = {"front": front, "paras": paras, "words": words, "range": (lo, hi), "job_title": job_title(job_text),
             "repeats": list(repeats), "form": fm, "market": front.get("market")}
    return errs, warns, model

def report(path, errs, warns, model):
    lo, hi = model["range"]
    print(f"{path}: {model['words']} words ({lo} to {hi}), {len(model['paras'])} paragraphs, a {model['form']} for {model['market']}")
    for e in errs:
        print(f"  ERROR {e}")
    for w in warns:
        print(f"  warn  {w}")
    if not errs and not warns:
        print("  clean")

# ---------- build ----------

def stem(bank):
    return "-".join(bank.d["basics"]["name"].split()) + "-Cover-Letter"

def out_dir(out, path):
    return out / pathlib.Path(path).stem

def sign_off(bank, front):
    return front.get("sign_off") or bank.letter.get("sign_off") or "Kind regards,"

def render_txt(bank, m):
    f = m["front"]
    paras = "\n\n".join(p["text"] for p in m["paras"])
    return f"{f['to']}\n\n{paras}\n\n{sign_off(bank, f)}\n{bank.d['basics']['name']}\n"

def data_uri(p):
    return "data:font/woff2;base64," + base64.b64encode(p.read_bytes()).decode()

def render_html(bank, m):
    esc = lambda s: html.escape(str(s), quote=True)
    b, f = bank.d["basics"], m["front"]
    css = CSS_PATH.read_text(encoding="utf-8")
    fonts = bank.ws / "assets" / "fonts"
    for key, fn in (("FONT_REG", "Literata.woff2"), ("FONT_BOLD", "Literata_Bold.woff2"), ("FONT_DISPLAY", "Literata_Display.woff2")):
        css = css.replace("{{%s}}" % key, data_uri(fonts / fn) if (fonts / fn).exists() else "")
    bare = lambda u: esc(re.sub(r"^https?://(www\.)?", "", u).rstrip("/"))
    place = esc(b["location"]) + (f" · {esc(b['work_auth'])}" if b.get("work_auth") else "")
    contact = [f"<span>{place}</span>", f'<a href="tel:{esc(b["phone_tel"])}">{esc(b["phone"])}</a>',
               f'<a href="mailto:{esc(b["email"])}">{esc(b["email"])}</a>']
    contact += [f'<a href="{esc(b[k])}">{bare(b[k])}</a>' for k in ("linkedin", "github") if b.get(k)]
    role = f.get("role") or re.sub(r"\s+[—–]\s+[^—–]+$", "", m["job_title"])
    to = esc(f["company"]) + (f" · {esc(role)}" if role else "")
    date = ""
    if f.get("date"):
        d = f["date"]
        date = f'<p class="date">{d.day} {d.strftime("%B %Y")}</p>' if hasattr(d, "strftime") else f'<p class="date">{esc(d)}</p>'
    body = "".join(f"<p>{esc(p['text'])}</p>" for p in m["paras"])
    name = esc(b["name"])
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="cover-letter">
<title>{name}, cover letter for {esc(f["company"])}</title>
<style>
{css}
</style>
</head>
<body>
<article class="sheet" aria-label="Cover letter">
<header class="head"><h1 class="name">{name}</h1><p class="contact">{"".join(contact)}</p></header>
<div class="meta"><p class="to">{to}</p>{date}</div>
<div class="body"><p class="salute">{esc(f["to"])}</p>{body}</div>
<div class="close"><p>{esc(sign_off(bank, f))}</p><p class="who">{name}</p></div>
</article>
</body>
</html>
'''

def export_pdf(html_path, pdf_path):
    """Writes the PDF; returns the overflow of the page in px, or a reason the check did not run."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return "unchecked: playwright not installed"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1100, "height": 1400})
            page.goto(html_path.resolve().as_uri())
            page.wait_for_timeout(150)
            over = page.evaluate("() => { const s = document.querySelector('.sheet'); return Math.max(0, s.scrollHeight - s.clientHeight); }")
            page.emulate_media(media="print")
            page.pdf(path=str(pdf_path), format="A4", print_background=True, prefer_css_page_size=True)
            browser.close()
            return over
    except Exception as e:  # browser not installed
        return "unchecked: " + (str(e).splitlines()[0] if str(e) else "playwright failed")

def run_dir(out, path, run, latest=False):
    rv = out_dir(out, path) / "review"
    if not run and latest:
        run = max((int(p.name[4:]) for p in rv.glob("run-*") if p.name[4:].isdigit()), default=1)
    return rv / f"run-{run or 1}"

def build(bank, path, out, round_no, run):
    if round_no and not 1 <= round_no <= MAX_ROUNDS:
        sys.exit(f"a run has rounds 1 to {MAX_ROUNDS}; after the candidate answers, start the next run with --run")
    rd = run_dir(out, path, run)
    if round_no and any((m := REVIEW_RE.fullmatch(f.name)) and int(m.group(1)) == round_no for f in rd.glob("round-*.md")):
        sys.exit(f"round {round_no} of {rd.name} has been reviewed already; the next draft is round {round_no + 1}")
    errs, warns, m = check(bank, path)
    report(path, errs, warns, m)
    if errs:
        print("Not built: fix the errors first.")
        return 1
    d = out_dir(out, path)
    d.mkdir(parents=True, exist_ok=True)
    txt = render_txt(bank, m)
    if round_no:
        rd.mkdir(parents=True, exist_ok=True)
        (rd / f"round-{round_no}.txt").write_text(txt, encoding="utf-8")
        (rd / f"round-{round_no}.source.md").write_text(pathlib.Path(path).read_text(encoding="utf-8"), encoding="utf-8")
    (d / f"{stem(bank)}.txt").write_text(txt, encoding="utf-8")
    page = d / "index.html"
    page.write_text(render_html(bank, m), encoding="utf-8")
    over = export_pdf(page, d / f"{stem(bank)}.pdf")
    if isinstance(over, str):
        print(f"  {d}: txt and html written; PDF {over}")
        return 0
    print(f"  {d}: txt, html and PDF written; {'one page' if over <= 2 else f'OVERFLOWS the page by {over}px'}")
    return 0 if over <= 2 else 2

# ---------- the reviewer ----------

def cv_pdf(bank, cvs, front):
    name = "-".join(bank.d["basics"]["name"].split()) + "-CV.pdf"
    recipe = cvs / front["recipe"]
    if front.get("cv_design"):
        p = recipe / front["cv_design"] / name
        return p if p.is_file() else None
    for design in CV_DESIGNS:
        p = recipe / design / name
        if p.is_file():
            return p
    return next((p for d in sorted(recipe.glob("*")) if (p := d / name).is_file()), None)

def brief(bank, path, out, cvs, kind, round_no, run, reviewer):
    front, _, _ = read_letter(path)
    m = re.search(rf"<!-- brief:{kind} -->\n(.*?)<!-- /brief -->", REVIEWER.read_text(encoding="utf-8"), re.S)
    if not m:
        sys.exit(f"no brief `{kind}` in {REVIEWER}; choose rubric or score")
    rv = out_dir(out, path).resolve() / "review"
    cv = cv_pdf(bank, cvs, front)
    posting = (bank.ws / "jobs" / f"{front['job']}.md").resolve()
    if not cv:
        recipe = bank.ws / "recipes" / f"{front['recipe']}.yaml"
        script = SKILL_DIR.parent / "cv-tailor" / "scripts" / "build_cv.py"
        command = shlex.join([sys.executable, str(script), "--workspace", str(bank.ws), "--out", str(cvs),
                              "cv", str(recipe), "--pdf-all"])
        sys.exit(f"no CV PDF under {cvs / front['recipe']}: build it with {command}")
    if not posting.is_file():
        sys.exit(f"no posting at {posting}")
    paths = {"posting": posting, "cv": cv.resolve(), "rubric": rv / "rubric.md", "baseline": rv / "cv.md"}
    if kind == "rubric":
        if paths["rubric"].exists():
            sys.exit(f"{paths['rubric']} exists: the rubric is written once per letter and stays frozen. "
                     "Delete the review folder only to start the letter over.")
        rv.mkdir(parents=True, exist_ok=True)
    else:
        if not round_no:
            sys.exit("give --round N")
        if reviewer not in REVIEWERS:
            sys.exit(f"give --reviewer {' or '.join(REVIEWERS)}: every round is read by {len(REVIEWERS)} fresh reviewers")
        rd = run_dir(out, path, run).resolve()
        paths["letter"], paths["out"] = rd / f"round-{round_no}.txt", rd / f"round-{round_no}-{reviewer}.md"
        if not paths["rubric"].exists():
            sys.exit("no rubric yet: run the rubric brief first")
        if not paths["letter"].exists():
            sys.exit(f"no {paths['letter'].name}: run build --round {round_no} first")
        if paths["out"].exists():
            sys.exit(f"{paths['out'].name} exists: reviewer {reviewer} has read round {round_no}")
    _, _, m_ = check(bank, path)
    mk, share = market(front) or {}, motivation_share(front)
    paths.update(words=m_["words"], lo=m_["range"][0], hi=m_["range"][1],
                 free=bank.letter.get("cv_lines_free", 3), penalty=bank.letter.get("cv_line_penalty", 5),
                 market=mk.get("name", "an unnamed market"), called=mk.get("called", "cover letter"),
                 reader=mk.get("reader", ""), form=m_["form"], m=share, proof_share=100 - share)
    text = m.group(1)
    for k, v in paths.items():
        text = text.replace("{%s}" % k, str(v))
    print(text.strip())
    return 0

def json_blocks(path):
    out = []
    for b in re.findall(r"```json\s*\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S):
        try:
            out.append(json.loads(b))
        except json.JSONDecodeError as e:
            print(f"  warn  {path.name}: a json block does not parse ({e})")
    return out

def mot_of(r):
    """A review's motivation score, or None for a review from before the brief asked for one."""
    v = r.get("motivation")
    if isinstance(v, dict):
        v = v.get("letter")
    return v if isinstance(v, (int, float)) else None

def score(rubric, r, share=0):
    """A review's scores. The motivation carries `share` of 100 and the proofs the rest; a review without a motivation
    score is read on its proofs alone."""
    w = {p["id"]: p["weight"] for p in rubric["proofs"]}
    got = {p["id"]: p for p in r.get("proofs", [])}
    L = {i: (got.get(i) or {}).get("letter", 0) for i in w}
    C = {i: (got.get(i) or {}).get("cv", 0) for i in w}
    mot = mot_of(r)
    share = share if mot is not None else 0
    k, m = (100 - share) / 100, share * (mot or 0) / 4
    craft = r.get("craft") or {}
    flags = [f for f in r.get("flags", []) if str(f).strip()]
    must = [p["id"] for p in rubric["proofs"] if p.get("must")]
    return {
        "verdict": r.get("verdict", "?"),
        "proof": k * sum(w[i] * max(L[i], C[i]) / 4 for i in w) + m,
        "letter": k * sum(w[i] * L[i] / 4 for i in w) + m,
        "motivation": mot,
        "weak_mot": bool(share) and mot < MOTIVATION_FLOOR,
        "craft": sum(craft.get(c, 0) for c in CRAFT) / len(CRAFT),
        "flags": len(flags),
        "short": [i for i in must if max(L[i], C[i]) < 3],
        "weak_craft": [c for c in CRAFT if craft.get(c, 0) < 3],
        "missing": [i for i in w if i not in got],
    }

def reviews_of(rd):
    """{round: [(reviewer, review json)]} for a run folder; run 1's single reviews are named round-N.md."""
    found = {}
    for f in rd.glob("round-*.md"):
        m = REVIEW_RE.fullmatch(f.name)
        r = next((x for x in json_blocks(f) if "verdict" in x), None) if m else None
        if r:
            found.setdefault(int(m.group(1)), []).append((m.group(2) or "", r))
    return {n: sorted(v, key=lambda x: x[0]) for n, v in sorted(found.items())}

def merge(rs):
    """One round's reviews as one: proof, motivation and craft scores averaged, the lower verdict, every flag and change."""
    if len(rs) == 1:
        return rs[0]
    mean = lambda xs: sum(xs) / len(xs)
    ids = list(dict.fromkeys(p["id"] for r in rs for p in r.get("proofs", [])))
    got = lambda r, i, k: next((p.get(k, 0) for p in r.get("proofs", []) if p["id"] == i), 0)
    mots = [x for x in map(mot_of, rs) if x is not None]
    return {
        "verdict": min((r.get("verdict", "?") for r in rs), key=lambda v: VERDICTS.index(v) if v in VERDICTS else -1),
        "proofs": [{"id": i, "letter": mean([got(r, i, "letter") for r in rs]), "cv": mean([got(r, i, "cv") for r in rs])}
                   for i in ids],
        "motivation": {"letter": mean(mots)} if mots else None,
        "craft": {c: mean([(r.get("craft") or {}).get(c, 0) for r in rs]) for c in CRAFT},
        "flags": [f for r in rs for f in r.get("flags", [])],
        "changes": [c for r in rs for c in r.get("changes", [])],
    }

def path_to_100(rubric, r, words, lo, hi, pen=0, reps=(), free=3, share=0):
    """The round's changes, most points first, with the running score and word count. A change from score `from` to
    `to` earns only the half-point steps of that span above the proof's current score that no earlier change took, so
    two reviewers asking for the same thing count once and a 3→4 change does not take credit for 2→3. The motivation
    counts as a proof weighing `share`, the rubric's proofs the rest. A proof change that adds nothing is an
    alternative: its words are not counted. Rewording the CV lines repeated beyond the free ones wins back the penalty.
    Returns (score with every change, score without new facts, whether any change without a new fact is left)."""
    changes = [c for c in r.get("changes", []) if isinstance(c, dict) and c.get("target")]
    if pen:
        changes.append({"target": "cv-repeats", "points": pen, "words": 0, "needs": "",
                        "cut": f"wording repeated from the CV beyond the {free} free lines: {', '.join(reps)}",
                        "add": "the story behind those lines in new words; keep the figures, change the sentences"})
    mot = mot_of(r)
    share = share if mot is not None else 0
    w = {p["id"]: p["weight"] * (100 - share) / 100 for p in rubric["proofs"]}
    now = {p["id"]: p.get("letter", 0) for p in r.get("proofs", [])}
    if share:
        w["motivation"], now["motivation"] = share, mot
    base = sum(w[i] * now.get(i, 0) / 4 for i in w) - pen
    if not changes:
        print("  The reviewers gave no structured changes (a brief older than the path to 100).")
        return base, base, False

    def units(c):  # the half-point steps the change spans above the proof's current score
        t = c["target"]
        start = max(now.get(t, 0), c.get("from", now.get(t, 0)))
        return set(range(math.ceil(2 * start), math.floor(2 * min(4, c.get("to", 0)))))

    def gain0(c):
        if c["target"] == "cv-repeats":
            return c["points"]
        return w[c["target"]] * len(units(c)) / 8 if c["target"] in w else 0
    changes.sort(key=lambda c: (c["target"] in w or c["target"] == "cv-repeats", gain0(c)), reverse=True)

    def walk(only_now):
        covered, total, n = {}, base, words
        steps = []
        for c in changes:
            needs = str(c.get("needs") or "").strip()
            if only_now and needs:
                continue
            t = c["target"]
            gain, alt = (c["points"], False) if t == "cv-repeats" else (0, False)
            if t in w:
                new = units(c) - covered.setdefault(t, set())
                covered[t] |= new
                gain, alt = w[t] * len(new) / 8, not new
            total, n = total + gain, n + (0 if alt else int(c.get("words") or 0))
            steps.append((c, gain, total, n, needs, alt))
        return steps

    print(f"\nPath to 100 (the best round’s changes; the letter is at {base:.0f}"
          + (f" after −{pen} for repeated CV lines" if pen else "") + f", {words} words, limit {lo} to {hi}):")
    print("  points  total  words  change")
    for c, gain, total, n, needs, alt in walk(False):
        shown = "" if c["target"] == "cv-repeats" else f" {c.get('from', now.get(c['target'], '?'))}→{min(4, c.get('to', 0))}"
        mark = "an alternative to an earlier change" if alt else ("needs a fact" if needs else "now")
        print(f"  {gain:6.1f}  {total:5.1f}  {n:5d}  {c['target']}{shown}  [{mark}]")
        for label, text in (("cut", c.get("cut")), ("add", c.get("add")), ("needs", needs)):
            if text:
                text = " ".join(str(text).split())
                print(f"          {label}: {text[:150]}{'…' if len(text) > 150 else ''}")
    full, ready = walk(False), walk(True)
    top, top_now = full[-1][2], (ready[-1][2] if ready else base)
    n_all = full[-1][3]
    print(f"  With every change: {top:.0f}. With the changes that need no new fact: {top_now:.0f}."
          f" Words after every change: {n_all}" + ("" if lo <= n_all <= hi else f", outside {lo} to {hi}: the plan must cut more") + ".")
    if top < 100:
        short = [i for i in w if max([now.get(i, 0)] + [min(4, c.get("to", 0)) for c in changes if c["target"] == i]) < 4]
        print(f"  No change brings these to 4: {', '.join(short)}.")
    return top, top_now, any(s[1] > 0 for s in ready)

def rounds(bank, path, out, run):
    rv = out_dir(out, path) / "review"
    rd = run_dir(out, path, run, latest=True)
    rub = rv / "rubric.md"
    if not rub.exists():
        sys.exit("no rubric yet")
    rubric = next((b for b in reversed(json_blocks(rub)) if "proofs" in b), None)
    if not rubric:
        sys.exit(f"{rub}: no json block with proofs")
    total = sum(p["weight"] for p in rubric["proofs"])
    if total != 100:
        print(f"  warn  the rubric's weights sum to {total}, not 100")
    print(f"Rubric: {rubric.get('role', '')}")
    for p in rubric["proofs"]:
        print(f"  {p['weight']:3d}  {'must' if p.get('must') else '    '}  {p['id']}: {p['name']}")
    base = rv / "cv.md"
    if base.exists():
        b = next((x for x in json_blocks(base) if "proofs" in x), None)
        if b:
            s = score(rubric, {"proofs": [{"id": p["id"], "cv": p.get("cv", 0)} for p in b["proofs"]], "verdict": b.get("verdict")})
            print(f"\nCV alone: {s['verdict']}, proof {s['proof']:.0f}" + (f"; must-haves under 3: {', '.join(s['short'])}" if s["short"] else ""))
    good, free = bank.letter.get("good_enough", 75), bank.letter.get("cv_lines_free", 3)
    share = motivation_share(read_letter(path)[0])  # the market is the letter's, the same in every round
    rows = []
    for n, rs in reviews_of(rd).items():
        merged = merge([r for _, r in rs])
        s = score(rubric, merged, share)
        s["each"] = [score(rubric, r, share)["letter"] for _, r in rs]
        s["missing"] = sorted({i for _, r in rs for i in score(rubric, r)["missing"]})
        s["words"], s["range"], s["reps"] = None, (250, 350), []
        src = rd / f"round-{n}.source.md"
        if src.exists():
            front, paras, _ = read_letter(src)
            text = " ".join(p["text"] for p in paras)
            s["words"], s["range"] = word_count(text), word_range(front)
            s["reps"] = cv_repeats(text, cv_lines(bank, front.get("recipe")))
        s["pen"] = repeat_penalty(bank, len(s["reps"]))
        s["net"] = s["letter"] - s["pen"]
        s["ok"] = s["net"] >= good and not s["flags"] and not s["weak_craft"] and not s["weak_mot"]
        rows.append((n, s, merged))
    if not rows:
        print(f"\nNo round of {rd.name} reviewed yet.")
        return 0
    print(f"\n{rd.name} (letter: the reviewers’ mean, each in brackets; mot: motivation, {share} of 100; rep: CV lines"
          f" repeated; net: letter less the penalty; good enough at {good})")
    print("round  verdict                proof  letter (each)     mot  rep   net  craft  flags  good")
    for n, s, _ in rows:
        each = "/".join(f"{x:.0f}" for x in s["each"])
        mot = "   -" if s["motivation"] is None else f"{s['motivation']:4.1f}"
        print(f"  {n:<4} {s['verdict']:22s} {s['proof']:5.0f}  {s['letter']:5.1f} ({each:9s}) {mot} {len(s['reps']):3d} {s['net']:5.1f}"
              f"  {s['craft']:5.2f}  {s['flags']:5d}  {'yes' if s['ok'] else '-'}")
    if share and any(s["motivation"] is None for _, s, _ in rows):
        print("  mot -: reviewed before the brief scored motivation; that round’s letter score is its proofs alone.")
    # Only the letter changes between rounds; each reviewer re-scores the CV, so `proof` carries their noise on it.
    rank = lambda s: (s["ok"], s["net"], VERDICTS.index(s["verdict"]) if s["verdict"] in VERDICTS else -1, s["craft"], -s["flags"])
    n, best, review = max(rows, key=lambda x: (rank(x[1]), x[0]))  # a tie goes to the later round: it was written knowing more
    print(f"\nBest: round {n} ({rd / f'round-{n}.source.md'}): {best['net']:.1f}, "
          + (f"good enough (at least {good})." if best["ok"] else "not good enough yet."))
    if not best["ok"]:
        if best["net"] < good:
            print(f"  {good - best['net']:.1f} points under {good}")
        if best["weak_craft"]:
            print(f"  craft under 3: {', '.join(best['weak_craft'])}")
        if best["flags"]:
            print(f"  {best['flags']} credibility flag(s)")
        if best["weak_mot"]:
            print(f"  motivation under {MOTIVATION_FLOOR}: ask the candidate for their reason first (references/motivation.md)")
    if best["missing"]:
        print(f"  warn  a reviewer left out proofs: {', '.join(best['missing'])}")
    has_now = False
    if best["words"] is not None:
        lo, hi = best["range"]
        _, _, has_now = path_to_100(rubric, review, best["words"], lo, hi, best["pen"], best["reps"], free, share)
    over = len(rows) >= MAX_ROUNDS
    if best["ok"] and not has_now:
        print("\nGood enough, and every change left waits on a fact: stop and ask the candidate the questions on the path.")
    elif best["ok"]:
        print("\nGood enough to send." + ("" if over else " Changes that need no new fact are left: aim for them while rounds remain."))
    elif over:
        print(f"\nUnder {good} after {MAX_ROUNDS} rounds: report what the path needs, and send only with the candidate’s agreement.")
    if over:
        print(f"{MAX_ROUNDS} rounds run: this run is over.")
    return 0

# ---------- lint ----------

def lint(bank):
    problems = []
    seen = {}
    for table, name in ((bank.ach, "achievement"), (bank.stories, "story"), (bank.views, "view")):
        for i in table:
            if i in seen:
                problems.append(f"{i}: used by a {seen[i]} and a {name}")
            seen[i] = name
    for s in bank.stories.values():
        for f in ("entries", "situation", "result", "source", "status"):
            if not s.get(f):
                problems.append(f"story {s['id']}: missing {f}")
        if s.get("status") not in ("verified", "needs-confirm"):
            problems.append(f"story {s['id']}: status must be verified or needs-confirm")
        bad = [i for i in s.get("entries", []) if i not in bank.ach]
        if bad:
            problems.append(f"story {s['id']}: unknown entries {', '.join(bad)}")
        src = " ".join(bank.ach_text(bank.ach[i]) for i in s.get("entries", []) if i in bank.ach)
        for x in untraced(s.get("result", ""), src):
            problems.append(f"story {s['id']}: “{x}” in its result is not in its entries")
    for v in bank.views.values():
        for f in ("text", "source", "status", "kind"):
            if not v.get(f):
                problems.append(f"view {v['id']}: missing {f}")
        if v.get("kind") not in ("view", "motivation"):
            problems.append(f"view {v['id']}: kind must be view or motivation")
        if v.get("status") not in ("verified", "needs-confirm"):
            problems.append(f"view {v['id']}: status must be verified or needs-confirm")
        if v.get("job"):
            if v.get("kind") != "motivation":
                problems.append(f"view {v['id']}: `job` belongs on a motivation (kind: motivation)")
            if not (bank.ws / "jobs" / f"{v['job']}.md").is_file():
                problems.append(f"view {v['id']}: no posting jobs/{v['job']}.md")
    nm = norms()
    for k, f in nm["forms"].items():
        if not (isinstance(f.get("words"), list) and isinstance(f.get("paragraphs"), list)):
            problems.append(f"markets.md: form {k} needs words and paragraphs, each [low, high]")
    for k, mk in nm["markets"].items():
        missing = [f for f in ("name", "called", "expected", "form", "motivation", "reader") if mk.get(f) in (None, "")]
        if missing:
            problems.append(f"markets.md: market {k} has no {', '.join(missing)}")
        if mk.get("form") not in nm["forms"]:
            problems.append(f"markets.md: market {k} has form {mk.get('form')!r}, not one of {', '.join(nm['forms'])}")
        if mk.get("expected") not in ("usual", "optional", "rare"):
            problems.append(f"markets.md: market {k} has expected {mk.get('expected')!r}: usual, optional or rare")
        if not isinstance(mk.get("motivation"), int) or not 0 <= mk["motivation"] <= 50:
            problems.append(f"markets.md: market {k} needs a motivation share from 0 to 50")
    lt = bank.letter
    if not isinstance(lt.get("logistics"), dict):
        problems.append("letter: no logistics")
    if not lt.get("sign_off"):
        problems.append("letter: no sign_off")
    print("\n".join(problems) if problems else
          f"Stories ({len(bank.stories)}), views ({len(bank.views)}), the letter section and {len(nm['markets'])} markets"
          " look consistent.")
    failed = bool(problems)
    for p in sorted((bank.ws / "letters").glob("*.md")):
        errs, warns, m = check(bank, p)
        report(p, errs, warns, m)
        failed |= bool(errs)
    return 1 if failed else 0

# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "build", "brief", "rounds", "lint"])
    ap.add_argument("args", nargs="*", help="the letter; for brief, rubric or score and then the letter")
    ap.add_argument("--workspace", default=".")
    ap.add_argument("--out", help="letters output folder (default: <workspace>/out/letters)")
    ap.add_argument("--cvs", help="CV output folder (default: <workspace>/out)")
    ap.add_argument("--round", type=int)
    ap.add_argument("--run", type=int)
    ap.add_argument("--reviewer", choices=REVIEWERS, help="which of the round's two reviewers the scoring brief is for")
    a = ap.parse_args()
    ws = pathlib.Path(a.workspace).resolve()
    out = pathlib.Path(a.out).resolve() if a.out else ws / "out" / "letters"
    cvs = pathlib.Path(a.cvs).resolve() if a.cvs else ws / "out"
    bank = Bank(ws)
    if a.cmd == "lint":
        sys.exit(lint(bank))
    want = 2 if a.cmd == "brief" else 1
    if len(a.args) != want:
        sys.exit("usage: letter.py brief rubric|score <letter.md>" if a.cmd == "brief" else f"usage: letter.py {a.cmd} <letter.md>")
    path = pathlib.Path(a.args[-1])
    if a.cmd == "check":
        errs, warns, m = check(bank, path)
        report(path, errs, warns, m)
        sys.exit(1 if errs else 0)
    if a.cmd == "build":
        sys.exit(build(bank, path, out, a.round, a.run))
    if a.cmd == "brief":
        sys.exit(brief(bank, path, out, cvs, a.args[0], a.round, a.run, a.reviewer))
    if a.cmd == "rounds":
        sys.exit(rounds(bank, path, out, a.run))

if __name__ == "__main__":
    main()
