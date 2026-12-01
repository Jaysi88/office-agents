import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_replies as checker  # noqa: E402


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class DemoTests(unittest.TestCase):
    def test_demo_replies_pass(self) -> None:
        problems = checker.check_text(
            (EXAMPLES / "company-faq.md").read_text(encoding="utf-8"),
            (EXAMPLES / "replies.md").read_text(encoding="utf-8"),
        )
        self.assertEqual(problems, [])

    def test_spanish_section_is_separate_from_english_hours(self) -> None:
        sections = checker.parse_faq((EXAMPLES / "company-faq.md").read_text(encoding="utf-8"))
        by_title = {section.title: section.body for section in sections}
        self.assertIn("lunes", by_title["Horario de oficina"].lower())
        self.assertNotIn("lunes", by_title["Office hours"].lower())


class RejectionTests(unittest.TestCase):
    def test_invented_amount_fails(self) -> None:
        faq = "## Prices and quotes\n\nThis FAQ has no fixed fee.\n"
        reply = """## Fee
- Channel: email
- Confidence: escalate
- Sources: Prices and quotes

Subject: Fee

The fee is USD 450.

Escalate: a person must set the fee.
"""
        problems = checker.check_text(faq, reply)
        self.assertTrue(any("USD 450" in problem for problem in problems))

    def test_unknown_heading_email_shape_and_partial_marker(self) -> None:
        faq = "## Office hours\n\nMonday to Friday.\n"
        unknown = """## Hours
- Channel: whatsapp
- Confidence: covered
- Sources: Opening times

We are open.
"""
        self.assertTrue(checker.check_text(faq, unknown))
        missing_subject = """## Hours
- Channel: email
- Confidence: covered
- Sources: Office hours

We are open Monday to Friday.
"""
        self.assertTrue(any("Subject" in problem for problem in checker.check_text(faq, missing_subject)))
        chat_subject = """## Hours
- Channel: telegram
- Confidence: covered
- Sources: Office hours

Subject: Hours

We are open Monday to Friday.
"""
        self.assertTrue(any("subject" in problem for problem in checker.check_text(faq, chat_subject)))
        partial = """## Hours
- Channel: whatsapp
- Confidence: partial
- Sources: Office hours

We are open Monday to Friday.
"""
        self.assertTrue(any("Not in the FAQ" in problem for problem in checker.check_text(faq, partial)))
        escalate = """## Hours
- Channel: whatsapp
- Confidence: escalate
- Sources: Office hours

A person should look at this.
"""
        self.assertTrue(any("Escalate:" in problem for problem in checker.check_text(faq, escalate)))

    def test_duplicate_heading_is_an_error(self) -> None:
        with self.assertRaises(checker.ReplyError):
            checker.parse_faq("## Office hours\n\nOne.\n\n## Office hours\n\nTwo.\n")


if __name__ == "__main__":
    unittest.main()
