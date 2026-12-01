#!/usr/bin/env python3
"""Offline crew-certificate expiry report. Python standard library only.

One CSV row is one document. Dates are ISO calendar dates (YYYY-MM-DD).
The expiry date is the last in-date day in the office timezone.
"Today" is the office-local date, which can differ from the server date near midnight.
"""

from __future__ import annotations

import argparse
import csv
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

COLUMNS = [
    "crew_id",
    "full_name",
    "rank",
    "vessel",
    "document_type",
    "document_number",
    "issued_date",
    "expiry_date",
    "issuing_authority",
    "notes",
]

STATUS_ORDER = {
    "expired": 0,
    "due_soon": 1,
    "upcoming": 2,
    "bad_date": 3,
    "missing_expiry": 4,
    "ok": 5,
}

SKILL_ROOT = Path(__file__).resolve().parents[1]
DEMO_CSV = SKILL_ROOT / "examples" / "demo-crew-register.csv"
DEMO_REPORT = SKILL_ROOT / "examples" / "demo-expiry-report.md"
DEMO_AS_OF = date(2026, 12, 1)
DEMO_TIMEZONE = "Europe/London"


class ReportError(Exception):
    pass


@dataclass
class Item:
    crew_id: str
    full_name: str
    rank: str
    vessel: str
    document_type: str
    document_number: str
    issued_date: str
    expiry_raw: str
    issuing_authority: str
    notes: str
    status: str
    days: int | None


def parse_iso(value: str) -> date | None:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def office_zone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise ReportError(
            f"Unknown timezone {name!r}. Use an IANA name such as Europe/London, America/New_York, or UTC."
        ) from exc


def office_today(tz_name: str, now: datetime) -> date:
    if now.tzinfo is None:
        raise ReportError("The clock time must include a timezone offset.")
    return now.astimezone(office_zone(tz_name)).date()


def classify(
    expiry_raw: str, as_of: date, soon_days: int, upcoming_days: int
) -> tuple[str, int | None]:
    text = expiry_raw.strip()
    if not text:
        return "missing_expiry", None
    expiry = parse_iso(text)
    if expiry is None:
        return "bad_date", None
    days = (expiry - as_of).days
    if days < 0:
        return "expired", days
    if days <= soon_days:
        return "due_soon", days
    if days <= upcoming_days:
        return "upcoming", days
    return "ok", days


def load_rows(path: Path, as_of: date, soon_days: int, upcoming_days: int) -> list[Item]:
    try:
        handle = path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise ReportError(f"Cannot read {path}: {exc}") from exc
    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ReportError(f"{path}: CSV has no header row")
        fields = [(name or "").strip().lower() for name in reader.fieldnames]
        missing = [name for name in COLUMNS if name not in fields]
        if missing:
            raise ReportError(f"{path}: missing columns: {', '.join(missing)}")
        items: list[Item] = []
        for raw in reader:
            row = {
                (key or "").strip().lower(): (value or "").strip()
                for key, value in raw.items()
                if key
            }
            if not any(row.get(column) for column in COLUMNS):
                continue
            status, days = classify(
                row.get("expiry_date", ""), as_of, soon_days, upcoming_days
            )
            items.append(
                Item(
                    crew_id=row.get("crew_id", ""),
                    full_name=row.get("full_name", ""),
                    rank=row.get("rank", ""),
                    vessel=row.get("vessel", ""),
                    document_type=row.get("document_type", ""),
                    document_number=row.get("document_number", ""),
                    issued_date=row.get("issued_date", ""),
                    expiry_raw=row.get("expiry_date", ""),
                    issuing_authority=row.get("issuing_authority", ""),
                    notes=row.get("notes", ""),
                    status=status,
                    days=days,
                )
            )
    if not items:
        raise ReportError(f"{path}: no document rows")
    return items


