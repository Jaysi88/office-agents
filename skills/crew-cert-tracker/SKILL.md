---
name: crew-cert-tracker
description: >-
  Track crew certificates and other documents from a CSV register and flag
  expired, due-soon, and upcoming dates in the office timezone. Use when a
  crew or manning agency, or a shipping office, needs an offline expiry list.
  It checks dates only. It does not certify compliance.
license: MIT
---

# Crew certificate tracker

Read a register where one row is one document. Compare each ISO expiry date with "today" in the office's timezone. Write a report and reminder drafts. Do not contact anyone.

Certificates expire on a calendar date, not at a UTC instant. Near midnight, today's date in `Pacific/Auckland` can already be tomorrow while `America/Los_Angeles` is still yesterday. Pass the office IANA timezone every time. The checker uses the Python standard library only. It does not phone home.

## Free and paid

**Free, in this repository:** the CSV and Excel templates, the expiry rules, the script, and a fictional register. Run it on a laptop with Python 3.9 or newer. No account is required.

**Paid, optional:** [Next Wave Fusion](https://codehub.nextwavefusion.com/) can host a reminder on a schedule and on one channel you choose. See [PRICING.md](../../PRICING.md). The free script still runs on your own files if you never buy that.

## When to use

- A crewing or manning office keeps passports, medicals, and training dates in a spreadsheet
- A shipping office wants a list of what expires inside 30 and 90 days
- You need the same list without a network connection

Do not use the report as a flag-state, medical, or training-certificate approval. A person looks at the papers before anyone is told to travel or to renew.

## Inputs

- A CSV with this header, also shipped as [assets/crew-register-template.csv](assets/crew-register-template.csv) and [assets/crew-register-template.xlsx](assets/crew-register-template.xlsx):

```text
crew_id,full_name,rank,vessel,document_type,document_number,issued_date,expiry_date,issuing_authority,notes
```

- The office IANA timezone, for example `Europe/London` or `Asia/Singapore`
- Optional windows. Defaults: due soon is 30 days, upcoming is 90 days
- Optional as-of date (`YYYY-MM-DD`) when you are replaying a day. For a live register, omit it and the script uses today's date in the office timezone

Excel users fill the xlsx template, then **Save As CSV UTF-8**. The script reads CSV, including a UTF-8 BOM and headers in any case. It does not read an xlsx file Excel has resaved, because Excel rewrites the workbook. Dates must be text `YYYY-MM-DD`, not an Excel serial and not `03/01/2027`.

Prefer an office code in `document_number`. You do not have to store a full passport number. Keep a live register outside git.

Suggested document names: [references/document-types.md](references/document-types.md). They are a filing reminder, not a compliance list.

## Outputs

A markdown report with counts, then expired, due soon, upcoming, in date, rows to fix, extra warnings, and reminder drafts.

- The expiry date is the last in-date day. The next day is expired.
- Due soon includes today through the soon window.
- Upcoming is after that, through the longer window.
- Reminder drafts cover only expired and due-soon rows, one block per person. They are not sent.
- Blank expiry is "fix the sheet", not a reminder, because there is no date to announce.
- A non-ISO expiry is a bad date, not a guess at day-month order.

## Steps

1. Copy the template. Enter one document per row. Leave an unknown expiry blank.
2. Save CSV UTF-8.
3. From the repository root, with the office timezone:

```bash
python3 skills/crew-cert-tracker/scripts/expiry_report.py \
  --csv path/to/crew-register.csv \
  --timezone Europe/London
```

4. To reproduce the pinned demo (1 December 2026, Europe/London):

```bash
python3 skills/crew-cert-tracker/scripts/expiry_report.py \
  --csv skills/crew-cert-tracker/examples/demo-crew-register.csv \
  --timezone Europe/London \
  --as-of 2026-12-01
```

5. Read **Fix the sheet** and **Check these rows** before the reminder drafts. Correct the register and run the script again.
6. If the office messages people in another language, translate a bullet only with a label list the office wrote. Keep every date and document number exactly as printed. Do not add a fact that is not in the bullet.
7. A person sends any reminder. The script does not.

## Edge cases

- **No timezone passed:** the report uses UTC and says so. Do that only when the office really works in UTC.
- **`--as-of` and `--now` together:** the script stops. One of them sets the day.
- **Unknown timezone** such as `GMT+8`: the script stops. Use an IANA name.
- **Clock without an offset:** the script stops, so a server-local naive clock cannot be mistaken for the office.
- **Expiry today:** due soon, "expires today", not expired.
- **Leap day:** `2024-02-29` checked on `2024-03-01` is one day expired.
- **`--soon-days 0`:** only today is due soon. Later dates fall into upcoming or in date.
- **`--upcoming-days` smaller than `--soon-days`:** the script stops.
- **Issued date after expiry, or after the as-of date:** the row still gets an expiry status, and **Check these rows** names the contradiction.
- **Duplicate `document_number`:** both rows stay, and the warning names the number.
- **Blank `crew_id` or `full_name`:** the row is still listed, with a warning.
- **A pipe or a line break inside a cell:** flattened so the markdown table does not split.
- **Lifetime or "N/A":** bad date. Put a real review date in the sheet or leave expiry blank.
- **Two vessels for one person:** one row per document. Do not merge.
- **Windows the office wants changed:** pass `--soon-days` and `--upcoming-days`. Say the numbers you used at the top of anything you forward.

## Example prompt

```text
Use the crew-cert-tracker skill.
Register: skills/crew-cert-tracker/examples/demo-crew-register.csv
Office timezone: Europe/London
As of: 2026-12-01
Run scripts/expiry_report.py and summarize who needs a reminder.
Do not contact anyone. Do not call this a compliance certificate.
```

## Sample files

Fictional people, fictional document numbers, and a fictional ship. The dates are pinned to 2026-12-01 so the sample report stays stable. For a live sheet, use today's office date instead of that sample date.

- Empty templates: [assets/crew-register-template.csv](assets/crew-register-template.csv), [assets/crew-register-template.xlsx](assets/crew-register-template.xlsx)
- Register: [examples/demo-crew-register.csv](examples/demo-crew-register.csv)
- Report: [examples/demo-expiry-report.md](examples/demo-expiry-report.md)

The demo has two expired documents, two due soon (one of them expires on the as-of day), two upcoming, three in date, one blank expiry, and one expiry written as `March 2027`.

## Stop rule

- The CSV is missing a required column, or it has no rows: stop and show the header. Do not invent rows.
- A date is ambiguous: mark it bad. Do not pick month-first or day-first.
- You do not know the office timezone: ask. Do not assume the server timezone is the office.
- The human asks you to tell a seafarer their certificate is valid for a flag: say this was a date check only.

## Check your work

```bash
python3 skills/crew-cert-tracker/scripts/expiry_report.py --self-check
python3 -m unittest skills/crew-cert-tracker/tests/test_expiry_report.py
```

- [ ] The report states the as-of date and the IANA timezone
- [ ] Today is the office-local date, not an unlabelled server date
- [ ] Non-ISO dates are bad, not guessed
- [ ] Reminder drafts add no fact beyond the bullets
- [ ] The report says it is a date check, not a compliance certificate

## Install

```bash
npx skills add Jaysi88/office-agents --skill crew-cert-tracker
```
