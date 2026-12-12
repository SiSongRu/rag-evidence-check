import unittest
from pathlib import Path

from wiki import collect, compile_wiki, gap_report, load, lookup, wiki_markdown


class WikiTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).parent / "examples"

    def build(self, root):
        return compile_wiki(collect(root / "catalog.json"), load(root / "draft.json"))

    def test_collect_compile_search_and_export(self):
        wiki = self.build(self.root)
        self.assertEqual(lookup(wiki, "audit records")[0]["id"], "support-retention")
        self.assertIn("POL-001 (v1)", wiki_markdown(wiki))
        self.assertEqual([row["status"] for row in gap_report(wiki)],
                         ["evidence-attached", "needs-evidence"])

    def test_updated_sources_reject_old_draft(self):
        with self.assertRaisesRegex(ValueError, "stale"):
            compile_wiki(collect(self.root / "revised/catalog.json"), load(self.root / "draft.json"))

    def test_revised_draft_updates_gap_report(self):
        revised = gap_report(self.build(self.root / "revised"))
        self.assertEqual([row["status"] for row in revised], ["evidence-attached", "evidence-attached"])
        self.assertEqual(revised[1]["evidence"][0]["version"], "v2")

    def test_reject_unverifiable_citation(self):
        draft = load(self.root / "draft.json")
        draft["pages"][0]["controls"][0]["evidence"][0]["quote"] = "This quote does not exist."
        with self.assertRaisesRegex(ValueError, "does not appear"):
            compile_wiki(collect(self.root / "catalog.json"), draft)


if __name__ == "__main__":
    unittest.main()
