# Contributing

Thanks for improving these office skills.

## What belongs here

- Clear steps in `skills/<name>/SKILL.md`
- Fictional examples a stranger can run
- A small standard-library script when it checks arithmetic, dates, or structure
- Translations of the README, added the way [docs/i18n/README.md](docs/i18n/README.md) describes

## What does not belong here

- Real CVs, passport numbers, client prices, bank details, or crew lists
- Secrets, API keys, or `.env` files
- Extra wallet addresses. The published USDT and Binance Pay details live only in `PRICING.md`, `README.md`, and `README.my.md`, and those three copies must match. Do not invent another address
- A skill that only works if someone pays. Paid setup is documented in `PRICING.md`. The skill itself stays runnable
- Casino, gambling, or venue advertising of any kind

Sample people and companies stay obviously fictional (`DEMO-` numbers, `@example.com`, "Port Demo"). Do not center the examples on one country. An office timezone and an ISO currency are configuration, not a default nationality.

## Skill format

```text
skills/<name>/SKILL.md
skills/<name>/examples/
skills/<name>/assets/          optional templates
skills/<name>/scripts/         optional, standard library only
skills/<name>/tests/test_*.py  when a script exists
```

Frontmatter needs:

- `name` — lowercase, hyphens, same as the folder
- `description` — what it does and when to use it

Keep the same section headings as the existing skills: Free and paid, When to use, Inputs, Outputs, Steps, Edge cases, Example prompt, Sample files, Stop rule, Check your work, Install.

Follow the [Agent Skills](https://agentskills.io/specification) layout so `npx skills add` can install a folder.

## Before a pull request

```bash
python3 scripts/run_tests.py
node scripts/validate-skills.mjs
```

Read the skill as if you have never seen the repository. Every step should say what file to open and when to stop.

## Releases

User-visible skill changes go in [CHANGELOG.md](CHANGELOG.md). The maintainer tags the release.