def row_warnings(items: list[Item], as_of: date) -> list[str]:
    warnings: list[str] = []
    seen: dict[str, int] = {}
    for item in items:
        who = item.full_name or item.crew_id or item.document_number or "(blank row)"
        if not item.crew_id:
            warnings.append(f"{who}: crew_id is blank")
        if not item.full_name:
            warnings.append(f"{item.crew_id or who}: full_name is blank")
        number = item.document_number
        if number:
            seen[number] = seen.get(number, 0) + 1
        issued = parse_iso(item.issued_date) if item.issued_date else None
        if item.issued_date and issued is None:
            warnings.append(f"{who} / {item.document_type}: issued_date is not YYYY-MM-DD")
        expiry = parse_iso(item.expiry_raw) if item.expiry_raw else None
        if issued and expiry and issued > expiry:
            warnings.append(
                f"{who} / {item.document_type}: issued_date {issued.isoformat()} is after expiry {expiry.isoformat()}"
            )
        if issued and issued > as_of:
            warnings.append(
                f"{who} / {item.document_type}: issued_date {issued.isoformat()} is after the as-of date"
            )
    for number, count in sorted(seen.items()):
        if count > 1:
            warnings.append(f"document_number {number} appears {count} times")
    return warnings


def day_phrase(status: str, days: int | None) -> str:
    if status == "missing_expiry":
        return "no expiry date"
    if status == "bad_date":
        return "expiry is not YYYY-MM-DD"
    if days is None:
        return ""
    if days < 0:
        gone = abs(days)
        unit = "day" if gone == 1 else "days"
        return f"expired {gone} {unit} earlier"
    if days == 0:
        return "expires today"
    unit = "day" if days == 1 else "days"
    return f"{days} {unit} left"


def cell(value: str) -> str:
    text = value if value else "—"
    return " ".join(text.replace("|", "/").split())


def table(items: list[Item]) -> str:
    header = "| Crew | Rank | Vessel | Document | Number | Expiry | Detail |"
    rule = "| --- | --- | --- | --- | --- | --- | --- |"
    lines = [header, rule]
    for item in items:
        who = f"{cell(item.full_name)} ({cell(item.crew_id)})"
        lines.append(
            "| "
            + " | ".join(
                [
                    who,
                    cell(item.rank),
                    cell(item.vessel),
                    cell(item.document_type),
                    cell(item.document_number),
                    cell(item.expiry_raw),
                    day_phrase(item.status, item.days),
                ]
            )
            + " |"
        )
    return "\n".join(lines)


def reminder_block(items: list[Item]) -> str:
    flagged = [item for item in items if item.status in {"expired", "due_soon"}]
    if not flagged:
        return "No expired or due-soon documents. No reminder drafts.\n"
    order: list[str] = []
    grouped: dict[str, list[Item]] = {}
    for item in flagged:
        key = item.crew_id or item.full_name or item.document_number
        if key not in grouped:
            order.append(key)
            grouped[key] = []
        grouped[key].append(item)
    blocks: list[str] = []
    for key in order:
        group = grouped[key]
        first = group[0]
        vessel = first.vessel or "no vessel on the sheet"
        blocks.append(f"### {cell(first.full_name)} ({cell(first.crew_id)})\n")
        blocks.append(f"{cell(first.rank)}, {vessel}\n")
        for item in group:
            blocks.append(
                f"- {cell(item.document_type)} {cell(item.document_number)}: "
                f"{cell(item.expiry_raw)} — {day_phrase(item.status, item.days)}"
            )
        blocks.append("")
    return "\n".join(blocks).rstrip() + "\n"


