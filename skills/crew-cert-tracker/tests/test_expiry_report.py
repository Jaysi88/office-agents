import csv
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import expiry_report as report  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


def write_csv(directory: Path, rows: list[dict[str, str]]) -> Path:
    path = directory / "crew.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=report.COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def row(**overrides: str) -> dict[str, str]:
    base = {column: "" for column in report.COLUMNS}
    base.update(
        {
            "crew_id": "DEMO-C-01",
            "full_name": "Alex Demo",
            "rank": "Able Seaman",
            "vessel": "MV Sample Tide",
            "document_type": "Passport",
            "document_number": "DEMO-PP-0101",
            "issued_date": "2022-08-01",
            "expiry_date": "2027-08-01",
            "issuing_authority": "Demo Authority",
        }
    )
    base.update(overrides)
    return base


class ClassifyTests(unittest.TestCase):
    def test_expiry_day_is_still_in_date(self) -> None:
        status, days = report.classify("2026-12-01", date(2026, 12, 1), 30, 90)
        self.assertEqual((status, days), ("due_soon", 0))

    def test_next_day_is_expired(self) -> None:
        status, days = report.classify("2026-11-30", date(2026, 12, 1), 30, 90)
        self.assertEqual((status, days), ("expired", -1))

    def test_windows_and_bad_values(self) -> None:
        as_of = date(2026, 12, 1)
        self.assertEqual(report.classify("2026-12-31", as_of, 30, 90)[0], "due_soon")
        self.assertEqual(report.classify("2027-01-01", as_of, 30, 90)[0], "upcoming")
        self.assertEqual(report.classify("2027-03-02", as_of, 30, 90)[0], "ok")
        self.assertEqual(report.classify("", as_of, 30, 90)[0], "missing_expiry")
        self.assertEqual(report.classify("03/01/2027", as_of, 30, 90)[0], "bad_date")
        self.assertEqual(report.classify("44927", as_of, 30, 90)[0], "bad_date")

    def test_leap_day(self) -> None:
        status, days = report.classify("2024-02-29", date(2024, 3, 1), 30, 90)
        self.assertEqual((status, days), ("expired", -1))

    def test_soon_window_can_be_today_only(self) -> None:
        self.assertEqual(
            report.classify("2026-12-02", date(2026, 12, 1), 0, 90)[0], "upcoming"
        )


class TimezoneTests(unittest.TestCase):
    def test_office_date_crosses_midnight(self) -> None:
        late = datetime(2026, 12, 1, 23, 30, tzinfo=timezone.utc)
        early = datetime(2026, 12, 1, 0, 30, tzinfo=timezone.utc)
        self.assertEqual(report.office_today("Pacific/Auckland", late), date(2026, 12, 2))
        self.assertEqual(report.office_today("America/Los_Angeles", late), date(2026, 12, 1))
        self.assertEqual(report.office_today("America/Los_Angeles", early), date(2026, 11, 30))

    def test_unknown_timezone(self) -> None:
        with self.assertRaises(report.ReportError):
            report.office_zone("Not/AZone")

    def test_naive_clock_is_rejected(self) -> None:
        with self.assertRaises(report.ReportError):
            report.office_today("UTC", datetime(2026, 12, 1, 12, 0))


class WarningTests(unittest.TestCase):
    def test_issued_after_expiry_and_duplicate_number(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_csv(
                Path(directory),
                [
                    row(
                        issued_date="2026-12-15",
                        expiry_date="2026-12-01",
                        document_number="DEMO-DUP",
                    ),
                    row(
                        full_name="Jordan Demo",
                        crew_id="DEMO-C-02",
                        document_number="DEMO-DUP",
                        document_type="Medical",
                    ),
                ],
            )
            items = report.load_rows(path, date(2026, 12, 1), 30, 90)
            warnings = report.row_warnings(items, date(2026, 12, 1))
        self.assertTrue(any("after expiry" in line for line in warnings))
        self.assertTrue(any("after the as-of date" in line for line in warnings))
        self.assertTrue(any("DEMO-DUP appears 2 times" in line for line in warnings))

    def test_pipe_in_a_note_does_not_break_the_table(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_csv(
                Path(directory),
                [row(notes="keep | this", full_name="Alex | Demo")],
            )
            items = report.load_rows(path, date(2026, 12, 1), 30, 90)
        text = report.table(items)
        self.assertNotIn("Alex | Demo", text)
        self.assertIn("Alex / Demo", text)

    def test_bom_and_header_case(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "crew.csv"
            path.write_text(
                "\ufeffCrew_ID,Full_Name,Rank,Vessel,Document_Type,Document_Number,Issued_Date,Expiry_Date,Issuing_Authority,Notes\n"
                "DEMO-C-01,Alex Demo,AB,MV Sample Tide,Passport,DEMO-PP-1,2022-01-01,2027-01-01,Demo,\n",
                encoding="utf-8",
            )
            items = report.load_rows(path, date(2026, 12, 1), 30, 90)
        self.assertEqual(items[0].full_name, "Alex Demo")

    def test_missing_column_is_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "crew.csv"
            path.write_text("crew_id,full_name\nDEMO,Alex\n", encoding="utf-8")
            with self.assertRaises(report.ReportError):
                report.load_rows(path, date(2026, 12, 1), 30, 90)


class DemoTests(unittest.TestCase):
    def test_pinned_demo_matches_the_script(self) -> None:
        self.assertEqual(report.self_check(), 0)
        text = (ROOT / "examples" / "demo-expiry-report.md").read_text(encoding="utf-8")
        self.assertIn("Office timezone: Europe/London", text)
        self.assertIn("Alex Demo", text)
        self.assertNotIn("Yangon", text)
