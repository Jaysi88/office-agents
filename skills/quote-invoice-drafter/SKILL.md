---
name: quote-invoice-drafter
description: >-
  Turn a short brief into a draft quote or invoice in Markdown and HTML.
  Use when a shipping office, crew or manning agency, or other small office
  needs a document a person can check before sending. Currency is configurable.
  The draft does not invent tax, rates, or bank details.
license: MIT
---

# Quote and invoice drafter

Fill a plain template from a brief and a company profile. Mark it DRAFT. List every missing fact. A person checks the figures before anything is sent. This is not a tax invoice until the office assigns a real number and a tax treatment.

The script `scripts/render_draft.py` does the arithmetic with the Python standard library. It does not convert currencies and it does not look up a tax rate.

## Free and paid

**Free, in this repository:** the Markdown template, the HTML template, blank JSON shapes, the renderer, and a fictional USD example. Open the HTML in a browser and print it. No account and no network call are required.

**Paid, optional:** [Next Wave Fusion](https://codehub.nextwavefusion.com/) can match your letterhead, numbering, and the fields your accountant already expects. See [PRICING.md](../../PRICING.md). The free templates still render if you never buy that.

## When to use

- A short brief needs to become a quote or an invoice the team can read
- The office works in USD, EUR, or any other ISO currency code, and each document uses one currency
- You want missing tax, missing bank details, and missing prices to stay visible

Do not use it to invent a price the brief does not contain, to convert currencies, or to issue a credit note.

## Inputs

- Company profile JSON. Copy [assets/company-profile.template.json](assets/company-profile.template.json). `legal_name` is required. Leave `tax_id` and `payment_details` empty when you do not have them. `timezone` is an IANA name printed on the draft so the dates are labelled. It does not change the money.
- Brief JSON. Copy [assets/brief.template.json](assets/brief.template.json). Required: `type` (`quote` or `invoice`), `issue_date` (`YYYY-MM-DD`), `currency` (3-letter ISO code), `client_name`, and at least one line with `description` and `qty`.
- `unit_price` may be blank. A blank price is "not set". It is not zero.
- `tax_rate_percent` may be null. Null means the rate is unknown. A stated `0` means the office said the rate is zero. Those are different, and the draft says so.
- Optional `discount` object: `description` and `amount` in the same currency.
- Optional `valid_days` on a quote, or `due_days` on an invoice. If an invoice omits `due_days`, the profile's `invoice_terms_days` is used. If that is also empty, the date is "not set".

Templates the script fills:

- [assets/draft.md.template](assets/draft.md.template)
- [assets/draft.html.template](assets/draft.html.template)

## Outputs

`draft.md` and `draft.html` in the folder you pass as `--out-dir`. Both include:

- A DRAFT banner
- Seller, client, currency, issue date, and either valid-until or due date
- Lines, subtotal, discount, tax, and total
- A missing list

Amounts have no thousands separators, so a laptop in any locale prints the same text. Zero-decimal currencies in this version are JPY, KRW, VND, ISK, and CLP. Every other 3-letter code is shown with 2 decimal places, and the draft says which rule it used. A price with more decimal places than that rule is rejected rather than rounded quietly.

Line totals are the quantity times the unit price, quantized to the currency's minor units, half up. The subtotal is the sum of those line totals.

If any line has no price, the subtotal and the total are "not set". Known line amounts can still show on their own rows. Do not send that draft.

## Steps

1. Copy the profile and the brief from the templates. Fill only facts you were given. A human markdown brief, like [examples/brief.md](examples/brief.md), is transcribed into JSON without adding money, tax, or bank details.
2. Render:

```bash
python3 skills/quote-invoice-drafter/scripts/render_draft.py \
  --profile path/to/company.json \
  --brief path/to/brief.json \
  --out-dir path/to/out
```

3. Read the missing list with the person who will send the document. Do not type a bank account, a tax id, or a tax rate that was not in the profile or the brief.
4. If the office needs different wording, edit the template tokens, not the arithmetic in the output. Tokens look like `{{client_name}}`. The script stops when a token has no value.
5. Stop. The HTML file is a draft to print or attach after a person checks it.

## Edge cases

- **Two currencies on one document:** the script stops. It does not convert. Split the document or pick one currency.
- **Negative price or negative discount:** the script stops. This skill does not write credit notes.
- **Quantity of zero or less:** the script stops.
- **Discount larger than a complete subtotal:** the script stops.
- **Tax omitted:** the line reads "not set — not treated as zero", and "Total due" is not set. "Total before tax" is shown only when every line has a price.
- **Tax stated as 0:** the draft shows a zero tax amount. That happens only because the brief said 0.
- **Extra precision** such as USD `10.005`: the script stops and names the currency's decimal places.
- **Client name with `<` or `&`:** the Markdown keeps the characters. The HTML escapes them.
- **A pipe in a description:** the Markdown cell is flattened so the table does not break. The HTML keeps the words and escapes markup.
- **Blank document number:** the draft shows `DRAFT` and lists the number as missing.
- **`due_days` of 0:** the due date is the issue date. That is a stated choice, not a blank.
- **Payment instructions that are a sentence rather than an account number:** put that sentence in `payment_details`. Do not invent the account behind it.

## Example prompt

```text
Use the quote-invoice-drafter skill.
Profile: skills/quote-invoice-drafter/examples/company.json
Brief: skills/quote-invoice-drafter/examples/brief-quote.json
Render Markdown and HTML. Do not invent tax or a bank account.
```

The invoice example uses the same lines and the profile's 14-day terms:

```bash
python3 skills/quote-invoice-drafter/scripts/render_draft.py \
  --profile skills/quote-invoice-drafter/examples/company.json \
  --brief skills/quote-invoice-drafter/examples/brief-invoice.json \
  --out-dir /tmp/office-agents-invoice
```

## Sample files

Fictional office, fictional client, fictional amounts. Not an offer and not a tax invoice.

- Human brief: [examples/brief.md](examples/brief.md)
- Quote JSON and output: [examples/brief-quote.json](examples/brief-quote.json), [examples/demo-quote.md](examples/demo-quote.md), [examples/demo-quote.html](examples/demo-quote.html)
- Invoice JSON and output: [examples/brief-invoice.json](examples/brief-invoice.json), [examples/demo-invoice.md](examples/demo-invoice.md), [examples/demo-invoice.html](examples/demo-invoice.html)

The sample is USD. Two lines, 450.00 and 150.00 twice, subtotal 750.00. Tax is not set, so the total due is not set. Valid until and the invoice due date are both 2026-12-15. Payment details and the seller tax id are listed as missing.

## Stop rule

- A figure is not in the brief or the profile: leave it unset. Do not browse for a tariff or an exchange rate.
- The script exits with an error: show the message. Do not patch the total by hand.
- The human wants a credit note, a second currency, or a tax treatment you were not given: stop and ask.
- Anyone is about to send the file: remind them it is still a draft until they clear the missing list.

## Check your work

```bash
python3 -m unittest skills/quote-invoice-drafter/tests/test_render_draft.py
```

Open `examples/demo-quote.html` in a browser if you want to see the print layout. The tests do not need a browser.

- [ ] Currency code is the one in the brief, with no conversion
- [ ] Blank tax is labelled not set, and a stated 0 is labelled 0
- [ ] A missing unit price does not produce a subtotal
- [ ] Bank details and tax id appear only when the profile has them
- [ ] The banner still says DRAFT

## Install

```bash
npx skills add Jaysi88/office-agents --skill quote-invoice-drafter
```
