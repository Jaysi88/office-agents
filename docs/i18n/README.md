# Translations

[README.md](../../README.md) in English is the source. A translation is another file next to it. Sample CVs, registers, and invoices stay in the language of the fictional office that file describes. They are not translated as a set.

## Current translations

| Code | File | Scope |
| --- | --- | --- |
| en | [README.md](../../README.md) | Source |
| my | [README.my.md](../../README.my.md) | README only |

Prices stay in [PRICING.md](../../PRICING.md), in English, so there is one list of numbers.

## Add a language

1. Copy `README.md` to `README.<code>.md`. Use a short code such as `es`, `fr`, or `my`.
2. Translate the prose. Leave commands, file paths, product names, and currency codes as they are.
3. Add a row to the languages table in `README.md` and in every translated README, including the new one.
4. Do not translate the files under `skills/` unless you are adding an example the skill itself asks for (for instance a FAQ heading in that language). An office writes its own register in its own language.
5. Leave prices in `PRICING.md`. Add `PRICING.<code>.md` only if a native speaker is maintaining it, and link that file from the translated README. Two price lists that drift are worse than one English page.
6. Open a pull request. Someone who writes that language should read it before merge.

Skills stay in English in this version. An office can still put its own language in the FAQ, the job spec, and the spreadsheet. The inquiry skill already shows that with one Spanish heading in the sample FAQ.