def build_report(
    items: list[Item],
    source: str,
    as_of: date,
    tz_name: str,
    soon_days: int,
    upcoming_days: int,
    timezone_was_set: bool,
) -> str:
    counts = Counter(item.status for item in items)
    ordered = sorted(
        items,
        key=lambda item: (
            STATUS_ORDER[item.status],
            item.expiry_raw,
            item.full_name,
            item.document_type,
        ),
    )

    def section(title: str, chosen: list[Item]) -> str:
        if not chosen:
            return f"## {title}\n\nNone.\n"
        return f"## {title}\n\n{table(chosen)}\n"

    def by_status(*statuses: str) -> list[Item]:
        wanted = set(statuses)
        return [item for item in ordered if item.status in wanted]

    zone_line = tz_name if timezone_was_set else f"{tz_name} (no office timezone was passed)"
    count_lines = "\n".join(
        f"| {label} | {counts.get(key, 0)} |"
        for key, label in [
            ("expired", "expired"),
            ("due_soon", "due soon"),
            ("upcoming", "upcoming"),
            ("ok", "in date"),
            ("missing_expiry", "missing expiry"),
            ("bad_date", "bad date"),
        ]
    )
    warnings = row_warnings(items, as_of)
    warning_body = "\n".join(f"- {line}" for line in warnings) if warnings else "None."
    parts = [
        "# Crew certificate report",
        "",
        "**Date check only.** This is not a flag-state, medical, or STCW compliance certificate. A person checks the papers before anyone is contacted.",
        "",
        f"- As of: {as_of.isoformat()}",
        f"- Office timezone: {zone_line}",
        f"- Source: {source}",
        f"- Due soon: expiry in {soon_days} days or less, including today",
        f"- Upcoming: expiry in {upcoming_days} days or less, after the due-soon window",
        "- The expiry date is the last in-date day. Dates are office-local calendar dates, not timestamps.",
        "",
        "## Counts",
        "",
        "| Status | Rows |",
        "| --- | --- |",
        count_lines,
        "",
        section("Expired", by_status("expired")),
        section("Due soon", by_status("due_soon")),
        section("Upcoming", by_status("upcoming")),
        section("In date", by_status("ok")),
        section("Fix the sheet", by_status("missing_expiry", "bad_date")),
        "## Check these rows",
        "",
        warning_body,
        "",
        "## Reminder drafts",
        "",
        "Not sent. One draft per person who has an expired or due-soon document. Do not add facts that are not in the bullets. Translate a bullet only with an office label list, and keep every date and number as written here.",
        "",
        reminder_block(ordered),
    ]
    return "\n".join(parts).replace("\n\n\n", "\n\n")


def xml_escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def inline_row(row_number: int, values: list[str]) -> str:
    cells = []
    for index, value in enumerate(values):
        letter = chr(ord("A") + index)
        cells.append(
            f'<c r="{letter}{row_number}" t="inlineStr"><is><t>{xml_escape(value)}</t></is></c>'
        )
    return f'<row r="{row_number}">{"".join(cells)}</row>'


def worksheet(rows: list[list[str]], freeze: bool) -> str:
    body = "".join(inline_row(index + 1, row) for index, row in enumerate(rows))
    view = ""
    if freeze:
        view = (
            '<sheetViews><sheetView workbookViewId="0">'
            '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
            "</sheetView></sheetViews>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"{view}<sheetData>{body}</sheetData></worksheet>"
    )


def write_template(path: Path) -> None:
    how_to = [
        ["Office Agents crew register template"],
        ["One row is one document, not one person."],
        ["Dates are YYYY-MM-DD. The expiry date is the last in-date day."],
        ["Compare those calendar dates with today in the office IANA timezone."],
        ["Prefer an office code in document_number. A full passport number is optional."],
        ["Save a copy as CSV UTF-8 and run scripts/expiry_report.py."],
        ["Demo rows are in examples/demo-crew-register.csv. This sheet starts empty."],
        ["Do not commit a live crew sheet. Keep real registers outside git."],
    ]
    sheet1 = worksheet([COLUMNS], freeze=True)
    sheet2 = worksheet(how_to, freeze=False)
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>
"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>
"""
    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Crew register" sheetId="1" r:id="rId1"/>
    <sheet name="How to use" sheetId="2" r:id="rId2"/>
  </sheets>
</workbook>
"""
    workbook_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>
