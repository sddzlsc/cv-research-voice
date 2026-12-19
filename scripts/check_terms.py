#!/usr/bin/env python3
"""Advisory terminology, abbreviation and paired-number checks.

Examples:
    python3 scripts/check_terms.py --ledger assets/terminology-ledger.csv en.tex zh.md
    python3 scripts/check_terms.py --ledger assets/terminology-ledger.csv --pair en.md zh.md

This detects only explicitly listed variants and simple numeric drift. It
cannot tell a legitimate related concept from a mistranslation.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

try:  # script mode vs package import
    from ._textutil import (
        extract_result_numbers,
        format_percentages,
        line_col,
        mask_for_scan,
    )
except ImportError:  # pragma: no cover - exercised by CLI use
    from _textutil import (
        extract_result_numbers,
        format_percentages,
        line_col,
        mask_for_scan,
    )


REQUIRED_COLUMNS = (
    "concept_id",
    "en_term",
    "zh_term",
    "abbr",
    "avoid_en",
    "avoid_zh",
    "scope",
)


def _edge_pattern(term: str) -> str:
    """Compile a literal term with ASCII-word boundaries where applicable."""
    pattern = re.escape(term.strip())
    if re.match(r"[A-Za-z0-9]", term):
        pattern = r"(?<![A-Za-z0-9])" + pattern
    if re.search(r"[A-Za-z0-9]$", term):
        pattern = pattern + r"(?![A-Za-z0-9])"
    return pattern


def _variants(value: str) -> List[str]:
    return [item.strip() for item in (value or "").split("|") if item.strip()]


def load_ledger(path: Path) -> Tuple[List[dict], List[str]]:
    errors: List[str] = []
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        return [], [f"cannot open ledger {path}: {exc}"]

    with handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        missing = [name for name in REQUIRED_COLUMNS if name not in headers]
        if missing:
            return [], [f"ledger is missing columns: {', '.join(missing)}"]
        rows = list(reader)

    if not rows:
        return [], ["ledger has no concept rows"]

    ids = set()
    seen_en: Dict[str, str] = {}
    seen_zh: Dict[str, str] = {}
    seen_abbr: Dict[str, str] = {}
    rules: List[dict] = []

    for line_number, row in enumerate(rows, start=2):
        cleaned = {key: (row.get(key) or "").strip() for key in REQUIRED_COLUMNS}
        concept_id = cleaned["concept_id"]
        en = cleaned["en_term"]
        zh = cleaned["zh_term"]
        abbr = cleaned["abbr"]
        prefix = f"ledger line {line_number}"
        if not concept_id or not en or not zh:
            errors.append(f"{prefix}: concept_id, en_term and zh_term are required")
            continue
        if concept_id in ids:
            errors.append(f"{prefix}: duplicate concept_id {concept_id!r}")
        ids.add(concept_id)
        en_key, zh_key = en.casefold(), zh.casefold()
        if en_key in seen_en and seen_en[en_key] != concept_id:
            errors.append(
                f"{prefix}: en_term {en!r} duplicates concept {seen_en[en_key]!r}"
            )
        seen_en.setdefault(en_key, concept_id)
        if zh_key in seen_zh and seen_zh[zh_key] != concept_id:
            errors.append(
                f"{prefix}: zh_term {zh!r} duplicates concept {seen_zh[zh_key]!r}"
            )
        seen_zh.setdefault(zh_key, concept_id)
        if abbr:
            abbr_key = abbr.casefold()
            if abbr_key in seen_abbr and seen_abbr[abbr_key] != concept_id:
                errors.append(
                    f"{prefix}: abbreviation {abbr!r} also belongs to "
                    f"{seen_abbr[abbr_key]!r}"
                )
            seen_abbr.setdefault(abbr_key, concept_id)
        for label, canonical, avoid_field in (
            ("en", en, cleaned["avoid_en"]),
            ("zh", zh, cleaned["avoid_zh"]),
        ):
            for variant in _variants(avoid_field):
                if variant.casefold() == canonical.casefold():
                    errors.append(
                        f"{prefix}: avoid_{label} repeats the preferred term {variant!r}"
                    )
                elif variant.casefold() in canonical.casefold():
                    errors.append(
                        f"{prefix}: avoid_{label} {variant!r} is contained in the "
                        f"preferred term {canonical!r}; the checker would always flag it"
                    )
        rules.append(cleaned)
    return rules, errors


def _find_all(patterns: Sequence[re.Pattern], text: str) -> List[Tuple[int, str, re.Pattern]]:
    hits: List[Tuple[int, str, re.Pattern]] = []
    for pattern in patterns:
        for match in pattern.finditer(text):
            hits.append((match.start(), match.group(0), pattern))
    return hits


def _compiled_terms(rule: dict) -> dict:
    def many(values: Iterable[str]) -> List[re.Pattern]:
        return [re.compile(_edge_pattern(value), re.IGNORECASE) for value in values]

    return {
        "canonical_en": many([rule["en_term"]]),
        "canonical_zh": many([rule["zh_term"]]),
        "avoid_en": many(_variants(rule["avoid_en"])),
        "avoid_zh": many(_variants(rule["avoid_zh"])),
    }


def _normalize_for_full_form(value: str) -> str:
    return re.sub(r"[-‐‑–—]", " ", value).casefold()


def _abbrev_pattern(abbr: str) -> re.Pattern:
    return re.compile(_edge_pattern(abbr))  # abbreviations are case-sensitive


_MD_ABSTRACT_HEAD = re.compile(
    r"(?im)^[ \t]{0,3}#{1,6}[ \t]*(?:abstract|摘要)[ \t:：*]*$"
)
_MD_HEAD = re.compile(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+\S")
_TEX_ABSTRACT = re.compile(r"\\begin\{abstract\}.*?\\end\{abstract\}", re.DOTALL)


def _abstract_spans(masked: str) -> List[Tuple[int, int]]:
    """Locate abstract blocks in Markdown or LaTeX, without guessing elsewhere."""
    spans: List[Tuple[int, int]] = []
    for heading in _MD_ABSTRACT_HEAD.finditer(masked):
        end = len(masked)
        following = _MD_HEAD.search(masked, heading.end())
        if following is not None:
            end = following.start()
        spans.append((heading.start(), end))
    for block in _TEX_ABSTRACT.finditer(masked):
        spans.append((block.start(), block.end()))
    if not spans:
        return []
    spans.sort()
    merged: List[Tuple[int, int]] = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _definition_regions(masked: str) -> List[Tuple[int, int, str]]:
    """Split abstract blocks from surrounding text for first-use checks.

    Within the main body, one definition (e.g. in the Introduction) is enough.
    A definition in the abstract does not silently cover the main text.
    """
    spans = _abstract_spans(masked)
    if not spans:
        return [(0, len(masked), "document")]
    regions: List[Tuple[int, int, str]] = []
    previous = 0
    for start, end in spans:
        if start > previous:
            label = "front matter" if previous == 0 else "main text"
            regions.append((previous, start, label))
        regions.append((start, end, "abstract"))
        previous = end
    if previous < len(masked):
        regions.append((previous, len(masked), "main text"))
    return regions or [(0, len(masked), "document")]


def scan_files(
    rules: List[dict], files: Sequence[Path]
) -> Tuple[List[Tuple[str, int, int, str, str]], int]:
    """Return (path, line, col, tag, message), warning count."""
    documents = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        documents.append((path, text, mask_for_scan(text, path.suffix)))

    warnings: List[Tuple[str, int, int, str, str]] = []
    for rule in rules:
        compiled = _compiled_terms(rule)
        concept = rule["concept_id"]
        for path, _text, masked in documents:
            preferred_present = {
                side: bool(
                    _find_all(
                        compiled[f"canonical_{side}"],
                        masked,
                    )
                )
                for side in ("en", "zh")
            }
            for side, label in (("en", "English"), ("zh", "Chinese")):
                for pattern in compiled[f"avoid_{side}"]:
                    hits = list(pattern.finditer(masked))
                    if not hits:
                        continue
                    first = hits[0]
                    line, col = line_col(masked, first.start())
                    preferred = rule[f"{side}_term"]
                    extra = (
                        f" Preferred form {preferred!r} also appears in this file."
                        if preferred_present[side]
                        else f" Preferred form {preferred!r} does not appear in this file."
                    )
                    warnings.append(
                        (
                            str(path),
                            line,
                            col,
                            "term-variant",
                            f"{label} uses ledger variant {first.group(0)!r} "
                            f"{len(hits)}×; preferred: {preferred!r} "
                            f"(concept {concept!r}).{extra}",
                        )
                    )

        if not rule["abbr"]:
            continue
        abbr_pattern = _abbrev_pattern(rule["abbr"])
        for path, _text, masked in documents:
            en_full = _normalize_for_full_form(rule["en_term"])
            zh_full = _normalize_for_full_form(rule["zh_term"])
            for region_start, region_end, region_label in _definition_regions(masked):
                region = masked[region_start:region_end]
                found = abbr_pattern.search(region)
                if found is None:
                    continue
                global_start = region_start + found.start()
                before = region[: found.start()]
                normalized_before = _normalize_for_full_form(before)
                if en_full in normalized_before or zh_full in normalized_before:
                    continue
                line, col = line_col(masked, global_start)
                warnings.append(
                    (
                        str(path),
                        line,
                        col,
                        "abbrev-first-use",
                        f"{found.group(0)!r} appears in the {region_label} before its "
                        f"full form {rule['en_term']!r} / {rule['zh_term']!r} "
                        f"(concept {concept!r}). Define it at first use in that part, "
                        "or disregard if this file is a fragment.",
                    )
                )
    warnings.sort(key=lambda item: (item[0], item[1], item[2], item[3], item[4]))
    return warnings, len(warnings)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check explicit terminology variants, abbreviation first use, and paired result numbers."
    )
    parser.add_argument("files", nargs="*", help="UTF-8 manuscript files (can be bilingual)")
    parser.add_argument("--ledger", required=True, help="CSV terminology ledger")
    parser.add_argument(
        "--pair",
        nargs=2,
        metavar=("EN", "ZH"),
        help="check these two files as an English/Chinese pair and compare result-like numbers",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit 1 if any advisory warning is emitted (default: exit 0)",
    )
    args = parser.parse_args(argv)

    ledger_path = Path(args.ledger)
    rules, ledger_errors = load_ledger(ledger_path)
    if ledger_errors:
        for error in ledger_errors:
            print(f"[ledger error] {error}", file=sys.stderr)
        return 2

    if args.pair and args.files:
        parser.error("use either positional files or --pair, not both")
    if args.pair:
        raw_files = list(args.pair)
    elif args.files:
        raw_files = list(args.files)
    else:
        parser.error("provide files or --pair EN ZH")

    files = [Path(item) for item in raw_files]
    try:
        warnings, count = scan_files(rules, files)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"[error] cannot read input: {exc}", file=sys.stderr)
        return 2

    for path, line, col, tag, message in warnings:
        print(f"{path}:{line}:{col}: [{tag}] {message}")

    if args.pair:
        en_path, zh_path = files
        try:
            en_numbers = extract_result_numbers(en_path.read_text(encoding="utf-8"), en_path.suffix)
            zh_numbers = extract_result_numbers(zh_path.read_text(encoding="utf-8"), zh_path.suffix)
        except (OSError, UnicodeDecodeError) as exc:
            print(f"[error] cannot read paired input: {exc}", file=sys.stderr)
            return 2
        en_only = en_numbers - zh_numbers
        zh_only = zh_numbers - en_numbers
        if en_only or zh_only:
            count += 1
            if en_only:
                print(
                    f"[paired-number] only in EN: {format_percentages(en_only)} "
                    f"({en_path}); check omission, rounding or protocol drift in {zh_path}."
                )
            if zh_only:
                print(
                    f"[paired-number] only in ZH: {format_percentages(zh_only)} "
                    f"({zh_path}); check omission, rounding or protocol drift in {en_path}."
                )
        else:
            print("[paired-number] no unit-bearing / decimal result-number differences detected.")

    print(
        f"\nChecked {len(files)} file(s) against {len(rules)} ledger concept(s); "
        f"emitted {count} advisory warning(s)."
    )
    if args.strict and count:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
