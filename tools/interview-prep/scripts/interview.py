#!/usr/bin/env python3
"""Map the regular interview questions to the stories and CV lines that answer them, pick the next question to
practise, and check an answer against the bank.

Workspace (the cv-tailor workspace, e.g. bank/):
  bank.yaml   taxonomy.interview_roles   the workspace's position tags
              interview.questions   audience tags, equivalent forms, probes and feedback anchors
              interview.answers     the graph: a question, the story or CV lines that answer it, the angle to take,
                                    and once practised, the candidate’s beats, scores and what to work on next
              stories, views, achievements, letter.never   as the cv-tailor and cover-letter skills keep them
  jobs/<job>.md, recipes/<recipe>.yaml   aim the map at tagged positions or one CV version

Commands:
  interview.py lint                                   the interview section, the story fields it adds, and every
                                                      figure in an angle or a beat against its sources
  interview.py map  [--job J] [--roles a,b] [--recipe R] [--caps a,b] [--kind k]
                                                      questions -> answers -> CV lines; CV lines -> questions; gaps
  interview.py next [--job J] [--roles a,b] [--caps a,b] [--kind k] [--question id] [--form-turn N]
                                                      the coach's card, with one sampled or rotated form to ask
  interview.py validate-question draft.yaml [--question id]
                                                      check a draft (or proposed refinement) without saving
  interview.py check --src id[,id] [--kind k] [answer.txt|-]
                                                      length and spoken time, figures the sources do not state,
                                                      the never list, I and we, hedges

Requires PyYAML.
"""
import argparse, os, pathlib, random, re, signal, sys

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install pyyaml")

KINDS = ("pitch", "impact", "ownership", "decision", "conflict", "influence", "growth", "people", "customer")
BEHAVIORAL = "behavioral"
QUESTION_FIELDS = frozenset(("id", "kind", "caps", "tags", "forms", "probes", "rubric", "source", "examples"))
FITS = ("strong", "partial")
DIMS = ("fit", "structure", "ownership", "decision", "evidence", "reflection")
VARIANTS = ("i", "we", "consulting", "deployed", "technical")
STORY_TEXT = ("situation", "call", "with", "obstacle", "result", "learned", "shows")
STRUCTURES = "tools/interview-prep/references/structures.md"
WPM = 150                                    # average speaking pace; the time `check` prints is an estimate
SECONDS = {"pitch": (60, 120)}               # a first telling: pitch 60 s to 2 min, the rest 1.5 to 3 min
SECONDS_DEFAULT = (90, 180)
TOLD_OFTEN = 5                               # a story in this many answers or more is worth a second one
HEDGES = ["i think", "i guess", "i believe", "i feel like", "kind of", "sort of", "basically", "probably", "maybe",
          "a bit", "somewhat", "to be honest", "honestly", "more or less"]

# Figures, as letter.py traces them: digits with their unit, number words (two to twenty, tens) and multipliers.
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
NUM_RE = re.compile(r"\d+(?:[.,]\d+)*(?:%|x\b)?")


def plain(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(s or ""))


def lower(s):
    s = plain(s).replace("’", "'").replace("‘", "'").lower()
    return re.sub(r"(\d)\s*(?:percent|per cent)\b", r"\1%", s)  # a transcript says “15 percent”


def untraced(text, source):
    """Figures in `text` that `source` does not state."""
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


def joined(v):
    return " ".join(str(x) for x in v) if isinstance(v, list) else str(v or "")


# ---------- the bank ----------