"""
    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>
  <fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>
  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>
</styleSheet>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as book:
        book.writestr("[Content_Types].xml", content_types)
        book.writestr("_rels/.rels", rels)
        book.writestr("xl/workbook.xml", workbook)
        book.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        book.writestr("xl/worksheets/sheet1.xml", sheet1)
        book.writestr("xl/worksheets/sheet2.xml", sheet2)
        book.writestr("xl/styles.xml", styles)


def demo_report() -> str:
    items = load_rows(DEMO_CSV, DEMO_AS_OF, 30, 90)
    return build_report(
        items,
        DEMO_CSV.name,
        DEMO_AS_OF,
        DEMO_TIMEZONE,
        30,
        90,
        timezone_was_set=True,
    )


def self_check() -> int:
    items = load_rows(DEMO_CSV, DEMO_AS_OF, 30, 90)
    counts = Counter(item.status for item in items)
    expected = {
        "expired": 2,
        "due_soon": 2,
        "upcoming": 2,
        "ok": 3,
        "missing_expiry": 1,
        "bad_date": 1,
    }
    if dict(counts) != expected:
        print(f"count mismatch: {dict(counts)} != {expected}", file=sys.stderr)
        return 2
    by_number = {item.document_number: item for item in items}
    checks = {
        "DEMO-MED-0101": ("expired", -29),
        "DEMO-SB-0101": ("due_soon", 17),
        "DEMO-YF-0202": ("due_soon", 0),
        "DEMO-BST-0101": ("upcoming", 81),
        "DEMO-PP-0404": ("upcoming", 45),
        "DEMO-COC-0303": ("expired", -61),
        "DEMO-FLAG-0303": ("bad_date", None),
        "DEMO-MED-0202": ("missing_expiry", None),
    }
    for number, (status, days) in checks.items():
        item = by_number[number]
        if item.status != status or item.days != days:
            print(
                f"{number}: got {item.status} {item.days}, want {status} {days}",
                file=sys.stderr,
            )
            return 2
    report = demo_report()
    if not DEMO_REPORT.exists() or DEMO_REPORT.read_text(encoding="utf-8") != report:
        print("demo-expiry-report.md does not match the script output", file=sys.stderr)
        return 2
    if row_warnings(items, DEMO_AS_OF):
        print("demo sheet unexpectedly raised warnings", file=sys.stderr)
        return 2
    template = SKILL_ROOT / "assets" / "crew-register-template.xlsx"
    if not template.exists():
        print(f"missing {template}", file=sys.stderr)
        return 2
    with zipfile.ZipFile(template) as book:
        names = set(book.namelist())
    needed = {"xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/workbook.xml"}
    if not needed <= names:
        print(f"template xlsx missing parts: {needed - names}", file=sys.stderr)
        return 2
    print("crew-cert-tracker demo OK")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build an offline crew certificate expiry report.")
    parser.add_argument("--csv", type=Path, help="Register CSV. One row per document.")
    parser.add_argument("--timezone", help="IANA office timezone, for example Europe/London.")
    parser.add_argument("--as-of", dest="as_of", help="Office-local report date YYYY-MM-DD.")
    parser.add_argument(
        "--now",
        help="Clock time used when --as-of is omitted. ISO-8601 with an offset. Default: current UTC time.",
    )
    parser.add_argument("--soon-days", type=int, default=30)
    parser.add_argument("--upcoming-days", type=int, default=90)
    parser.add_argument("--out", type=Path, help="Also write the markdown report to this path.")
    parser.add_argument("--write-template", type=Path, help="Write an empty Excel template and exit.")
    parser.add_argument("--self-check", action="store_true", help="Check the pinned demo files.")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    try:
        if args.write_template:
            write_template(args.write_template)
            print(f"wrote {args.write_template}")
            return 0
        if args.self_check:
            return self_check()
        if args.csv is None:
            raise ReportError("Pass --csv, --write-template, or --self-check.")
        if args.soon_days < 0 or args.upcoming_days < args.soon_days:
            raise ReportError("upcoming-days must be >= soon-days, and both must be >= 0.")
        tz_name = args.timezone or "UTC"
        office_zone(tz_name)
        if args.as_of and args.now:
            raise ReportError("Pass either --as-of or --now, not both.")
        if args.as_of:
            as_of = parse_iso(args.as_of)
            if as_of is None:
                raise ReportError("--as-of must be YYYY-MM-DD.")
        else:
            if args.now:
                now = datetime.fromisoformat(args.now)
                if now.tzinfo is None:
                    raise ReportError("--now must include a timezone offset.")
            else:
                now = datetime.now(timezone.utc)
            as_of = office_today(tz_name, now)
        items = load_rows(args.csv, as_of, args.soon_days, args.upcoming_days)
        report = build_report(
            items,
            args.csv.name,
            as_of,
            tz_name,
            args.soon_days,
            args.upcoming_days,
            timezone_was_set=args.timezone is not None,
        )
    except ReportError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    sys.stdout.write(report)
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except BrokenPipeError:
        raise SystemExit(0)
