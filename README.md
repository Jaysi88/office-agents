# Office Agents

**Free, open-source agents for the paperwork small offices repeat every week.**

Screen CVs against a written job spec, flag crew certificates before they expire, answer client questions from your own FAQ, and draft a quote or invoice a person can check. Built for recruitment agencies, crew and manning agencies, shipping and logistics offices, and any other small office that lives in spreadsheets and documents.

The skills and the code are free under the [MIT license](LICENSE). Setup, hosting, and custom work are optional paid services from [Next Wave Fusion](https://codehub.nextwavefusion.com/).

English is the source language. Other languages are translations of this page, listed below.

## Languages

| Language | File | What is translated |
| --- | --- | --- |
| English | [README.md](README.md) | Source |
| Burmese | [README.my.md](README.my.md) | This page |

To add a language, follow [docs/i18n/README.md](docs/i18n/README.md).

## Who it is for

- Recruitment agencies comparing CVs with a written spec
- Crew and manning agencies tracking passports, medicals, and training dates
- Shipping and logistics offices answering clients and drafting quotes
- Other small offices that repeat the same documents every week

These agents draft, score, and list. A person decides who is hired, which reply is sent, and which invoice goes out. Nothing here is legal, medical, tax, or flag-state advice.

## 30-second quickstart

You need Python 3.9 or newer. Clone the repository and run the sample expiry report. It uses fictional rows and does not use the network:

```bash
git clone https://github.com/Jaysi88/office-agents.git
cd office-agents
python3 skills/crew-cert-tracker/scripts/expiry_report.py \
  --csv skills/crew-cert-tracker/examples/demo-crew-register.csv \
  --timezone Europe/London \
  --as-of 2026-12-01
```

The report is pinned to 1 December 2026 so the output matches [the sample](skills/crew-cert-tracker/examples/demo-expiry-report.md). For a live register, drop `--as-of` and pass your office IANA timezone. Today is that timezone's calendar date, which can differ from the server date near midnight.

To use a skill inside Cursor, Claude, a Grok Bot, or another agent that reads [Agent Skills](https://agentskills.io/specification):

```bash
npx skills add Jaysi88/office-agents
```

Or one skill:

```bash
npx skills add Jaysi88/office-agents --skill cv-screener
```

Then point the agent at the skill and your files. Example:

```text
Use the cv-screener skill.
Spec: skills/cv-screener/examples/job-spec.md
CVs: skills/cv-screener/examples/cvs/
Run the rubric checker. Do not contact anyone.
```

You can also paste a single `SKILL.md` into the agent. The same layout is used in [agent-skills](https://github.com/Jaysi88/agent-skills). Standing instructions for a Grok Bot are in [bots/](bots/README.md).

Check the offline tests:

```bash
python3 scripts/run_tests.py
```

## Agents

| Agent | What it does |
| --- | --- |
| [cv-screener](skills/cv-screener/SKILL.md) | Scores CVs against one job spec and writes a shortlist with quotes, gaps, and interview questions. |
| [crew-cert-tracker](skills/crew-cert-tracker/SKILL.md) | Flags expired and upcoming crew documents from a CSV. Excel template included. Runs offline, in the office timezone. |
| [inquiry-faq-bot](skills/inquiry-faq-bot/SKILL.md) | Drafts WhatsApp, Telegram, or email replies from your FAQ and escalates when the FAQ is silent. |
| [quote-invoice-drafter](skills/quote-invoice-drafter/SKILL.md) | Turns a short brief into a draft quote or invoice (Markdown and HTML). Currency is yours to set. Tax and bank details are never invented. |

Each folder is self-contained: instructions, templates, fictional examples, and, where a calculator helps, a standard-library script with tests.

## Free and paid

**Free:** every skill, template, sample, and script in this repository. Run them on your own files, in your own chat tool.

**Paid, if you want it:** we install the pack, load your FAQ and letterhead, host one agent, or adapt a skill to your forms. Prices are starting points in [PRICING.md](PRICING.md) and can change. The free skills do not require a plan.

USDT only, on the network in the table below. BEP20 and ERC20 share one `0x` address: pick the matching network in your wallet. No NFTs. For a large payment, send a small test first. Confirm the address before you send, then email the transaction hash. Addresses can change; this page is current only on the latest version. Full notes are on the pricing page.

| What you send | Network | Address |
| --- | --- | --- |
| USDT | Tron (TRC20) | `TRuMb8F2DRAnAkkJq28e72SwxSaQjGDNth` |
| USDT | BNB Smart Chain (BEP20) | `0xf8766be6d62f80c7e5f37af4a07f4faca0dac9fe` |
| USDT | Ethereum (ERC20) | `0xf8766be6d62f80c7e5f37af4a07f4faca0dac9fe` |
| Binance Pay (Binance app) | Binance app. Name shown: DreamFaith | https://app.binance.com/uni-qr/2VuuSfAT |

## Your files

The scripts read local files and write a report. They do not upload anything. If you paste a CV or a crew list into a hosted chatbot, that product's terms apply. Do not commit live registers, real CVs, or bank details. The examples use fictional people, `@example.com` addresses, and `DEMO-` document numbers.

## Demo

Screenshots and a GIF are not in this release. When a real recording exists, add the file at `docs/media/demo.gif` and embed it here:

```markdown
![Office Agents demo](docs/media/demo.gif)
```

See [docs/media/README.md](docs/media/README.md). Do not commit a placeholder image.

Until then, the worked examples are the demo:

- [CV shortlist](skills/cv-screener/examples/shortlist.md)
- [Certificate report](skills/crew-cert-tracker/examples/demo-expiry-report.md)
- [FAQ replies](skills/inquiry-faq-bot/examples/replies.md)
- [Draft quote](skills/quote-invoice-drafter/examples/demo-quote.md) and [HTML](skills/quote-invoice-drafter/examples/demo-quote.html)

## Roadmap

No dates. This is the list we mean to grow, not a promise.

- More README translations, using [docs/i18n/README.md](docs/i18n/README.md)
- Office-supplied label lists so reminder drafts can be translated without adding facts
- A PDF of a quote only after a person has cleared the missing-field list
- Hosted email, Telegram, or WhatsApp connectors in the managed tier, not inside the free repository

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and ideas for the next agent belong in [GitHub issues](https://github.com/Jaysi88/office-agents/issues).

## Star

If a skill saves your office an afternoon, star this repository so another office can find it.

## Need it set up for your office?

The skills stay free. If you want them on your letterhead, your FAQ, and a channel your clients already use, [Next Wave Fusion](https://codehub.nextwavefusion.com/) does that as paid setup or a monthly service.

- Email: [jay@nextwavefusion.com](mailto:jay@nextwavefusion.com)
- X: [@JayTun5](https://x.com/JayTun5)
- Prices: [PRICING.md](PRICING.md)

## License

[MIT](LICENSE) — Copyright Next Wave Fusion / Si Thu Tun
