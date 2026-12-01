# AGENTS.md

This repository is a skills pack for small offices, not an application server.

## Do

- Edit skills under `skills/<name>/SKILL.md`
- Keep frontmatter `name` equal to the folder name
- Keep examples fictional, with ISO dates and a stated IANA timezone when a date is "today"
- Run `python3 scripts/run_tests.py` and `node scripts/validate-skills.mjs` before a release
- Update `README.my.md` when the English README changes meaning, or say in the pull request that the translation is now behind

## Don't

- Commit live CVs, crew registers, bank details, or secrets
- Invent prices, tax rates, testimonials, or wallet addresses
- Treat a sample report as a compliance certificate or a sent invoice
- Frame the pack as only for one country. English is the source. Translations are optional files

## Skills

`cv-screener`, `crew-cert-tracker`, `inquiry-faq-bot`, `quote-invoice-drafter`
