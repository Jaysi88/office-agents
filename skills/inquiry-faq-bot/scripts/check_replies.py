#!/usr/bin/env python3
"""Check FAQ reply drafts against the knowledge file. Python standard library only.

Confirms the structure, the cited headings, and currency amounts.
It cannot tell whether a sentence is a fair paraphrase. The skill still requires that.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

CHANNELS = {"whatsapp", "telegram", "email"}
CONFIDENCE = {"covered", "partial", "escalate"}
HEADING = re.compile(r"^(#{2,3}) (.+?)\s*$", re.MULTILINE)
AMOUNT = re.compile(
    r"(?i)(?:USD|EUR|GBP|SGD|JPY|AUD|CAD|CHF|NZD)\s*\d[\d,]*(?:\.\d+)?"
    r"|[$€£]\s*\d[\d,]*(?:\.\d+)?"
    r"|\d[\d,]*(?:\.\d+)?\s*(?:USD|EUR|GBP|SGD|JPY|AUD|CAD|CHF|NZD)"
)
CHAT_LIMIT = 1500


class ReplyError(Exception):
    pass


@dataclass
class Section:
    title: str
    body: str


@dataclass
class Draft:
    title: str
    channel: str
    confidence: str
    sources: list[str]
    body: str


def parse_faq(text: str) -> list[Section]:
    matches = list(HEADING.finditer(text))
    if not matches:
        raise ReplyError("The FAQ has no ## or ### headings.")
    sections: list[Section] = []
    titles: set[str] = set()
    for index, match in enumerate(matches):
        title = match.group(2).strip()
        if title in titles:
            raise ReplyError(f"Duplicate FAQ heading: {title}")
        titles.add(title)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end() : end].strip()
        sections.append(Section(title, body))
    return sections


def parse_replies(text: str) -> list[Draft]:
    matches = list(re.finditer(r"^## .+$", text, re.MULTILINE))
    if not matches:
        raise ReplyError("The reply file has no ## inquiry headings.")
    drafts: list[Draft] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.end() : end].strip()
        drafts.append(_draft(match.group(0)[3:].strip(), block))
    return drafts


def _draft(title: str, block: str) -> Draft:
    meta: dict[str, str] = {}
    body_lines: list[str] = []
    in_body = False
    for line in block.splitlines():
        if not in_body and line.startswith("- ") and ":" in line and len(meta) < 3:
            name, value = line[2:].split(":", 1)
            meta[name.strip().lower()] = value.strip()
            continue
        in_body = True
        body_lines.append(line)
    try:
        channel = meta["channel"].lower()
        confidence = meta["confidence"].lower()
        sources_raw = meta["sources"]
    except KeyError as exc:
        raise ReplyError(f"{title}: needs Channel, Confidence, and Sources lines.") from exc
    if channel not in CHANNELS:
        raise ReplyError(f"{title}: channel must be whatsapp, telegram, or email.")
    if confidence not in CONFIDENCE:
        raise ReplyError(f"{title}: confidence must be covered, partial, or escalate.")
    sources = [part.strip() for part in sources_raw.split(";") if part.strip()]
    if not sources:
        raise ReplyError(f"{title}: cite at least one FAQ heading in Sources.")
    body = "\n".join(body_lines).strip()
    if not body:
        raise ReplyError(f"{title}: the reply body is empty.")
    return Draft(title, channel, confidence, sources, body)


def check_drafts(sections: list[Section], drafts: list[Draft]) -> list[str]:
    by_title = {section.title: section.body for section in sections}
    problems: list[str] = []
    for draft in drafts:
        missing = [title for title in draft.sources if title not in by_title]
        if missing:
            problems.append(f"{draft.title}: unknown FAQ heading: {', '.join(missing)}")
            continue
        cited = "\n".join(by_title[title] for title in draft.sources)
        if draft.confidence == "partial" and "Not in the FAQ:" not in draft.body:
            problems.append(f"{draft.title}: a partial reply needs a 'Not in the FAQ:' line.")
        if draft.confidence == "escalate" and not re.search(r"(?m)^Escalate:", draft.body):
            problems.append(f"{draft.title}: an escalate reply needs an 'Escalate:' line.")
        if draft.confidence == "covered" and "Escalate:" in draft.body:
            problems.append(f"{draft.title}: a covered reply should not contain Escalate.")
        if draft.channel == "email" and not re.search(r"(?m)^Subject:", draft.body):
            problems.append(f"{draft.title}: an email reply needs a Subject line.")
        if draft.channel in {"whatsapp", "telegram"} and re.search(r"(?m)^Subject:", draft.body):
            problems.append(f"{draft.title}: a chat reply has no subject line.")
        if draft.channel in {"whatsapp", "telegram"} and len(draft.body) > CHAT_LIMIT:
            problems.append(f"{draft.title}: chat reply is longer than {CHAT_LIMIT} characters.")
        for amount in AMOUNT.findall(draft.body):
            if amount not in cited:
                problems.append(
                    f"{draft.title}: amount {amount!r} is not in the cited FAQ sections."
                )
    return problems


def check_text(faq_text: str, reply_text: str) -> list[str]:
    return check_drafts(parse_faq(faq_text), parse_replies(reply_text))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check FAQ reply drafts.")
    parser.add_argument("--faq", type=Path, required=True)
    parser.add_argument("--replies", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        problems = check_text(
            args.faq.read_text(encoding="utf-8"),
            args.replies.read_text(encoding="utf-8"),
        )
    except (OSError, ReplyError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"{args.replies.name}: replies OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