class Bank:
    def __init__(self, ws):
        self.ws = ws
        with open(ws / "bank.yaml", encoding="utf-8") as f:
            self.d = yaml.safe_load(f)
        self.ach = {a["id"]: a for a in self.d.get("achievements") or []}
        self.stories = {s["id"]: s for s in self.d.get("stories") or []}
        self.views = {v["id"]: v for v in self.d.get("views") or []}
        iv = self.d.get("interview") or {}
        self.questions = iv.get("questions") or []
        self.q = {q["id"]: q for q in self.questions
                  if isinstance(q, dict) and isinstance(q.get("id"), str) and q["id"].strip()}
        self.answers = iv.get("answers") or []
        self.never = (self.d.get("letter") or {}).get("never") or []
        taxonomy = self.d.get("taxonomy") or {}
        self.caps = set(taxonomy.get("caps") or {})
        self.interview_roles = taxonomy.get("interview_roles", {})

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

    def item(self, i):
        """(kind, item) for an achievement, story or view id."""
        for kind, table in (("entry", self.ach), ("story", self.stories), ("view", self.views)):
            if i in table:
                return kind, table[i]
        return None, None

    def text_of(self, i):
        kind, it = self.item(i)
        if kind == "entry":
            return self.ach_text(it)
        if kind == "story":
            return self.story_text(it)
        if kind == "view":
            return str(it.get("text", ""))
        return ""

    def cited(self, a):
        """The ids an answer rests on: its story, entries and views."""
        return ([a["story"]] if a.get("story") else []) + list(a.get("entries") or []) + list(a.get("views") or [])

    def answer_text(self, a):
        return " ".join(self.text_of(i) for i in self.cited(a))

    def answer_entries(self, a):
        """The CV lines an answer backs: the story's entries, then its own."""
        out = list(self.stories.get(a.get("story"), {}).get("entries") or [])
        return out + [e for e in a.get("entries") or [] if e not in out]

    def by_question(self):
        out = {}
        for a in self.answers:
            out.setdefault(a.get("question"), []).append(a)
        return out


