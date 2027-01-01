import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import docs_check  # noqa: E402

TODAY = date(2027, 1, 2)


def problems(kind, change=lambda text: text):
    template = (ROOT / "templates" / f"{kind}.md").read_text(encoding="utf-8").replace(
        "[^source]: Link to the paper", "[^source]: [The paper](https://example.org)")
    return docs_check.check_page(kind, change(template), template, TODAY)


class DocsCheck(unittest.TestCase):
    def test_templates_pass_their_own_check(self):
        for kind in docs_check.KINDS.values():
            self.assertEqual(problems(kind), [], kind)

    def test_mistakes_are_found(self):
        for kind, old, new in (
            ("learn", "## Why it matters\n", ""),
            ("learn", "## Next", "## More"),
            ("learn", "type: learn", "type: kb"),
            ("learn", "description: ", "summary: "),
            ("learn", "1 January 2027", "2027-01-01"),
            ("learn", "1 January 2027", "1 March 2027"),
            ("learn", "a source.[^source]", "a source."),
            ("learn", "](https://example.org)", "]"),
            ("learn", "[^source]: ", "[^other]: "),
            ("runbook", "tested: never", "tested: 1 January 2027"),  # without tested_on
            ("runbook", "Step 1", "Step 2"),
            ("runbook", '!!! success "You should see"', "Look at the screen."),
        ):
            self.assertTrue(problems(kind, lambda text: text.replace(old, new)), (kind, old, new))

    def test_tested_page_passes(self):
        done = "tested: 1 January 2027\ntested_on: Ubuntu"
        self.assertEqual(problems("runbook", lambda text: text.replace("tested: never", done)), [])

    def test_reminder_for_old_facts(self):
        page = "---\nchecked: 1 January 2027\n---\n"
        self.assertFalse(docs_check.is_old(page, date(2027, 6, 1)))
        self.assertTrue(docs_check.is_old(page, date(2027, 8, 1)))

    def test_headings_inside_code_are_ignored(self):
        self.assertEqual(problems("kb", lambda text: text.replace("## Cause\n", "## Cause\n\n```sh\n## not a heading\n```\n")), [])


if __name__ == "__main__":
    unittest.main()
