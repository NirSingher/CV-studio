import copy
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

import yaml


CLI = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "interview.py"
FORMS = [
    "Tell me about a time you decided whether a release was ready.",
    "Describe a release where you had to make the go/no-go call.",
    "When did you have to make a difficult release-readiness decision?",
]
GENERAL_FORMS = ["Tell me about a hard choice you made.", "Describe a difficult decision you made."]


def question(qid, tags):
    return {
        "id": qid,
        "kind": "decision",
        "tags": tags,
        "forms": FORMS.copy(),
        "probes": ["What would have made you wait?", "What did you check after release?"],
        "rubric": {"decision": {
            "good": ["Names an alternative.", "Explains the reversal criterion."],
            "bad": ["Describes only rollout tasks.", "Treats approval as evidence of readiness."],
        }},
        "examples": {
            "good": ["I opted for a pilot and would stop it if errors rose.", "We waited until the rollback rehearsal passed."],
            "bad": ["We deployed after the manager approved it.", "I updated the checklist and sent the release email."],
        },
        "source": "Fictional test fixture",
    }


class QuestionCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.ws = pathlib.Path(temp.name)
        self.bank = self.ws / "bank.yaml"
        self.draft = self.ws / "draft.yaml"
        release = question("q-release", ["build-engineer", "release-manager"])
        maintenance = question("q-maintenance", ["service-operator"])
        maintenance.update(kind="ownership", caps=["delivery"], forms=[
            "Tell me about a recurring maintenance task you took charge of.",
            "Describe recurring maintenance you were personally responsible for.",
        ])
        general = question("q-general", ["behavioral"])
        general["forms"] = GENERAL_FORMS
        del general["examples"]
        self.data = {
            "taxonomy": {
                "caps": {"delivery": "Delivery"},
                "interview_roles": {
                    "build-engineer": "Prepares builds for release",
                    "release-manager": "Decides when releases are ready",
                    "service-operator": "Maintains services",
                },
            },
            "interview": {"questions": [release, maintenance, general]},
        }
        self.save_bank()
        jobs = self.ws / "jobs"
        jobs.mkdir()
        (jobs / "tagged.md").write_text(
            "---\nfamily: legacy\ninterview_roles: [release-manager, service-operator]\n---\n", encoding="utf-8"
        )
        (jobs / "untagged.md").write_text("---\nfamily: legacy\n---\n", encoding="utf-8")

    def save_bank(self):
        self.bank.write_text(yaml.safe_dump(self.data), encoding="utf-8")

    def cli(self, *args, status=0, input_text=None):
        result = subprocess.run([sys.executable, str(CLI), "--workspace", str(self.ws), *map(str, args)],
                                input=input_text, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    @staticmethod
    def mapped(result):
        return re.findall(r"^\*\*(q-[^*]+)\*\*", result.stdout, re.M)

    @staticmethod
    def asks(result):
        return re.findall(r"^Ask:\s+“(.+)”$", result.stdout, re.M)

    def validate(self, draft, *args, status=0):
        self.draft.write_text(yaml.safe_dump(draft), encoding="utf-8")
        return self.cli("validate-question", self.draft, *args, status=status)

    def test_role_filter_is_an_or_and_keeps_behavioral(self):
        self.assertEqual(self.mapped(self.cli("map", "--job", "tagged")), ["q-release", "q-maintenance", "q-general"])
        self.assertEqual(self.mapped(self.cli("map", "--roles", "release-manager")), ["q-release", "q-general"])
        self.assertEqual(self.mapped(self.cli("map", "--job", "tagged", "--roles", "service-operator")),
                         ["q-maintenance", "q-general"])
        self.assertEqual(self.mapped(self.cli("map")), ["q-release", "q-maintenance", "q-general"])
        legacy = self.cli("map", "--job", "untagged")
        self.assertEqual(self.mapped(legacy), ["q-general"])
        self.assertIn("no interview_roles", legacy.stderr)
        self.assertIn("unknown interview role", self.cli("next", "--roles", "unknown-role", status=2).stderr)
        self.assertEqual(self.asks(self.cli("next", "--form-turn", 0)), GENERAL_FORMS[:1])

    def test_cap_priorities_and_kind_apply_to_role_selection(self):
        self.assertEqual(self.mapped(self.cli("map", "--job", "tagged", "--caps", "delivery")),
                         ["q-maintenance", "q-release", "q-general"])
        self.assertEqual(self.mapped(self.cli("map", "--job", "tagged", "--kind", "ownership")), ["q-maintenance"])

    def test_sampling_and_rotation_choose_one_form(self):
        for turn, form in enumerate([*FORMS, FORMS[0]]):
            card = self.cli("next", "--question", "q-release", "--form-turn", turn)
            self.assertEqual(self.asks(card), [form])
        sampled = self.asks(self.cli("next", "--question", "q-release"))
        self.assertIn(sampled, [[form] for form in FORMS])
        self.assertEqual(self.asks(self.cli("next", "--form-turn", 3)), GENERAL_FORMS[1:])
        self.assertIn("nonnegative count", self.cli("next", "--form-turn", -1, status=2).stderr)

    def test_card_keeps_all_probes_anchors_and_examples(self):
        q = self.data["interview"]["questions"][0]
        card = self.cli("next", "--question", q["id"], "--form-turn", 0).stdout
        for text in [*FORMS[1:], *q["probes"], *q["rubric"]["decision"]["good"], *q["rubric"]["decision"]["bad"],
                     *q["examples"]["good"], *q["examples"]["bad"], q["source"]]:
            self.assertIn(text, card)

    def test_draft_validation_and_refinement_do_not_save(self):
        before = self.bank.read_bytes()
        self.validate(question("q-new", ["build-engineer", "service-operator"]))
        q = question("q-release", ["build-engineer", "service-operator"])
        self.assertIn("id is already in the bank", self.validate(q, status=1).stderr)
        self.validate(q, "--question", "q-release")
        bad = self.validate(q, "--question", "q-general", status=1)
        self.assertIn("must use the existing question id", bad.stderr)
        self.assertEqual(self.bank.read_bytes(), before)

    def test_rejects_bad_tags_forms_and_arrays(self):
        base = question("q-new", ["build-engineer"])
        for path, invalid, error in [
            (("tags",), ["behavioral", "build-engineer"], "behavioral must be the only tag"),
            (("tags",), ["unknown-role"], "unknown interview role"),
            (("forms",), [FORMS[0]], "expected 2 to 3"),
            (("forms",), [*FORMS, "Fourth form"], "expected 2 to 3"),
            (("forms",), [FORMS[0], FORMS[0].lower()], "duplicate items"),
            (("probes",), "What happened?", "q-new.probes: expected an array"),
            (("rubric", "decision", "good"), "Makes a decision", "q-new.rubric.decision.good: expected an array"),
            (("rubric", "decision", "bad"), [], "q-new.rubric.decision.bad: expected at least 1"),
            (("examples", "bad"), [" "], "q-new.examples.bad: expected an array"),
            (("source",), " ", "missing a nonblank source"),
            (("caps",), ["unknown-cap"], "unknown cap"),
            (("ask",), FORMS[0], "unknown question field 'ask'"),
        ]:
            with self.subTest(path=path, invalid=invalid):
                draft = copy.deepcopy(base)
                node = draft
                for key in path[:-1]:
                    node = node[key]
                node[path[-1]] = invalid
                self.assertIn(error, self.validate(draft, status=1).stderr)
        del base["examples"]
        self.assertIn("q-new.examples: expected exactly good and bad arrays", self.validate(base, status=1).stderr)

    def test_lint_reports_malformed_posting_roles(self):
        (self.ws / "jobs/tagged.md").write_text("---\ninterview_roles: build-engineer\n---\n", encoding="utf-8")
        self.assertIn("tagged.md.interview_roles: expected an array", self.cli("lint", status=1).stdout)
        self.assertIn("tagged.md.interview_roles: expected an array", self.cli("map", "--job", "tagged", status=2).stderr)

    def test_lint_reports_malformed_and_duplicate_questions(self):
        questions = self.data["interview"]["questions"]
        questions.extend([None, copy.deepcopy(questions[0])])
        self.data["taxonomy"]["interview_roles"]["behavioral"] = "Reserved tag"
        self.save_bank()
        report = self.cli("lint", status=1).stdout
        for message in ("question: expected a YAML mapping", "q-release: id already used by a question",
                        "taxonomy.interview_roles: invalid role or description for 'behavioral'"):
            self.assertIn(message, report)

    def test_calibration_examples_do_not_count_as_answer_evidence(self):
        release = self.data["interview"]["questions"][0]
        release["examples"]["good"] = ["I ran a pilot for 45 days before committing to a release."]
        self.data.update(roles={}, achievements=[{
            "id": "a-pilot", "i": "I ran a pilot for 7 days.", "rating": 8, "status": "verified",
        }])
        self.data["interview"]["answers"] = [{
            "question": "q-release", "entries": ["a-pilot"], "fit": "strong", "angle": "Explain the pilot.",
            "practised": "2026-01-01", "beats": ["I ran a pilot for 7 days."],
            "scores": dict.fromkeys(("fit", "structure", "ownership", "decision", "evidence", "reflection"), 3),
        }]
        self.save_bank()
        self.assertIn("1 questions with a strong answer", self.cli("lint").stdout)
        self.assertIn("- r8 a-pilot: q-release", self.cli("map", "--roles", "release-manager").stdout)
        self.assertIn("- r8 a-pilot: none", self.cli("map", "--roles", "service-operator").stdout)
        self.assertEqual(self.asks(self.cli("next", "--roles", "release-manager", "--form-turn", 0)), GENERAL_FORMS[:1])
        self.cli("check", "--src", "a-pilot", input_text="I ran a pilot for 7 days.")
        result = self.cli("check", "--src", "a-pilot", input_text=release["examples"]["good"][0], status=1)
        self.assertIn("“45” is not in a-pilot", result.stdout)


if __name__ == "__main__":
    unittest.main()
