#!/usr/bin/env python3
"""Check a CV scorecard against a written rubric. Python standard library only.

The agent decides full / partial / missing and copies a quote from the CV.
This script checks that the quote is in the file, then does the arithmetic.
It does not read a CV and invent a judgment.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

REQUIRED_BUCKETS = ("must", "experience", "nice")


class RubricError(Exception):
    pass


@dataclass
class Line:
    requirement_id: str
    text: str
    bucket: str
    result: str
    points: int
    full_points: int
    evidence: str


@dataclass
class CandidateScore:
    candidate_id: str
    name: str
    total: int
    shortlisted: bool
    blocked: list[str]
    lines: list[Line]
    not_scored: list[str]


def round_half_up(value: Decimal) -> int:
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def allocate_points(total: int, count: int) -> list[int]:
    if count < 1:
        raise RubricError("Cannot allocate points across an empty list.")
    if total < 0:
        raise RubricError("Point buckets cannot be negative.")
    base, remainder = divmod(total, count)
    return [base + 1 if index < remainder else base for index in range(count)]


def partial_points(full_points: int) -> int:
    return round_half_up(Decimal(full_points) / Decimal(2))


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RubricError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise RubricError(f"{path}: expected a JSON object")
    return data


def requirement_rows(spec: dict) -> list[dict]:
    weights = spec.get("weights") or {}
    for bucket in REQUIRED_BUCKETS:
        if bucket not in weights:
            raise RubricError(f"Spec weights must include {bucket}.")
    experience = spec.get("experience")
    if not isinstance(experience, dict):
        raise RubricError("Spec needs an experience object.")
    scale = experience.get("points") or {}
    for key in ("full", "partial", "missing"):
        if key not in scale:
            raise RubricError("Experience points need full, partial, and missing.")
    if int(scale["full"]) != int(weights["experience"]):
        raise RubricError("Experience full points must equal the experience weight.")
    if int(scale["missing"]) != 0:
        raise RubricError("A missing experience row scores 0.")
    musts = spec.get("must_haves")
    nices = spec.get("nice_to_haves")
    if not isinstance(musts, list) or not musts:
        raise RubricError("Spec needs at least one must-have.")
    if not isinstance(nices, list) or not nices:
        raise RubricError("Spec needs at least one nice-to-have.")
    rows: list[dict] = []
    scored_musts = [item for item in musts if not item.get("protected")]
    scored_nices = [item for item in nices if not item.get("protected")]
    if not scored_musts:
        raise RubricError("Every must-have is marked protected. There is nothing to score.")
    must_points = allocate_points(int(weights["must"]), len(scored_musts))
    nice_points = allocate_points(int(weights["nice"]), len(scored_nices)) if scored_nices else []
    must_index = 0
    nice_index = 0
    for item in musts:
        rows.append(_row(item, "must", None if item.get("protected") else must_points[must_index]))
        if not item.get("protected"):
            must_index += 1
    rows.append(
        {
            "id": str(experience["id"]),
            "text": str(experience["text"]),
            "bucket": "experience",
            "protected": False,
            "full_points": int(scale["full"]),
            "scale": {key: int(value) for key, value in scale.items()},
        }
    )
    for item in nices:
        rows.append(_row(item, "nice", None if item.get("protected") else nice_points[nice_index]))
        if not item.get("protected"):
            nice_index += 1
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise RubricError("Requirement ids must be unique.")
    return rows


def _row(item: dict, bucket: str, full_points: int | None) -> dict:
    if "id" not in item or "text" not in item:
        raise RubricError(f"Each {bucket} item needs an id and text.")
    return {
        "id": str(item["id"]),
        "text": str(item["text"]),
        "bucket": bucket,
        "protected": bool(item.get("protected")),
        "full_points": full_points,
        "scale": None,
    }


def load_scorecard(path: Path) -> list[dict[str, str]]:
    try:
        handle = path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise RubricError(f"Cannot read {path}: {exc}") from exc
    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise RubricError(f"{path}: CSV has no header row")
        fields = {(name or "").strip() for name in reader.fieldnames}
        needed = {"candidate_id", "candidate_name", "requirement_id", "result", "evidence", "cv_file"}
        missing = needed - fields
        if missing:
            raise RubricError(f"{path}: missing columns: {', '.join(sorted(missing))}")
        rows = []
        for raw in reader:
            row = {(key or "").strip(): (value or "").strip() for key, value in raw.items() if key}
            if not any(row.get(column) for column in needed):
                continue
            rows.append(row)
    if not rows:
        raise RubricError(f"{path}: no scorecard rows")
    return rows


def points_for(full_points: int, result: str, scale: dict[str, int] | None) -> int:
    key = result.strip().lower()
    allowed = ("full", "partial", "missing")
    if key not in allowed:
        raise RubricError(f"Result must be full, partial, or missing. Got {result!r}.")
    if scale is not None:
        return scale[key]
    if key == "full":
        return full_points
    if key == "partial":
        return partial_points(full_points)
    return 0


def score_rows(spec: dict, card_rows: list[dict[str, str]], quote_root: Path) -> list[CandidateScore]:
    requirements = requirement_rows(spec)
    by_id = {row["id"]: row for row in requirements}
    grouped: dict[str, list[dict[str, str]]] = {}
    order: list[str] = []
    names: dict[str, str] = {}
    files: dict[str, str] = {}
    for row in card_rows:
        candidate_id = row.get("candidate_id", "")
        if not candidate_id:
            raise RubricError("Every scorecard row needs a candidate_id.")
        if candidate_id not in grouped:
            grouped[candidate_id] = []
            order.append(candidate_id)
            names[candidate_id] = row.get("candidate_name", "")
            files[candidate_id] = row.get("cv_file", "")
        if row.get("candidate_name", "") != names[candidate_id]:
            raise RubricError(f"{candidate_id} has two names on the scorecard.")
        if row.get("cv_file", "") != files[candidate_id]:
            raise RubricError(f"{candidate_id} points at two CV files.")
        grouped[candidate_id].append(row)
    if any(not names[candidate_id] for candidate_id in order):
        raise RubricError("Every candidate needs a candidate_name.")

    threshold = int(spec.get("threshold", 70))
    scored = [
        _score_candidate(
            candidate_id,
            names[candidate_id],
            files[candidate_id],
            grouped[candidate_id],
            requirements,
            by_id,
            threshold,
            quote_root,
        )
        for candidate_id in order
    ]
    shortlisted = sorted(
        (item for item in scored if item.shortlisted),
        key=lambda item: (-item.total, item.name),
    )
    rest = sorted(
        (item for item in scored if not item.shortlisted),
        key=lambda item: (-item.total, item.name),
    )
    return shortlisted + rest


def _score_candidate(
    candidate_id: str,
    name: str,
    cv_file: str,
    rows: list[dict[str, str]],
    requirements: list[dict],
    by_id: dict[str, dict],
    threshold: int,
    quote_root: Path,
) -> CandidateScore:
    seen: dict[str, dict[str, str]] = {}
    for row in rows:
        requirement_id = row.get("requirement_id", "")
        if requirement_id not in by_id:
            raise RubricError(f"{name}: unknown requirement {requirement_id}")
        if requirement_id in seen:
            raise RubricError(f"{name}: {requirement_id} is on the scorecard twice")
        seen[requirement_id] = row
    expected = {row["id"] for row in requirements if not row["protected"]}
    missing_rows = expected - set(seen)
    if missing_rows:
        raise RubricError(f"{name}: scorecard is missing {', '.join(sorted(missing_rows))}")
    cv_text = ""
    if cv_file:
        path = (quote_root / cv_file).resolve()
        try:
            cv_text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise RubricError(f"{name}: cannot read CV {cv_file}: {exc}") from exc
    lines: list[Line] = []
    blocked: list[str] = []
    not_scored: list[str] = []
    total = 0
    for requirement in requirements:
        if requirement["protected"]:
            not_scored.append(requirement["text"])
            extra = seen.get(requirement["id"])
            if extra and extra.get("result", "").lower() not in {"", "not_scored"}:
                raise RubricError(
                    f"{name}: {requirement['id']} is protected and was scored. Leave the result not_scored."
                )
            continue
        row = seen[requirement["id"]]
        result = row.get("result", "").lower()
        evidence = row.get("evidence", "")
        if result in {"full", "partial"} and not evidence:
            raise RubricError(f"{name}: {requirement['id']} needs a quote from the CV.")
        if result == "missing" and evidence:
            raise RubricError(f"{name}: a missing row should not carry a quote.")
        if cv_file and evidence and evidence not in cv_text:
            raise RubricError(f"{name}: quote for {requirement['id']} is not in {cv_file}.")
        awarded = points_for(int(requirement["full_points"]), result, requirement["scale"])
        if requirement["bucket"] == "must" and result == "missing":
            blocked.append(requirement["id"])
        total += awarded
        lines.append(
            Line(
                requirement_id=requirement["id"],
                text=requirement["text"],
                bucket=requirement["bucket"],
                result=result,
                points=awarded,
                full_points=int(requirement["full_points"]),
                evidence=evidence,
            )
        )
    return CandidateScore(
        candidate_id=candidate_id,
        name=name,
        total=total,
        shortlisted=total >= threshold and not blocked,
        blocked=blocked,
        lines=lines,
        not_scored=not_scored,
    )


def render_report(spec: dict, scores: list[CandidateScore]) -> str:
    role = spec.get("role", "Role")
    threshold = int(spec.get("threshold", 70))
    parts = [
        f"# Rubric check — {role}",
        "",
        f"Threshold: {threshold}. A missing must-have blocks the shortlist even when the total is higher.",
        "Must-have and nice-to-have points use largest remainder so a full score sums to the bucket.",
        "Partial points are half of that row, rounded half up. The script does not decide full versus partial.",
        "",
    ]
    shortlisted = [item for item in scores if item.shortlisted]
    rest = [item for item in scores if not item.shortlisted]
    parts.append(_group("Shortlist", shortlisted, empty="Nobody passed the rule."))
    parts.append(_group("Not shortlisted", rest, empty="None."))
    not_scored = scores[0].not_scored if scores else []
    if not_scored:
        lines = "\n".join(f"- {text}" for text in not_scored)
    else:
        lines = "None."
    parts.append("## Not scored\n\n" + lines + "\n")
    parts.append(
        "A person decides who is contacted. Equal totals are listed alphabetically and are a tie.\n"
    )
    return "\n".join(parts).replace("\n\n\n", "\n\n")


def _group(title: str, scores: list[CandidateScore], empty: str) -> str:
    if not scores:
        return f"## {title}\n\n{empty}\n"
    blocks = [f"## {title}", ""]
    for item in scores:
        label = "Shortlist" if item.shortlisted else "Not shortlisted"
        blocks.append(f"### {item.name} — {item.total}/100 — {label}")
        blocks.append("")
        if item.blocked:
            blocks.append(
                "Blocked must-haves: " + ", ".join(item.blocked) + "."
            )
            blocks.append("")
        blocks.append("| Requirement | Result | Points | Quote in the CV |")
        blocks.append("| --- | --- | --- | --- |")
        for line in item.lines:
            quote = line.evidence.replace("|", "/") if line.evidence else "—"
            blocks.append(
                f"| {line.requirement_id}. {line.text} | {line.result} | {line.points} | {quote} |"
            )
        shown = " + ".join(str(line.points) for line in item.lines)
        blocks.append("")
        blocks.append(f"{shown} = {item.total}.")
        blocks.append("")
    return "\n".join(blocks).rstrip() + "\n"


def scores_from_files(spec_path: Path, card_path: Path) -> tuple[dict, list[CandidateScore]]:
    spec = load_json(spec_path)
    rows = load_scorecard(card_path)
    return spec, score_rows(spec, rows, card_path.parent)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check CV rubric arithmetic and quotes.")
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--scorecard", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    try:
        spec, scores = scores_from_files(args.spec, args.scorecard)
        report = render_report(spec, scores)
    except RubricError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    sys.stdout.write(report)
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except BrokenPipeError:
        raise SystemExit(0)
