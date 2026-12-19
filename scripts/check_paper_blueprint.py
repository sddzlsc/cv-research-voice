#!/usr/bin/env python3
"""Validate a paper story/blueprint before drafting or assembly.

Usage:
    python3 scripts/check_paper_blueprint.py paper/_work/blueprint.json

This checks required elements and their cross-references. It cannot judge
whether the story is true, novel, well grounded, or persuasive.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


REQUIRED_STORY = (
    "reader_problem",
    "gap",
    "insight",
    "intervention",
    "main_claim",
    "scope",
)
STORY_LISTS = ("evidence", "non_claims")
REQUIRED_SECTIONS = ("abstract", "introduction", "method", "experiments", "conclusion")
RECOMMENDED_SECTIONS = ("related_work", "discussion_limitations")
ALLOWED_LANGUAGES = {"en", "zh", "bilingual"}
ALLOWED_MATERIAL_STATES = {"READY_FOR_DRAFT", "DRAFT_WITH_GAPS", "NOT_READY"}
ALLOWED_CONTRIBUTION_STATES = {"supported", "conditional"}
_BRACKET = re.compile(r"\[([^\[\]]+)\]")
_PLACEHOLDER_PREFIX = re.compile(
    r"^(?:TODO|TBD|TBA|FIXME|EVIDENCE NEEDED|CITATION NEEDED|RESULT NEEDED|"
    r"VERIFY|AUTHOR INFO NEEDED|待补|待核|待填|待确认)",
    re.IGNORECASE,
)


def _nonempty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_list(value: object) -> bool:
    return (
        isinstance(value, list)
        and bool(value)
        and all(_nonempty_string(item) for item in value)
    )


def _looks_like_placeholder(value: str) -> bool:
    """Detect author placeholders without flagging [CLS], [1] or [0,1]."""
    for inner in _BRACKET.findall(value):
        token = inner.strip()
        if not token:
            continue
        if re.fullmatch(r"\d+(?:\s*[-,]\s*\d+)*", token):
            continue
        if re.fullmatch(r"[A-Z][A-Z0-9_]*", token) and not _PLACEHOLDER_PREFIX.match(token):
            # Special tokens such as [CLS], [SEP], [MASK] and citation markers.
            continue
        return True
    return False


def _placeholder_fields(value: object, path: str = "") -> List[str]:
    found: List[str] = []
    if isinstance(value, str):
        if _looks_like_placeholder(value):
            found.append(path or "<root>")
    elif isinstance(value, dict):
        for key, item in value.items():
            found.extend(_placeholder_fields(item, f"{path}.{key}" if path else str(key)))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(_placeholder_fields(item, f"{path}[{index}]"))
    return found


def validate(payload: object) -> Tuple[List[str], List[str], Dict[str, int]]:
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(payload, dict):
        return ["blueprint root must be a JSON object"], warnings, {}

    if payload.get("version") != 1:
        errors.append("version must be 1")
    if not _nonempty_string(payload.get("working_title")):
        errors.append("working_title is required")
    if payload.get("language") not in ALLOWED_LANGUAGES:
        errors.append(f"language must be one of {', '.join(sorted(ALLOWED_LANGUAGES))}")
    if not _nonempty_string(payload.get("target")):
        errors.append("target is required (use 'generic CV short paper' if undecided)")
    material_status = payload.get("material_status")
    if material_status not in ALLOWED_MATERIAL_STATES:
        errors.append(
            f"material_status must be one of {', '.join(sorted(ALLOWED_MATERIAL_STATES))}"
        )

    story = payload.get("story")
    if not isinstance(story, dict):
        errors.append("story must be an object")
        story = {}
    else:
        for field in REQUIRED_STORY:
            if not _nonempty_string(story.get(field)):
                errors.append(f"story.{field} is required")
        for field in STORY_LISTS:
            if not _string_list(story.get(field)):
                errors.append(f"story.{field} must be a non-empty list of strings")

    sections = payload.get("sections")
    section_ids: Set[str] = set()
    word_budgets = 0
    if not isinstance(sections, list) or not sections:
        errors.append("sections must be a non-empty list")
        sections = []
    for index, section in enumerate(sections):
        label = f"sections[{index}]"
        if not isinstance(section, dict):
            errors.append(f"{label}: must be an object")
            continue
        section_id = section.get("id")
        if not _nonempty_string(section_id):
            errors.append(f"{label}: missing non-empty id")
        elif section_id in section_ids:
            errors.append(f"{label}: duplicate section id {section_id!r}")
        else:
            section_ids.add(section_id)
            label = f"section {section_id!r}"
        if not _nonempty_string(section.get("title")):
            errors.append(f"{label}: title is required")
        if not _nonempty_string(section.get("job")):
            errors.append(f"{label}: job is required")
        for handoff_field in ("entry_question", "exit_answer", "handoff_to_next"):
            if not _nonempty_string(section.get(handoff_field)):
                errors.append(f"{label}: {handoff_field} is required")
        budget = section.get("word_budget")
        if isinstance(budget, bool) or not isinstance(budget, int) or budget <= 0:
            errors.append(f"{label}: word_budget must be a positive integer")
        else:
            word_budgets += budget
        jobs = section.get("paragraph_jobs")
        if not _string_list(jobs):
            errors.append(f"{label}: paragraph_jobs must be a non-empty list of strings")
        evidence = section.get("evidence")
        if not _string_list(evidence):
            errors.append(f"{label}: evidence must be a non-empty list of anchors")
    for required in REQUIRED_SECTIONS:
        if required not in section_ids:
            errors.append(f"missing required section id {required!r}")
    for recommended in RECOMMENDED_SECTIONS:
        if recommended not in section_ids:
            warnings.append(
                f"recommended section id {recommended!r} is absent; if it is folded into "
                "another section, record that in that section's job"
            )
    order = {section_id: index for index, section_id in enumerate(
        section.get("id") for section in sections if isinstance(section, dict)
    )}
    core_order = ("abstract", "introduction", "method", "experiments", "conclusion")
    if all(name in order for name in core_order):
        positions = [order[name] for name in core_order]
        if positions != sorted(positions):
            errors.append(
                "core section order must be abstract -> introduction -> method -> "
                "experiments -> conclusion"
            )
    if sections and isinstance(sections[0], dict) and sections[0].get("id") != "abstract":
        warnings.append("the first declared section is normally 'abstract'")
    if sections and isinstance(sections[-1], dict) and sections[-1].get("id") != "conclusion":
        errors.append("the last declared section must be 'conclusion'")
    if "related_work" in order and "introduction" in order and "conclusion" in order:
        if not (order["introduction"] < order["related_work"] < order["conclusion"]):
            warnings.append(
                "related_work is normally placed after introduction and before conclusion"
            )
    if "discussion_limitations" in order and "experiments" in order and "conclusion" in order:
        if not (
            order["experiments"]
            < order["discussion_limitations"]
            < order["conclusion"]
        ):
            warnings.append(
                "discussion_limitations is normally placed after experiments and before conclusion"
            )

    contributions = payload.get("contributions")
    contribution_ids: Set[str] = set()
    if not isinstance(contributions, list) or not contributions:
        errors.append("contributions must be a non-empty list")
        contributions = []
    for index, contribution in enumerate(contributions):
        label = f"contributions[{index}]"
        if not isinstance(contribution, dict):
            errors.append(f"{label}: must be an object")
            continue
        contribution_id = contribution.get("id")
        if not _nonempty_string(contribution_id):
            errors.append(f"{label}: missing non-empty id")
        elif contribution_id in contribution_ids:
            errors.append(f"{label}: duplicate contribution id {contribution_id!r}")
        else:
            contribution_ids.add(contribution_id)
            label = f"contribution {contribution_id!r}"
        if not _nonempty_string(contribution.get("claim")):
            errors.append(f"{label}: claim is required")
        section = contribution.get("section")
        if section not in section_ids:
            errors.append(f"{label}: section {section!r} is not a declared section id")
        status = contribution.get("status")
        if status not in ALLOWED_CONTRIBUTION_STATES:
            errors.append(
                f"{label}: status must be one of "
                f"{', '.join(sorted(ALLOWED_CONTRIBUTION_STATES))}"
            )
        evidence = contribution.get("evidence")
        if not isinstance(evidence, list) or not all(
            _nonempty_string(item) for item in evidence
        ):
            errors.append(f"{label}: evidence must be a list of strings")
        elif not evidence:
            errors.append(f"{label}: a listed contribution needs at least one evidence anchor")
        if material_status == "READY_FOR_DRAFT" and status != "supported":
            warnings.append(
                f"{label}: material_status is READY_FOR_DRAFT but status is {status!r}"
            )

    gaps = payload.get("gaps")
    if not (
        isinstance(gaps, list) and all(isinstance(item, str) for item in gaps)
    ):
        errors.append("gaps must be a list of strings (use [] when none)")
    elif material_status == "DRAFT_WITH_GAPS" and not gaps:
        warnings.append("material_status is DRAFT_WITH_GAPS but gaps is empty")

    placeholders = _placeholder_fields(
        {
            key: value
            for key, value in payload.items()
            if key in {"working_title", "target", "story", "contributions", "sections", "gaps"}
        }
    )
    if placeholders:
        preview = ", ".join(placeholders[:8])
        more = "" if len(placeholders) <= 8 else f" (+{len(placeholders) - 8} more)"
        warnings.append(
            f"placeholder-like square brackets remain in {len(placeholders)} field(s): "
            f"{preview}{more}"
        )
    return errors, warnings, {"total_word_budget": word_budgets}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a full-paper story/blueprint before drafting."
    )
    parser.add_argument("blueprint", help="path to _work/blueprint.json")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit 1 when any warning is emitted (default: warnings exit 0)",
    )
    args = parser.parse_args(argv)

    path = Path(args.blueprint)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"[error] cannot read blueprint {path}: {exc}", file=sys.stderr)
        return 2

    errors, warnings, info = validate(payload)
    for error in errors:
        print(f"[error] {error}")
    for warning in warnings:
        print(f"[warning] {warning}")
    print(
        f"\nValidated {path}: {len(errors)} error(s), {len(warnings)} warning(s); "
        f"planned words: {info.get('total_word_budget', 0)}. "
        "Structural checks do not prove the story is true or persuasive."
    )
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
