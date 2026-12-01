---
name: cv-screener
description: >-
  Score each CV against a written job spec and write a shortlist with points,
  quotes copied from the CV, gaps, and interview questions. Use when a
  recruitment agency, crew or manning agency, or other small office is
  screening applicants. The human decides who to contact.
license: MIT
---

# CV screener

Compare each CV only to the written job spec. Copy the quote that supports each point. Say what is missing. Stop there. You do not hire, reject, or contact anyone.

The offline checker at `scripts/score_rubric.py` does the arithmetic and checks that every quote is actually in the CV file. It does not decide full versus partial. You do that, then run the checker so the total cannot drift.

## Free and paid

**Free, in this repository:** the rubric, the scorecard format, the checker, and a fictional worked example. Run it in Cursor, Claude, a Grok Bot, or any agent that can read this file. No account and no network call are required.

**Paid, optional:** [Next Wave Fusion](https://codehub.nextwavefusion.com/) can sit with the team, match the spec format you already use, and review the first shortlists with you. See [PRICING.md](../../PRICING.md). The free skill still runs if you never buy that.

## When to use

- A recruitment agency has one written spec and a set of CVs
- A crew or manning agency is screening shore staff
- Any small office wants the same points, with a reason, every time

Do not score age, date of birth, gender, pregnancy, marital status, religion, ethnicity, caste, nationality, disability, politics, a photo, or the origin of a name. Do not infer any of those from a name, a school, a city, or a photo. If the spec asks for one of them, leave it out of the points and list the line under **Not scored**. In `spec.json`, set `"protected": true` on that item so the checker refuses to add points for it.

## Inputs

- A job spec with must-haves, nice-to-haves, and the experience scale. If a list is missing, ask before scoring.
- One CV per person, as a file or as text the human pasted. If you cannot read a file, skip it and say why.
- A scorecard CSV once you have made the judgments. Columns: `candidate_id`, `candidate_name`, `requirement_id`, `result`, `evidence`, `cv_file`.
- Optional threshold. Default **70 / 100**, and **every must-have must be at least partial**.

`result` is `full`, `partial`, or `missing`. `evidence` is a contiguous quote from that CV, empty when the result is missing. `cv_file` is the path relative to the scorecard. Leave `cv_file` empty only when the CV was pasted in chat and there is no file to check.

## Outputs

1. People who pass, highest score first. Equal scores are a tie, listed by name.
2. Everyone else, with the must-have ids that blocked them.
3. **Not scored** — spec lines you refused to apply.
4. A line that a person, not the agent, decides who is contacted.

For each shortlisted person: the points, the gaps, and up to three interview questions that follow from a gap or from the spec.

## Steps

1. Copy the spec's must-haves, nice-to-haves, and experience scale into `spec.json` using [examples/spec.json](examples/spec.json) as the shape. Do not add requirements the spec forgot.
2. Read each CV. Ignore protected details. Do not merge two files that might be the same person; score both and say they may be duplicates.
3. Fill one scorecard row per requirement per person. Full means the CV states the requirement, including any number of years or any tool the spec names. Partial means the same kind of work but under the bar (too few years, a course or a short internship instead of the daily work, a partial hours overlap). Missing means the CV does not say it. Silence is missing, not a guess.
4. Experience uses the spec's own scale. In the demo that is full 25, adjacent office work 12, and missing 0. Do not replace 12 with half of 25.
5. Run the checker from the repository root:

```bash
python3 skills/cv-screener/scripts/score_rubric.py \
  --spec skills/cv-screener/examples/spec.json \
  --scorecard skills/cv-screener/examples/scorecard.csv
```

6. Write the shortlist from the checker's totals. If your headline and the checker disagree, the checker wins. Fix the scorecard rather than hand-editing the total.
7. Add gaps and interview questions for shortlisted people only. Stop. Do not draft a rejection, an offer, or a message to the applicant unless the human asks, and then mark it as a draft.

## Edge cases

- **Must-have points** are integers that sum to the must-have bucket (default 60) by largest remainder, in spec order. Four must-haves are 15 each. Seven would be 9, 9, 9, 9, 8, 8, 8. Nice-to-haves work the same way against their bucket (default 15).
- **Partial** is half of that row's points, rounded half up (2.5 becomes 3). It is not a feeling.
- A **missing must-have blocks** the shortlist even when the total is 70 or more. Partial does not block.
- A CV in another language: score the sentences you can read. Call the rest unread, not missing, and do not guess a translation into a point.
- Career gaps, parenthood, and being "overqualified" are not penalties unless the spec says so in a way that is not a protected characteristic.
- Salary, visa status, and a photo on the CV are ignored.
- A city name does not prove the person can work the stated hours. The demo spec says this on purpose.
- A second language that is not the language the spec named is missing for that nice-to-have, not partial.
- Two specs, or two roles mixed into one CV pile: score one spec at a time.
- An empty spec, or a spec with no must-haves: stop and ask. Do not invent a rubric from the job title.
- If the checker says a quote is not in the file, you paraphrased. Copy the sentence again.

## Example prompt

```text
Use the cv-screener skill.
Spec: skills/cv-screener/examples/job-spec.md
CVs: skills/cv-screener/examples/cvs/
Fill a scorecard, run scripts/score_rubric.py, and write the shortlist.
Quote the CVs. Do not contact anyone.
```

## Sample files

Fictional people and a fictional employer. Do not replace these files with real applicants inside the git repository.

- Spec: [examples/job-spec.md](examples/job-spec.md) and [examples/spec.json](examples/spec.json)
- CVs: [examples/cvs/](examples/cvs/)
- Scorecard: [examples/scorecard.csv](examples/scorecard.csv)
- Checker output: [examples/rubric-check.md](examples/rubric-check.md)
- Shortlist with gaps and questions: [examples/shortlist.md](examples/shortlist.md)

On this spec, Alex Demo is 98 and shortlisted. Sam Rivera is 47 and Jordan Demo is 36. Both are off the list because a must-have is missing. Sam's Excel, English, and Spanish do not replace the missing crew-document work.

## Stop rule

- The spec has no must-haves, or you cannot read a CV: stop or skip that file. Do not score a blank.
- You want to write "they probably know this": that row is missing.
- The spec asks you to prefer or exclude a protected characteristic: do not score that line.
- The checker and your total disagree: do not deliver until they match.

## Check your work

```bash
python3 skills/cv-screener/scripts/score_rubric.py \
  --spec skills/cv-screener/examples/spec.json \
  --scorecard skills/cv-screener/examples/scorecard.csv
python3 -m unittest skills/cv-screener/tests/test_score_rubric.py
```

- [ ] Every full or partial row quotes a sentence that is in that CV
- [ ] A missing must-have is off the shortlist
- [ ] The headline score is the checker's score
- [ ] Protected details were not scored and were not inferred
- [ ] The report says a person decides who is contacted

## Install

```bash
npx skills add Jaysi88/office-agents --skill cv-screener
```
