import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "skill", "3h-7dof", "scripts"))
import coverage as cov  # noqa: E402

EX = os.path.join(HERE, "..", "examples")
IDEAS = os.path.join(EX, "10 Idea Register.md")
DECS = os.path.join(EX, "11 Decision Register.md")


def load():
    with open(IDEAS, encoding="utf-8") as f:
        ideas = cov.parse_table(f.read(), ["ID", "Horizon", "DOF", "Disposition", "Coverage"])
    with open(DECS, encoding="utf-8") as f:
        decs = cov.parse_table(f.read(), ["ID", "Ideas", "Status"])
    return ideas, decs


class CoverageTests(unittest.TestCase):
    def test_example_is_valid(self):
        res = cov.analyse(*load())
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["total"], 4)

    def test_primary_cell_and_percentage(self):
        res = cov.analyse(*load())
        self.assertEqual(res["cells"]["DOF4|H1"], {"ideas": 1, "accepted": 1, "represented": 1, "partial": 0})
        self.assertEqual(cov.pct(res["cells"]["DOF4|H1"]), "100%")
        self.assertEqual(cov.pct(res["cells"]["DOF2|H1"]), "0%")
        self.assertEqual(cov.pct(res["cells"]["DOF5|H1"]), "-")

    def test_attention_order(self):
        res = cov.analyse(*load())
        self.assertEqual([a["id"] for a in res["attention"]], ["I-0002", "I-0003"])

    def test_empty_cells_count(self):
        res = cov.analyse(*load())
        self.assertEqual(len(res["empty_cells"]), 21 - 4)

    def test_accepted_without_decision_is_error(self):
        ideas, _ = load()
        res = cov.analyse(ideas, [])
        self.assertTrue(any("I-0001" in e and "no matching decision" in e for e in res["errors"]))

    def test_invalid_values_and_duplicates(self):
        ideas, decs = load()
        bad = dict(ideas[2], Horizon="H9", Disposition="maybe")
        res = cov.analyse(ideas + [bad], decs)
        joined = "\n".join(res["errors"])
        self.assertIn("Duplicate idea ID I-0003", joined)
        self.assertIn("invalid Horizon 'H9'", joined)
        self.assertIn("invalid Disposition", joined)

    def test_unknown_idea_reference(self):
        ideas, decs = load()
        decs = decs + [{"ID": "D-0009", "Ideas": "I-9999", "Status": "accepted", "Decided by": "A"}]
        res = cov.analyse(ideas, decs)
        self.assertTrue(any("unknown idea I-9999" in e for e in res["errors"]))

    def test_represented_needs_section(self):
        ideas, decs = load()
        ideas[0] = dict(ideas[0], **{"Doc section": ""})
        res = cov.analyse(ideas, decs)
        self.assertTrue(any("no Doc section" in e for e in res["errors"]))

    def test_markdown_and_cli(self):
        rc = cov.main(["--ideas", IDEAS, "--decisions", DECS])
        self.assertEqual(rc, 0)
        md = cov.to_markdown(cov.analyse(*load()))
        self.assertIn("| DOF4 New delivery approaches | 1 / 1 / 100% |", md)

    def test_template_tables_parse(self):
        tdir = os.path.join(HERE, "..", "skill", "3h-7dof", "assets", "templates")
        with open(os.path.join(tdir, "idea-register.md"), encoding="utf-8") as f:
            self.assertEqual(cov.parse_table(f.read(), cov.IDEA_COLS), [])
        with open(os.path.join(tdir, "decision-register.md"), encoding="utf-8") as f:
            self.assertEqual(cov.parse_table(f.read(), cov.DECISION_COLS), [])


if __name__ == "__main__":
    unittest.main()
