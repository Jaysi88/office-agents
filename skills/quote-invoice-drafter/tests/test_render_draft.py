import json
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import render_draft as draft  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
ASSETS = ROOT / "assets"


def templates() -> tuple[str, str]:
    return (
        (ASSETS / "draft.md.template").read_text(encoding="utf-8"),
        (ASSETS / "draft.html.template").read_text(encoding="utf-8"),
    )


def render_example(name: str) -> tuple[str, str]:
    profile = json.loads((EXAMPLES / "company.json").read_text(encoding="utf-8"))
    brief = json.loads((EXAMPLES / name).read_text(encoding="utf-8"))
    return draft.render(profile, brief, *templates())


class DemoTests(unittest.TestCase):
    def test_quote_and_invoice_files_match_the_script(self) -> None:
        quote_md, quote_html = render_example("brief-quote.json")
        invoice_md, invoice_html = render_example("brief-invoice.json")
        self.assertEqual((EXAMPLES / "demo-quote.md").read_text(encoding="utf-8"), quote_md)
        self.assertEqual((EXAMPLES / "demo-quote.html").read_text(encoding="utf-8"), quote_html)
        self.assertEqual((EXAMPLES / "demo-invoice.md").read_text(encoding="utf-8"), invoice_md)
        self.assertEqual((EXAMPLES / "demo-invoice.html").read_text(encoding="utf-8"), invoice_html)
        self.assertIn("Subtotal: 750.00 USD", quote_md)
        self.assertIn("Total due: not set", quote_md)
        self.assertIn("not treated as zero", quote_md)
        self.assertIn("Valid until", quote_md)
        self.assertIn("2026-12-15", quote_md)
        self.assertIn("Due date", invoice_md)
        self.assertIn("2026-12-15", invoice_md)
        self.assertIn("Europe/London", quote_md)
        self.assertNotIn("{{", quote_html)
        brief = (EXAMPLES / "brief.md").read_text(encoding="utf-8")
        for snippet in ("USD", "450.00", "150.00", "Sample Line Co."):
            self.assertIn(snippet, brief)

    def test_html_escapes_client_text(self) -> None:
        profile = {"legal_name": "Demo Harbour Office", "timezone": "UTC"}
        brief = {
            "type": "quote",
            "number": "DRAFT-Q-1",
            "issue_date": "2026-12-01",
            "currency": "USD",
            "valid_days": 7,
            "client_name": "<Sample & Co.>",
            "lines": [{"description": "Attendance", "qty": "1", "unit_price": "10.00"}],
        }
        markdown, html = draft.render(profile, brief, *templates())
        self.assertIn("<Sample & Co.>", markdown)
        self.assertIn("&lt;Sample &amp; Co.&gt;", html)
        self.assertNotIn("<Sample & Co.>", html)


class MoneyTests(unittest.TestCase):
    def test_jpy_has_no_decimals_and_usd_rejects_extra_places(self) -> None:
        profile = {"legal_name": "Demo Harbour Office", "timezone": "Asia/Tokyo", "payment_details": "not a bank"}
        brief = {
            "type": "invoice",
            "number": "DRAFT-INV-1",
            "issue_date": "2026-12-01",
            "currency": "JPY",
            "due_days": 0,
            "tax_rate_percent": "10",
            "client_name": "Sample Line Co.",
            "lines": [{"description": "Attendance", "qty": "2", "unit_price": "150"}],
        }
        markdown, _html = draft.render(profile, brief, *templates())
        self.assertIn("Subtotal: 300 JPY", markdown)
        self.assertIn("Tax: 10%: 30 JPY", markdown)
        self.assertIn("Total due: 330 JPY", markdown)
        self.assertNotIn("300.00", markdown)
        brief["currency"] = "USD"
        brief["lines"][0]["unit_price"] = "10.005"
        with self.assertRaises(draft.DraftError):
            draft.render(profile, brief, *templates())

    def test_stated_zero_tax_is_not_a_blank_rate(self) -> None:
        profile = {
            "legal_name": "Demo Harbour Office",
            "tax_id": "DEMO-TAX",
            "payment_details": "Pay by the method written on the appointment.",
            "timezone": "UTC",
        }
        brief = {
            "type": "invoice",
            "number": "DRAFT-INV-2",
            "issue_date": "2026-12-01",
            "currency": "EUR",
            "due_days": 14,
            "tax_rate_percent": "0",
            "client_name": "Sample Line Co.",
            "discount": {"description": "Repeat call", "amount": "50.00"},
            "lines": [{"description": "Attendance", "qty": "1", "unit_price": "450.00"}],
        }
        markdown, _html = draft.render(profile, brief, *templates())
        self.assertIn("Tax: 0%: 0.00 EUR", markdown)
        self.assertIn("Total due: 400.00 EUR", markdown)
        self.assertIn("- None.", markdown)

    def test_missing_price_does_not_publish_a_subtotal(self) -> None:
        profile = {"legal_name": "Demo Harbour Office", "timezone": "UTC"}
        brief = {
            "type": "quote",
            "issue_date": "2026-12-01",
            "currency": "USD",
            "valid_days": 14,
            "client_name": "Sample Line Co.",
            "lines": [
                {"description": "Attendance", "qty": "1", "unit_price": "450.00"},
                {"description": "Launch boat", "qty": "1", "unit_price": ""},
            ],
        }
        markdown, _html = draft.render(profile, brief, *templates())
        self.assertIn("Subtotal: not set", markdown)
        self.assertIn("Total due: not set", markdown)
        self.assertNotIn("Subtotal: 450.00", markdown)

    def test_mixed_currency_and_credit_are_rejected(self) -> None:
        profile = {"legal_name": "Demo Harbour Office"}
        brief = {
            "type": "quote",
            "issue_date": "2026-12-01",
            "currency": "USD",
            "valid_days": 14,
            "client_name": "Sample Line Co.",
            "lines": [
                {"description": "Attendance", "qty": "1", "unit_price": "10.00", "currency": "EUR"}
            ],
        }
        with self.assertRaises(draft.DraftError):
            draft.render(profile, brief, *templates())
        brief["lines"][0]["currency"] = "USD"
        brief["lines"][0]["unit_price"] = "-5.00"
        with self.assertRaises(draft.DraftError):
            draft.render(profile, brief, *templates())


if __name__ == "__main__":
    unittest.main()