def front_matter(path):
    m = re.match(r"^---\n(.*?)\n---", pathlib.Path(path).read_text(encoding="utf-8"), re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def find_file(ws, arg, sub, ext):
    """A path as given, or <workspace>/<sub>/<arg>[ext]."""
    for p in (pathlib.Path(arg), ws / sub / arg, ws / sub / f"{arg}{ext}"):
        if p.is_file():
            return p
    sys.exit(f"no such file: {arg} (looked in {ws / sub})")


def recipe_entries(path):
    r = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8")) or {}
    out = []
    for role in r.get("roles") or []:
        out += role.get("items") or []
        for g in role.get("groups") or []:
            out += g.get("items") or []
    return out


def select(bank, roles=None, caps=None, kind=None):
    """None means the full catalog; an empty role set means behavioral only."""
    qs = [q for q in bank.questions if (not kind or q["kind"] == kind)
          and (roles is None or BEHAVIORAL in q["tags"] or not roles.isdisjoint(q["tags"]))]
    if caps:
        qs.sort(key=lambda q: -len(caps.intersection(q.get("caps") or ())))
    return qs


def coverage(bank, qs):
    """(questions with a strong answer, questions with partial answers only, questions with none)."""
    byq = bank.by_question()
    strong = [q["id"] for q in qs if any(a.get("fit") == "strong" for a in byq.get(q["id"], []))]
    partial = [q["id"] for q in qs if byq.get(q["id"]) and q["id"] not in strong]
    none = [q["id"] for q in qs if not byq.get(q["id"])]
    return strong, partial, none


def score_line(a):
    sc = a.get("scores") or {}
    return " ".join(f"{d} {sc.get(d, '?')}" for d in DIMS)


# ---------- lint ----------

def _text_list(problems, label, values, min_count=1, max_count=None):
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        problems.append(f"{label}: expected an array of nonblank strings")
        return False
    if len(values) < min_count or (max_count is not None and len(values) > max_count):
        count = f"{min_count} to {max_count} items" if max_count is not None else f"at least {min_count} item"
        problems.append(f"{label}: expected {count}")
        return False
    distinct = {" ".join(v.casefold().split()).rstrip(".?!") for v in values}
    if len(distinct) != len(values):
        problems.append(f"{label}: contains duplicate items")
        return False
    return True


def _interview_roles_issues(bank):
    roles = bank.interview_roles
    if not isinstance(roles, dict):
        return ["taxonomy.interview_roles: expected role IDs mapped to descriptions"]
    return [f"taxonomy.interview_roles: invalid role or description for {key!r}" for key, desc in roles.items()
            if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", key)
            or key == BEHAVIORAL or not isinstance(desc, str) or not desc.strip()]


def _role_issues(bank, label, roles):
    problems = []
    if _text_list(problems, label, roles):
        known = bank.interview_roles if isinstance(bank.interview_roles, dict) else {}
        for role in roles:
            if role not in known or role == BEHAVIORAL:
                problems.append(f"{label}: unknown interview role {role!r}")
    return problems


def _good_bad_issues(problems, label, value):
    if not isinstance(value, dict) or set(value) != {"good", "bad"}:
        problems.append(f"{label}: expected exactly good and bad arrays")
        return
    for side in ("good", "bad"):
        _text_list(problems, f"{label}.{side}", value[side])


def question_issues(bank, q, *, require_examples=False):
    if not isinstance(q, dict):
        return ["question: expected a YAML mapping"]
    problems = []
    qid = q.get("id")
    label = qid if isinstance(qid, str) and qid.strip() else "question"
    if not isinstance(qid, str) or not qid.strip():
        problems.append("question: missing a nonblank id")
    for key in q:
        if key not in QUESTION_FIELDS:
            problems.append(f"{label}: unknown question field {key!r}")
    if q.get("kind") not in KINDS:
        problems.append(f"{label}: kind must be one of {', '.join(KINDS)}")
    if not isinstance(q.get("source"), str) or not q["source"].strip():
        problems.append(f"{label}: missing a nonblank source")
    tags = q.get("tags")
    if isinstance(tags, list) and BEHAVIORAL in tags:
        if tags != [BEHAVIORAL]:
            problems.append(f"{label}.tags: behavioral must be the only tag")
    else:
        problems.extend(_role_issues(bank, f"{label}.tags", tags))
    if "caps" in q and _text_list(problems, f"{label}.caps", q["caps"], min_count=0):
        for cap in q["caps"]:
            if cap not in bank.caps:
                problems.append(f"{label}: unknown cap {cap!r}")
    _text_list(problems, f"{label}.forms", q.get("forms"), min_count=2, max_count=3)
    _text_list(problems, f"{label}.probes", q.get("probes"))
    rubric = q.get("rubric")
    if not isinstance(rubric, dict) or not rubric:
        problems.append(f"{label}.rubric: expected at least one scoring dimension")
    else:
        for dimension, anchors in rubric.items():
            if dimension not in DIMS:
                problems.append(f"{label}.rubric: unknown dimension {dimension!r}")
            else:
                _good_bad_issues(problems, f"{label}.rubric.{dimension}", anchors)
    if require_examples or "examples" in q:
        _good_bad_issues(problems, f"{label}.examples", q.get("examples"))
    return problems


def _posting_role_issues(bank, job, metadata):
    if "interview_roles" in metadata:
        return _role_issues(bank, f"{job.name}.interview_roles", metadata["interview_roles"])
    return []


def lint(bank):
    problems = []
    taken = {}
    for table, name in ((bank.ach, "achievement"), (bank.stories, "story"), (bank.views, "view")):
        for i in table:
            taken[i] = name
    problems.extend(_interview_roles_issues(bank))
    for q in bank.questions:
        problems.extend(question_issues(bank, q))
        qid = q.get("id") if isinstance(q, dict) else None
        if not isinstance(qid, str) or not qid.strip():
            continue
        if qid in taken:
            problems.append(f"{qid}: id already used by a {taken[qid]}")
        taken[qid] = "question"
    for job in sorted((bank.ws / "jobs").glob("*.md")):
        problems.extend(_posting_role_issues(bank, job, front_matter(job)))

    pairs = set()
    for a in bank.answers:
        tag = f"answer {a.get('question')} / {a.get('story') or ', '.join(a.get('entries') or []) or '?'}"
        if a.get("question") not in bank.q:
            problems.append(f"{tag}: unknown question")
        if a.get("story") and a["story"] not in bank.stories:
            problems.append(f"{tag}: unknown story {a['story']}")
        if not a.get("story") and not a.get("entries"):
            problems.append(f"{tag}: needs a story or entries")
        for e in a.get("entries") or []:
            if e not in bank.ach:
                problems.append(f"{tag}: unknown entry {e}")
        for v in a.get("views") or []:
            if v not in bank.views:
                problems.append(f"{tag}: unknown view {v}")
        key = (a.get("question"), a.get("story") or tuple(a.get("entries") or []))
        if key in pairs:
            problems.append(f"{tag}: listed twice")
        pairs.add(key)
        if a.get("fit") not in FITS:
            problems.append(f"{tag}: fit must be strong or partial")
        if not a.get("angle"):
            problems.append(f"{tag}: missing angle")
        if a.get("fit") == "partial" and not a.get("missing"):
            problems.append(f"{tag}: a partial answer says what is `missing`")
        src = bank.answer_text(a)
        for field in ("angle", "beats"):
            text = joined(a.get(field))
            for x in untraced(text, src):
                problems.append(f"{tag}: “{x}” in its {field} is not in its story, entries or views")
            for s in bank.never:
                if lower(s) in lower(text):
                    problems.append(f"{tag}: its {field} prints “{s}”, which is on letter.never")
        if a.get("practised"):
            if not a.get("beats") or not isinstance(a["beats"], list):
                problems.append(f"{tag}: practised, so it needs `beats` (a list in the candidate’s words)")
            sc = a.get("scores") or {}
            if set(sc) != set(DIMS) or any(not isinstance(v, int) or not 1 <= v <= 4 for v in sc.values()):
                problems.append(f"{tag}: scores need {', '.join(DIMS)}, each 1 to 4")
            unconfirmed = [i for i in bank.cited(a) if (bank.item(i)[1] or {}).get("status") == "needs-confirm"]
            if unconfirmed:
                problems.append(f"{tag}: practised on {', '.join(unconfirmed)}, still needs-confirm: confirm with the candidate")
        elif a.get("beats") or a.get("scores"):
            problems.append(f"{tag}: beats or scores without a `practised` date")
    for s in bank.stories.values():
        src = " ".join(bank.ach_text(bank.ach[i]) for i in s.get("entries", []) if i in bank.ach)
        for f in ("obstacle", "learned"):
            for x in untraced(s.get(f) or "", src):
                problems.append(f"story {s['id']}: “{x}” in its {f} is not in its entries")

    strong, partial, none = coverage(bank, bank.q.values())
    practised = {a.get("question") for a in bank.answers if a.get("practised")}
    if problems:
        print("\n".join(problems))
    else:
        print(f"Interview section consistent: {len(bank.questions)} questions, {len(bank.answers)} answers.")
    print(f"{len(strong)} questions with a strong answer, {len(partial)} with partial answers only, "
          f"{len(none)} with none{': ' + ', '.join(none) if none else ''}; {len(practised)} practised.")
    return 1 if problems else 0


# ---------- map ----------

def cmd_map(bank, roles, caps, kind, recipe, job):
    qs = select(bank, None if roles is None else set(roles), set(caps), kind)
    qids_selected = {q["id"] for q in qs}
    byq = bank.by_question()
    strong, partial, none = coverage(bank, qs)
    practised = [q["id"] for q in qs if any(a.get("practised") for a in byq.get(q["id"], []))]
    print("# Interview map\n")
    audience = "" if roles is None else (f"roles {', '.join(roles)} plus behavioral" if roles else "behavioral only")
    filt = [audience, os.path.relpath(job) if job else "", f"caps {', '.join(caps)}" if caps else "",
            f"kind {kind}" if kind else "", f"the CV lines of {os.path.relpath(recipe)}" if recipe else ""]
    if any(filt):
        print("For " + "; ".join(f for f in filt if f) + ".\n")
    print(f"{len(qs)} questions: {len(strong)} with a strong answer, {len(partial)} with partial answers only, "
          f"{len(none)} with none; {len(practised)} practised.\n")

    print("## Questions and the answers in the bank\n")
    for q in qs:
        print(f"**{q['id']}** ({q['kind']}; {', '.join(q['tags'])}) “{q['forms'][0]}”")
        ans = byq.get(q["id"], [])
        if not ans:
            print("- none: no story answers it yet. Practise it cold and write the story from what the candidate tells you.")
        for a in sorted(ans, key=lambda a: a.get("fit") != "strong"):
            lines = ", ".join(f"{e} r{bank.ach[e].get('rating', '?')}" for e in bank.answer_entries(a) if e in bank.ach)
            print(f"- {a.get('fit')}: {a.get('story') or 'no story'} [{lines}]. {a.get('angle', '').strip()}")
            if a.get("missing"):
                print(f"  - missing: {a['missing'].strip()}")
            if a.get("practised"):
                print(f"  - practised {a['practised']}: {score_line(a)}. Next: {a.get('next', '')}")
        print()

    print("## CV lines and the questions they answer\n")
    told = {}
    for a in bank.answers:
        if a.get("question") in qids_selected:
            for e in bank.answer_entries(a):
                told.setdefault(e, []).append(a["question"])
    storied = {e for s in bank.stories.values() for e in s.get("entries") or []}
    if recipe:
        lines = [e for e in recipe_entries(recipe) if e in bank.ach]
    else:
        lines = [e for e, x in bank.ach.items() if (x.get("rating") or 0) >= 7 or e in told]
    lines.sort(key=lambda e: -(bank.ach[e].get("rating") or 0))
    for e in lines:
        qids = sorted(set(told.get(e, [])), key=list(bank.q).index)
        note = ", ".join(qids) if qids else "none"
        if e not in storied:
            note += " (no story: an interviewer who reads this line will ask about it)"
        print(f"- r{bank.ach[e].get('rating', '?')} {e}: {note}")
    print()

    print("## Gaps\n")
    if none:
        print(f"- No answer: {', '.join(none)}.")
    if partial:
        print(f"- Partial answers only: {', '.join(partial)}.")
    bare = [f"{e} (r{bank.ach[e].get('rating')})" for e in lines
            if e not in storied and (bank.ach[e].get("rating") or 0) >= 7]
    if bare:
        print(f"- CV lines rated 7 or more with no story: {', '.join(bare)}.")
    uses = {}
    for a in bank.answers:
        if a.get("story") and a.get("question") in qids_selected:
            uses[a["story"]] = uses.get(a["story"], 0) + 1
    often = [f"{s} ({n})" for s, n in sorted(uses.items(), key=lambda x: -x[1]) if n >= TOLD_OFTEN]
    if often:
        print(f"- Stories in {TOLD_OFTEN} answers or more: {', '.join(often)}. One story for every question reads as "
              f"one achievement: keep a second story for some of them.")
    return 0


# ---------- next ----------

def pick(bank, qs):
    """The first question never practised, in order; then the lowest-scored, then the longest ago."""
    byq = bank.by_question()

    def key(item):
        n, q = item
        done = [a for a in byq.get(q["id"], []) if a.get("practised")]
        if not done:
            return (0, 0, "", n)
        low = min(min((a.get("scores") or {"x": 0}).values()) for a in done)
        return (1, low, max(str(a["practised"]) for a in done), n)

    return min(enumerate(qs), key=key)[1] if qs else None


def question_card(q, form_index):
    forms = q["forms"]
    print(f"{q['id']} · {q['kind']} · tags {', '.join(q['tags'])} · caps {', '.join(q.get('caps') or []) or 'none'}")
    print(f"Ask:     “{forms[form_index]}”")
    print(f"Form:    {form_index + 1}/{len(forms)}")
    print("\nCoach only — ask only the prompt above before the candidate answers:")
    print("Other forms:")
    for i, form in enumerate(forms):
        if i != form_index:
            print(f"  - {form}")
    print("Probes:")
    for probe in q["probes"]:
        print(f"  - {probe}")
    print(f"Shape: {STRUCTURES}, “{q['kind']}”")
    print("Feedback anchors:")
    for dimension, anchors in q["rubric"].items():
        print(f"  {dimension}:")
        for side in ("good", "bad"):
            for anchor in anchors[side]:
                print(f"    {side}: {anchor}")
    if q.get("examples"):
        print("Calibration examples (not candidate evidence):")
        for side in ("good", "bad"):
            for example in q["examples"][side]:
                print(f"  {side}: {example}")
    print(f"Source: {q['source']}")


def validate_question(bank, path, existing_id=None):
    try:
        q = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        print(f"{path}: {exc}", file=sys.stderr)
        return 1
    problems = _interview_roles_issues(bank) + question_issues(bank, q, require_examples=True)
    if not problems:
        qid = q["id"]
        if existing_id is not None:
            if existing_id not in bank.q or qid != existing_id:
                problems.append(f"{qid}: a refinement must use the existing question id {existing_id!r}")
        elif qid in bank.q or bank.item(qid)[0] is not None:
            problems.append(f"{qid}: id is already in the bank")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("Question schema valid. Review the forms and examples with the author before saving.")
    question_card(q, 0)
    return 0


def card(bank, q, form_turn=None):
    form_count = len(q["forms"])
    question_card(q, random.randrange(form_count) if form_turn is None else form_turn % form_count)
    byq = bank.by_question()
    ans = byq.get(q["id"], [])
    print("\nIn the bank (for the coach: do not show before the candidate answers):")
    if not ans:
        print("  none. Start from what the candidate tells you; then link it to a CV line.")
    for a in sorted(ans, key=lambda a: a.get("fit") != "strong"):
        print(f"\n  {a.get('fit')}: {a.get('story') or 'no story'}. {a.get('angle', '').strip()}")
        if a.get("missing"):
            print(f"    missing: {a['missing'].strip()}")
        s = bank.stories.get(a.get("story"))
        if s:
            print(f"    story ({s.get('status')}):")
            for f in STORY_TEXT:
                if s.get(f):
                    print(f"      {f}: {str(s[f]).strip()}")
        for e in bank.answer_entries(a):
            x = bank.ach.get(e)
            if x:
                print(f"    CV line {e} (r{x.get('rating', '?')}, {x.get('status')}): {plain(x.get('i', '')).strip()}")
        for v in a.get("views") or []:
            if v in bank.views:
                print(f"    view {v} ({bank.views[v].get('status')}): {bank.views[v].get('text', '').strip()}")
        if a.get("practised"):
            print(f"    practised {a['practised']}: {score_line(a)}")
            for b in a.get("beats") or []:
                print(f"      · {b}")
            if a.get("next"):
                print(f"    next: {a['next']}")
    return 0


# ---------- check ----------

def check(bank, ids, text, kind):
    errs, warns = [], []
    for i in ids:
        k, it = bank.item(i)
        if not k:
            errs.append(f"unknown source {i}")
        elif it.get("status") == "needs-confirm":
            warns.append(f"{i} is needs-confirm: its facts are not confirmed yet")
    if errs:
        print("\n".join(f"  error  {e}" for e in errs))
        return 1
    src = " ".join(bank.text_of(i) for i in ids)
    words = len([w for w in text.split() if re.search(r"\w", w)])
    secs = round(words / WPM * 60)
    lo, hi = SECONDS.get(kind, SECONDS_DEFAULT)
    span = f"{lo // 60}:{lo % 60:02d} to {hi // 60}:{hi % 60:02d}"
    print(f"{words} words: about {secs // 60}:{secs % 60:02d} spoken at {WPM} words a minute "
          f"(a first telling{' of a pitch' if kind == 'pitch' else ''}: {span}).")
    if secs < lo:
        warns.append("short: a beat is probably missing")
    elif secs > hi:
        warns.append("long: cut the situation first, then the actions that do not show your decision")
    for x in untraced(text, src):
        errs.append(f"“{x}” is not in {', '.join(ids)}: say the bank’s figure, or add the fact through "
                    f"cv-tailor Workflow B if you can confirm it")
    for s in bank.never:
        if lower(s) in lower(text):
            errs.append(f"“{s}” is on letter.never: leave it out")
    low = lower(text)
    me = len(re.findall(r"\b(?:i|i'm|i've|i'd|me|my)\b", low))
    we = len(re.findall(r"\b(?:we|we're|we've|we'd|us|our)\b", low))
    print(f"I/me/my {me}, we/us/our {we}.")
    if we > me:
        warns.append("more “we” than “I”: the interviewer cannot tell which part was yours (credit the team for theirs)")
    found = [h for h in HEDGES if re.search(rf"\b{re.escape(h)}\b", low)]
    if found:
        warns.append(f"hedges: {', '.join(found)}")
    for e in errs:
        print(f"  error  {e}")
    for w in warns:
        print(f"  warn   {w}")
    if not errs and not warns:
        print("  no errors or warnings")
    return 1 if errs else 0


# ---------- main ----------

def main():
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # `map | head` ends quietly
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["lint", "map", "next", "check", "validate-question"])
    ap.add_argument("file", nargs="?", help="check: answer text (default: stdin); validate-question: draft YAML")
    ap.add_argument("--workspace", default=".")
    ap.add_argument("--job", help="a posting in jobs/: its interview_roles select eligible questions")
    ap.add_argument("--roles", help="comma-separated interview roles; overrides the posting's tags")
    ap.add_argument("--recipe", help="map: list the CV lines of this version")
    ap.add_argument("--caps", help="comma-separated taxonomy caps: questions testing the most of them first")
    ap.add_argument("--kind", choices=KINDS)
    ap.add_argument("--question", help="next: request this card; validate-question: refine this existing ID")
    ap.add_argument("--form-turn", type=int, help="next: number of prior asks of this question, to rotate its forms")
    ap.add_argument("--src", help="check: the story, entry and view ids the answer draws on")
    a = ap.parse_args()
    if a.form_turn is not None and (a.cmd != "next" or a.form_turn < 0):
        ap.error("--form-turn requires next and a nonnegative count")
    ws = pathlib.Path(a.workspace).resolve()
    bank = Bank(ws)
    if a.cmd == "lint":
        sys.exit(lint(bank))
    if a.cmd == "validate-question":
        if not a.file:
            ap.error("validate-question needs a draft YAML file")
        sys.exit(validate_question(bank, a.file, a.question))
    if a.cmd == "check":
        if not a.src:
            ap.error("check needs --src: the story, entry and view ids the answer draws on")
        text = pathlib.Path(a.file).read_text(encoding="utf-8") if a.file and a.file != "-" else sys.stdin.read()
        sys.exit(check(bank, [i.strip() for i in a.src.split(",") if i.strip()], text, a.kind))
    caps = [c.strip() for c in a.caps.split(",") if c.strip()] if a.caps else []
    bad = [c for c in caps if c not in bank.caps]
    if bad:
        ap.error(f"unknown caps: {', '.join(bad)}; see taxonomy.caps in bank.yaml")
    job = find_file(ws, a.job, "jobs", ".md") if a.job else None
    roles = None
    if a.roles is not None:
        roles = [role.strip() for role in a.roles.split(",")]
        issues = _role_issues(bank, "--roles", roles)
        if issues:
            ap.error("\n".join(issues))
    elif job:
        metadata = front_matter(job)
        issues = _posting_role_issues(bank, job, metadata)
        if issues:
            ap.error("\n".join(issues))
        roles = metadata.get("interview_roles", [])
        if not roles:
            print(f"{job.name}: no interview_roles; using behavioral questions. Pass --roles to add a position.",
                  file=sys.stderr)
    if a.cmd == "map":
        recipe = find_file(ws, a.recipe, "recipes", ".yaml") if a.recipe else None
        sys.exit(cmd_map(bank, roles, caps, a.kind, recipe, job))
    if a.question:
        if a.question not in bank.q:
            ap.error(f"unknown question {a.question}")
        sys.exit(card(bank, bank.q[a.question], a.form_turn))
    q = pick(bank, select(bank, set(roles or ()), set(caps), a.kind))
    if not q:
        sys.exit("no question matches those filters")
    sys.exit(card(bank, q, a.form_turn))


if __name__ == "__main__":
    main()
