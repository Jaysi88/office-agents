---
name: inquiry-faq-bot
description: >-
  Draft WhatsApp, Telegram, or email replies from a company FAQ, and escalate
  when the FAQ does not cover the question. Use when a small office wants
  the same answers without invented prices, dates, or promises. A person
  sends the reply.
license: MIT
---

# Inquiry FAQ bot

Answer from the FAQ file in front of you. Cite the headings you used. If the file does not cover the question, say so and hand it to a person. You do not send the message, and you do not look the answer up on the web.

`scripts/check_replies.py` checks the shape of the draft: known headings, channel, confidence, and currency amounts. It cannot tell whether a sentence is a fair paraphrase. You still have to stay inside the cited sections.

## Free and paid

**Free, in this repository:** the reply rules, a fictional FAQ, sample inquiries and drafts, and the checker. Run it in the chat tool you already use. No account is required.

**Paid, optional:** [Next Wave Fusion](https://codehub.nextwavefusion.com/) can host one channel (email, Telegram, or WhatsApp) and keep the FAQ updated from the file you send. Provider fees are quoted before you start. See [PRICING.md](../../PRICING.md). The free skill still drafts replies from a file on your machine if you never buy that.

## When to use

- Clients ask the same questions on WhatsApp, Telegram, or email
- The office has a FAQ or a knowledge file a person maintains
- You want a holding reply, not a guess, when the file is silent

Do not use it to invent a berth, a rate, a visa outcome, a legal opinion, or a promise the FAQ does not make.

## Inputs

- A FAQ in markdown. Every answer lives under a unique `##` or `###` heading. Duplicate headings are an error.
- The inbound message, the channel (`whatsapp`, `telegram`, or `email`), and the language the client wrote in.
- Optional office voice: short and plain is the default.

Add a language by giving it a heading of its own, the way the sample FAQ has `### Horario de oficina` under the English office hours. Reply from that heading when it covers the question. If the client writes in a language with no heading, either draft from the English section and write that a person must check the wording, or escalate when you are not sure of the wording. Do not pretend the FAQ has a translation it does not have.

## Outputs

A draft with this shape. `Sources` is the last metadata line. Separate headings with a semicolon.

```text
## Inquiry — short label

- Channel: whatsapp
- Confidence: covered
- Sources: Heading one; Heading two

Reply body.
```

`Confidence` is one of:

- `covered` — every claim is in the cited sections. No `Escalate:` line.
- `partial` — some of the message is covered. Include a `Not in the FAQ:` line for the rest, and an `Escalate:` line for that rest.
- `escalate` — you cannot answer the ask from the file. Include an `Escalate:` line that tells the colleague what not to promise.

Chat drafts have no `Subject:` line and stay under 1,500 characters. Email drafts start the body with `Subject:`.

The checker rejects a currency amount in the body (`USD 450`, `450 EUR`, `$20`, `€20`, `£20`) unless that same text appears in a cited section. Prices written only as words are not caught by the checker. Do not write those either unless the cited section does.

## Steps

1. Read the whole FAQ once. If two headings contradict each other, stop and show both. Do not pick a winner.
2. Split the client's message into asks. A greeting is not an ask.
3. For each ask, choose the headings that contain the answer. If none do, that ask is an escalation.
4. Write the draft in the client's language only when a heading in that language covers the ask. Otherwise follow the language rule above.
5. Match the channel. WhatsApp and Telegram: a few short lines. Email: subject, greeting, answer, what you did not do, sign-off.
6. Run the checker:

```bash
python3 skills/inquiry-faq-bot/scripts/check_replies.py \
  --faq skills/inquiry-faq-bot/examples/company-faq.md \
  --replies skills/inquiry-faq-bot/examples/replies.md
```

7. Give the draft to a person. Do not send it. Do not copy a passport number, medical detail, or full crew list from the inbound message into the reply. Say the office has the message and a person will handle the documents.

## Edge cases

- **Two asks in one message:** answer the covered part, name the rest, escalate the rest. Confidence is `partial`.
- **A price, a discount, or a guarantee:** only if the cited heading states it. The sample FAQ has no fee, so the sample email has no number.
- **Berth, pilot, terminal, visa, certificate issued by an authority:** if the FAQ says the office does not decide it, say that, and do not sound softer than the FAQ.
- **An attachment you cannot read:** say you cannot read it. Do not describe its contents.
- **A link in the message:** do not open it to complete the answer.
- **Hostile or abusive wording:** one calm holding line and `escalate`. Do not argue.
- **After-hours reply:** mention the next reading time only when the FAQ states it.
- **A response-time promise, a named staff member, or a refund:** only if the FAQ says so.
- **Phone-call notes:** write them as `email` if you need a subject, or ask which channel the draft is for. The checker accepts only the three channels.
- **The client already stated an ETA:** you may repeat that it is their ETA. You may not call it confirmed unless the FAQ says the office confirmed it.

## Example prompt

```text
Use the inquiry-faq-bot skill.
FAQ: skills/inquiry-faq-bot/examples/company-faq.md
Inquiries: skills/inquiry-faq-bot/examples/inquiries.md
Draft replies in the sample shape and run scripts/check_replies.py.
Do not invent a fee or a berth. Do not send the replies.
```

## Sample files

Fictional office, fictional client, fictional contacts. Not a real agency.

- FAQ: [examples/company-faq.md](examples/company-faq.md)
- Inbound messages: [examples/inquiries.md](examples/inquiries.md)
- Drafts: [examples/replies.md](examples/replies.md)

The four drafts cover a WhatsApp document list (`covered`), a Spanish office-hours question answered from the Spanish heading (`covered`), an email that asks for a guaranteed berth and a fee (`escalate`), and a Saturday-plus-berth chat (`partial`).

## Stop rule

- The FAQ is missing, empty, or has two headings with the same name: stop.
- You cannot point at a heading for a sentence you want to send: delete the sentence or escalate.
- The checker fails: fix the draft. Do not tell the human it passed.
- The human asks you to send the message yourself: hand back the draft instead.

## Check your work

```bash
python3 skills/inquiry-faq-bot/scripts/check_replies.py \
  --faq skills/inquiry-faq-bot/examples/company-faq.md \
  --replies skills/inquiry-faq-bot/examples/replies.md
python3 -m unittest skills/inquiry-faq-bot/tests/test_check_replies.py
```

- [ ] Every source heading exists in the FAQ
- [ ] Chat drafts have no subject line; the email draft has one
- [ ] No currency amount appears unless the cited text contains it
- [ ] Partial and escalate drafts name what a person must do
- [ ] Nothing was sent

## Install

```bash
npx skills add Jaysi88/office-agents --skill inquiry-faq-bot
```
