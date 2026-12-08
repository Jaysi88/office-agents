#!/usr/bin/env python3
"""Render a draft quote or invoice from JSON. Python standard library only.

No exchange rates. A blank tax rate stays "not set", which is not a stated zero.
Amounts use the currency's minor units and no thousands separators.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ZERO_DECIMAL = {"JPY", "KRW", "VND", "ISK", "CLP"}
TOKEN = re.compile(r"\{\{([a-z0-9_]+)\}\}")
SKILL_ROOT = Path(__file__).resolve().parents[1]


class DraftError(Exception):
    pass


def minor_units(currency: str) -> int:
    code = currency.strip().upper()
    if len(code) != 3 or not code.isalpha():
        raise DraftError(f"Currency must be a 3-letter ISO code. Got {currency!r}.")
    return 0 if code in ZERO_DECIMAL else 2


def parse_decimal(value: str, label: str) -> Decimal:
    try:
        return Decimal(str(value))
    except Exception as exc:
        raise DraftError(f"{label} is not a number: {value!r}") from exc


def quantize(amount: Decimal, currency: str) -> Decimal:
    quantum = Decimal(10) ** -minor_units(currency)
    return amount.quantize(quantum, rounding=ROUND_HALF_UP)


def money(value: str, currency: str) -> Decimal:
    amount = parse_decimal(value, "Amount")
    exponent = amount.as_tuple().exponent
    places = -exponent if isinstance(exponent, int) and exponent < 0 else 0
    minor = minor_units(currency)
    if places > minor:
        raise DraftError(f"{value} has more decimal places than {currency.upper()} ({minor}).")
    return quantize(amount, currency)


def format_amount(amount: Decimal, currency: str) -> str:
    minor = minor_units(currency)
    quantized = quantize(amount, currency)
    if minor == 0:
        return f"{quantized:.0f}"
    return f"{quantized:.{minor}f}"


def format_qty(qty: Decimal) -> str:
    return format(qty.normalize(), "f")


def format_rate(rate: Decimal) -> str:
    return format(rate.normalize(), "f")


def parse_iso(value: str, label: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise DraftError(f"{label} must be YYYY-MM-DD.") from exc


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DraftError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise DraftError(f"{path}: expected a JSON object")
    return data


def blank(value: object, fallback: str = "not set") -> str:
    text = "" if value is None else str(value).strip()
    return text if text else fallback


def one_line(value: str) -> str:
    return " ".join(value.replace("|", "/").split())


def html_escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fill(template: str, values: dict[str, str]) -> str:
    missing = sorted(set(TOKEN.findall(template)) - set(values))
    if missing:
        raise DraftError(f"Template token has no value: {', '.join(missing)}")

    def replace(match: re.Match[str]) -> str:
        return values[match.group(1)]

    rendered = TOKEN.sub(replace, template)
    leftover = TOKEN.findall(rendered)
    if leftover:
        raise DraftError(f"Unfilled template tokens: {', '.join(leftover)}")
    return rendered


def render(profile: dict, brief: dict, markdown_template: str, html_template: str) -> tuple[str, str]:
    doc_type = str(brief.get("type", "")).lower()
    if doc_type not in {"quote", "invoice"}:
        raise DraftError("Brief type must be quote or invoice.")
    currency = str(brief.get("currency", "")).strip().upper()
    minor_units(currency)
    issue = parse_iso(str(brief.get("issue_date", "")), "issue_date")
    lines_in = brief.get("lines")
    if not isinstance(lines_in, list) or not lines_in:
        raise DraftError("The brief needs at least one line.")
    seller_name = blank(profile.get("legal_name"), "")
    client_name = blank(brief.get("client_name"), "")
    if not seller_name:
        raise DraftError("The company profile needs a legal_name.")
    if not client_name:
        raise DraftError("The brief needs a client_name.")

    built, missing_prices = _lines(lines_in, currency)
    subtotal = sum((row["amount"] for row in built if row["amount"] is not None), Decimal(0))
    complete = not missing_prices
    discount, discount_label = _discount(brief.get("discount"), currency, subtotal, complete)
    tax_rate, tax_amount, tax_value = _tax(
        brief.get("tax_rate_percent"), currency, subtotal, discount, complete
    )
    if doc_type == "quote":
        doc_label = "Quote"
        secondary_label = "Valid until"
        secondary = _offset_date(issue, brief.get("valid_days"), "valid_days")
    else:
        doc_label = "Invoice"
        secondary_label = "Due date"
        secondary = _offset_date(
            issue, brief.get("due_days", profile.get("invoice_terms_days")), "due_days"
        )
    missing = _missing(profile, brief, missing_prices, tax_rate, secondary, doc_type)
    values = {
        "draft_banner": (
            "DRAFT — not sent. A person must check every figure. "
            "This is not a tax invoice until the office assigns a real number and a tax treatment."
        ),
        "doc_label": doc_label,
        "number": blank(brief.get("number"), "DRAFT"),
        "issue_date": issue.isoformat(),
        "secondary_label": secondary_label,
        "secondary_date": secondary,
        "currency": currency,
        "office_timezone": blank(profile.get("timezone")),
        "seller_name": seller_name,
        "seller_address": blank(profile.get("address")),
        "seller_email": blank(profile.get("email")),
        "seller_phone": blank(profile.get("phone")),
        "seller_tax": blank(profile.get("tax_id")),
        "client_name": client_name,
        "client_address": blank(brief.get("client_address")),
        "reference": blank(brief.get("reference")),
        "payment": blank(profile.get("payment_details")),
        "notes": blank(brief.get("notes"), "None."),
        "minor_note": (
            f"{currency} is shown with {minor_units(currency)} decimal places. "
            "No thousands separators. No currency conversion."
        ),
        "lines": "\n".join(
            "| {index} | {description} | {qty} | {unit} | {amount} |".format(
                index=row["index"],
                description=one_line(row["description"]),
                qty=row["qty"],
                unit=row["unit"],
                amount=row["amount_text"],
            )
            for row in built
        ),
        "totals": _totals_md(currency, subtotal, discount, discount_label, tax_value, tax_amount, complete),
        "missing": "\n".join(f"- {item}" for item in missing) if missing else "- None.",
    }
    markdown = fill(markdown_template, values)
    html_values = {key: html_escape(value) for key, value in values.items()}
    html_values["lines"] = "\n".join(
        "<tr>"
        f"<td>{row['index']}</td>"
        f"<td>{html_escape(row['description'])}</td>"
        f"<td class=\"num\">{html_escape(row['qty'])}</td>"
        f"<td class=\"num\">{html_escape(row['unit'])}</td>"
        f"<td class=\"num\">{html_escape(row['amount_text'])}</td>"
        "</tr>"
        for row in built
    )
    html_values["totals"] = _totals_html(
        currency, subtotal, discount, discount_label, tax_value, tax_amount, complete
    )
    html_values["missing"] = (
        "\n".join(f"<li>{html_escape(item)}</li>" for item in missing) if missing else "<li>None.</li>"
    )
    return markdown, fill(html_template, html_values)


def _lines(lines: list, currency: str) -> tuple[list[dict], bool]:
    built: list[dict] = []
    missing_prices = False
    for index, line in enumerate(lines, start=1):
        if not isinstance(line, dict):
            raise DraftError(f"Line {index} must be an object.")
        line_currency = str(line.get("currency", currency)).strip().upper()
        if line_currency != currency:
            raise DraftError(
                f"Line {index} is {line_currency} and the brief is {currency}. This draft does not convert currencies."
            )
        description = str(line.get("description", "")).strip()
        if not description:
            raise DraftError(f"Line {index} needs a description.")
        qty = parse_decimal(str(line.get("qty", "")), f"Line {index} qty")
        if qty <= 0:
            raise DraftError(f"Line {index} qty must be greater than zero.")
        unit_raw = line.get("unit_price")
        if unit_raw is None or str(unit_raw).strip() == "":
            missing_prices = True
            built.append(
                {
                    "index": index,
                    "description": description,
                    "qty": format_qty(qty),
                    "unit": "not set",
                    "amount": None,
                    "amount_text": "not set",
                }
            )
            continue
        unit = money(str(unit_raw), currency)
        if unit < 0:
            raise DraftError(
                f"Line {index} has a negative price. This draft does not write credit notes."
            )
        amount = quantize(qty * unit, currency)
        built.append(
            {
                "index": index,
                "description": description,
                "qty": format_qty(qty),
                "unit": format_amount(unit, currency),
                "amount": amount,
                "amount_text": format_amount(amount, currency),
            }
        )
    return built, missing_prices


def _discount(
    raw: object, currency: str, subtotal: Decimal, complete: bool
) -> tuple[Decimal | None, str]:
    if raw is None or raw == "":
        return None, ""
    if not isinstance(raw, dict):
        raise DraftError("discount must be an object with description and amount.")
    label = str(raw.get("description", "")).strip() or "Discount"
    if raw.get("amount") is None or str(raw.get("amount")).strip() == "":
        raise DraftError("A discount needs an amount, or omit discount.")
    amount = money(str(raw["amount"]), currency)
    if amount < 0:
        raise DraftError("Discount amount cannot be negative.")
    if complete and amount > subtotal:
        raise DraftError("Discount is larger than the subtotal.")
    return amount, label


def _tax(
    raw: object,
    currency: str,
    subtotal: Decimal,
    discount: Decimal | None,
    complete: bool,
) -> tuple[Decimal | None, Decimal | None, str]:
    if raw is None or str(raw).strip() == "":
        return None, None, "not set — not treated as zero"
    rate = parse_decimal(str(raw), "tax_rate_percent")
    if rate < 0:
        raise DraftError("tax_rate_percent cannot be negative.")
    if not complete:
        return rate, None, f"{format_rate(rate)}% — amount not set until every line has a price"
    base = subtotal - (discount or Decimal(0))
    amount = quantize(base * rate / Decimal(100), currency)
    return rate, amount, f"{format_rate(rate)}%: {format_amount(amount, currency)} {currency}"


def _offset_date(issue: date, days: object, label: str) -> str:
    if days is None or str(days).strip() == "":
        return "not set"
    try:
        count = int(str(days))
    except ValueError as exc:
        raise DraftError(f"{label} must be a whole number of days.") from exc
    if count < 0:
        raise DraftError(f"{label} cannot be negative.")
    return (issue + timedelta(days=count)).isoformat()


def _missing(
    profile: dict,
    brief: dict,
    missing_prices: bool,
    tax_rate: Decimal | None,
    secondary: str,
    doc_type: str,
) -> list[str]:
    missing: list[str] = []
    if missing_prices:
        missing.append("One or more line prices.")
    if tax_rate is None:
        missing.append("Tax rate. Omitted tax is not zero.")
    if secondary == "not set":
        name = "Quote validity" if doc_type == "quote" else "Invoice due date"
        missing.append(f"{name}.")
    if not str(profile.get("payment_details") or "").strip():
        missing.append("Payment details. Do not invent an account number.")
    if not str(profile.get("tax_id") or "").strip():
        missing.append("Seller tax ID.")
    if not str(brief.get("number") or "").strip():
        missing.append("Document number. The placeholder DRAFT is not a real number.")
    return missing


def _totals_md(
    currency: str,
    subtotal: Decimal,
    discount: Decimal | None,
    discount_label: str,
    tax_value: str,
    tax_amount: Decimal | None,
    complete: bool,
) -> str:
    lines = [
        "Subtotal: "
        + (f"{format_amount(subtotal, currency)} {currency}" if complete else "not set")
    ]
    if discount is not None:
        lines.append(f"{discount_label}: -{format_amount(discount, currency)} {currency}")
    lines.append(f"Tax: {tax_value}")
    if not complete or tax_amount is None:
        if complete:
            before = format_amount(subtotal - (discount or Decimal(0)), currency)
            lines.append(f"Total before tax: {before} {currency}")
        else:
            lines.append("Total before tax: not set")
        lines.append("Total due: not set")
    else:
        due = format_amount(subtotal - (discount or Decimal(0)) + tax_amount, currency)
        lines.append(f"Total due: {due} {currency}")
    return "\n".join(lines)


def _totals_html(
    currency: str,
    subtotal: Decimal,
    discount: Decimal | None,
    discount_label: str,
    tax_value: str,
    tax_amount: Decimal | None,
    complete: bool,
) -> str:
    def row(label: str, value: str) -> str:
        return (
            f'<tr><th scope="row">{html_escape(label)}</th>'
            f'<td class="num">{html_escape(value)}</td></tr>'
        )

    rows = [
        row(
            "Subtotal",
            f"{format_amount(subtotal, currency)} {currency}" if complete else "not set",
        )
    ]
    if discount is not None:
        rows.append(row(discount_label, f"-{format_amount(discount, currency)} {currency}"))
    rows.append(row("Tax", tax_value))
    if not complete or tax_amount is None:
        before = (
            f"{format_amount(subtotal - (discount or Decimal(0)), currency)} {currency}"
            if complete
            else "not set"
        )
        rows.append(row("Total before tax", before))
        rows.append(row("Total due", "not set"))
    else:
        due = format_amount(subtotal - (discount or Decimal(0)) + tax_amount, currency)
        rows.append(row("Total due", f"{due} {currency}"))
    return "\n".join(rows)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Render a draft quote or invoice.")
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--brief", type=Path, required=True)
    parser.add_argument("--markdown-template", type=Path)
    parser.add_argument("--html-template", type=Path)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args(argv)
    assets = SKILL_ROOT / "assets"
    md_path = args.markdown_template or assets / "draft.md.template"
    html_path = args.html_template or assets / "draft.html.template"
    try:
        markdown, html = render(
            load_json(args.profile),
            load_json(args.brief),
            md_path.read_text(encoding="utf-8"),
            html_path.read_text(encoding="utf-8"),
        )
    except (OSError, DraftError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "draft.md").write_text(markdown, encoding="utf-8")
        (args.out_dir / "draft.html").write_text(html, encoding="utf-8")
        print(f"wrote {args.out_dir / 'draft.md'}")
        print(f"wrote {args.out_dir / 'draft.html'}")
    else:
        sys.stdout.write(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
