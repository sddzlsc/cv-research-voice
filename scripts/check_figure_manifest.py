#!/usr/bin/env python3
"""Validate a figure manifest and optionally its files and terminology IDs.

Examples:
    python3 scripts/check_figure_manifest.py figures/manifest.json
    python3 scripts/check_figure_manifest.py figures/manifest.json --check-files
    python3 scripts/check_figure_manifest.py figures/manifest.json --ledger assets/terminology-ledger.csv

This checks bookkeeping, not aesthetics, truthfulness or statistical validity.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

try:  # script mode vs package import
    from ._textutil import extract_result_numbers, format_percentages
except ImportError:  # pragma: no cover - exercised by CLI use
    from _textutil import extract_result_numbers, format_percentages


ALLOWED_KINDS = {
    "architecture",
    "results",
    "qualitative",
    "teaser",
    "table",
    "schematic",
}


def _nonempty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _load_concepts(path: Path) -> Set[str]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if "concept_id" not in (reader.fieldnames or []):
            raise ValueError("ledger has no concept_id column")
        return {
            (row.get("concept_id") or "").strip()
            for row in reader
            if (row.get("concept_id") or "").strip()
        }


def _figure_number(figure_id: str) -> Optional[int]:
    match = re.fullmatch(r"fig(?:ure)?[-_]?(\d+)", figure_id.strip(), re.IGNORECASE)
    return int(match.group(1)) if match else None


def _caption_number(caption: str, language: str) -> Optional[int]:
    text = caption.lstrip(" \t\r\n*#_")
    if language == "en":
        match = re.match(r"(?:Figure|Fig\.?)\s*(\d+)\b", text, re.IGNORECASE)
    else:
        match = re.match(r"图\s*(\d+)", text)
    return int(match.group(1)) if match else None


def _check_path(base: Path, raw: str, label: str, errors: List[str]) -> Optional[Path]:
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = base / path
    if not path.exists():
        errors.append(f"{label} not found: {path}")
    elif not path.is_file():
        errors.append(f"{label} is not a file: {path}")
    elif path.stat().st_size == 0:
        errors.append(f"{label} is empty: {path}")
    return path


def validate(
    manifest: object,
    *,
    base: Path,
    languages: str,
    check_files: bool,
    concept_ids: Optional[Set[str]],
) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(manifest, dict):
        return ["manifest root must be a JSON object"], warnings
    figures = manifest.get("figures")
    if not isinstance(figures, list) or not figures:
        return ["manifest.figures must be a non-empty list"], warnings

    seen_ids: Set[str] = set()
    required_languages = ["en", "zh"] if languages == "bilingual" else [languages]

    for index, item in enumerate(figures, 1):
        label = f"figures[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: must be an object")
            continue
        figure_id = item.get("id")
        if not _nonempty_string(figure_id):
            errors.append(f"{label}: missing non-empty id")
            figure_id = label
        else:
            figure_id = figure_id.strip()
            label = f"figures[{index}] ({figure_id})"
            if figure_id in seen_ids:
                errors.append(f"{label}: duplicate id")
            seen_ids.add(figure_id)
            if not re.fullmatch(r"[A-Za-z0-9_-]+", figure_id):
                warnings.append(f"{label}: id is not a simple slug")

        kind = item.get("kind")
        if kind not in ALLOWED_KINDS:
            errors.append(
                f"{label}: kind must be one of {', '.join(sorted(ALLOWED_KINDS))}"
            )
        if not _nonempty_string(item.get("claim")):
            errors.append(f"{label}: missing non-empty claim (one-sentence figure message)")
        if not _nonempty_string(item.get("source")):
            errors.append(f"{label}: missing non-empty source spec path")
        outputs = item.get("outputs")
        if not isinstance(outputs, list) or not outputs or not all(
            _nonempty_string(value) for value in outputs
        ):
            errors.append(f"{label}: outputs must be a non-empty list of paths")
            outputs = []

        caption = item.get("caption")
        if not isinstance(caption, dict):
            errors.append(f"{label}: missing caption object")
            caption = {}
        for language in required_languages:
            value = caption.get(language)
            if not _nonempty_string(value):
                errors.append(f"{label}: missing caption.{language}")
            else:
                number = _caption_number(value, language)
                expected = _figure_number(figure_id)
                if number is None:
                    warnings.append(
                        f"{label}: caption.{language} should begin with a figure label "
                        f"(e.g. Figure 1 / 图 1) for easy checking"
                    )
                elif expected is not None and number != expected:
                    warnings.append(
                        f"{label}: caption.{language} says figure {number}, id implies {expected}"
                    )

        if languages == "bilingual" and all(
            _nonempty_string(caption.get(language)) for language in ("en", "zh")
        ):
            en_numbers = extract_result_numbers(caption["en"], ".md")
            zh_numbers = extract_result_numbers(caption["zh"], ".md")
            if en_numbers != zh_numbers:
                en_only = en_numbers - zh_numbers
                zh_only = zh_numbers - en_numbers
                details = []
                if en_only:
                    details.append(f"EN-only {format_percentages(en_only)}")
                if zh_only:
                    details.append(f"ZH-only {format_percentages(zh_only)}")
                warnings.append(
                    f"{label}: caption result-like numbers differ: {'; '.join(details)}"
                )

        if any(
            isinstance(caption.get(language), str)
            and ("[" in caption[language] or "]" in caption[language])
            for language in required_languages
        ) or ("[" in str(item.get("claim", "")) or "]" in str(item.get("claim", ""))):
            warnings.append(f"{label}: placeholder-like square brackets remain in claim/caption")

        if kind == "results":
            if not _nonempty_string(item.get("data")):
                warnings.append(
                    f"{label}: results figure has no data path; if data are embedded in "
                    "source, state that in the manifest or give a traceable path"
                )
            statistics = item.get("statistics")
            if not isinstance(statistics, dict):
                warnings.append(
                    f"{label}: results figure has no statistics block; state mean/spread/"
                    "n_seeds or explicitly record why uncertainty is not applicable"
                )
            else:
                if "n_seeds" not in statistics:
                    warnings.append(f"{label}: statistics.n_seeds is missing")
                elif statistics["n_seeds"] is None:
                    reason = statistics.get("not_applicable_reason") or statistics.get("note")
                    if not _nonempty_string(reason):
                        warnings.append(
                            f"{label}: statistics.n_seeds is null without "
                            "not_applicable_reason/note explaining why uncertainty is not reported"
                        )
                elif not (
                    isinstance(statistics["n_seeds"], int)
                    and statistics["n_seeds"] >= 1
                ):
                    warnings.append(f"{label}: statistics.n_seeds must be a positive integer or null")
                if not _nonempty_string(statistics.get("spread")):
                    warnings.append(f"{label}: statistics.spread is missing")
                if not _nonempty_string(statistics.get("center")):
                    warnings.append(f"{label}: statistics.center is missing")

        terms = item.get("terms", [])
        if not isinstance(terms, list) or not all(isinstance(term, str) for term in terms):
            errors.append(f"{label}: terms must be a list of concept_id strings")
            terms = []
        if concept_ids is not None:
            unknown = sorted(set(terms) - concept_ids)
            if unknown:
                errors.append(
                    f"{label}: terms not in ledger: {', '.join(unknown)}"
                )

        if check_files:
            if _nonempty_string(item.get("source")):
                _check_path(base, item["source"], f"{label} source", errors)
            if _nonempty_string(item.get("data")):
                _check_path(base, item["data"], f"{label} data", errors)
            for output in outputs:
                _check_path(base, output, f"{label} output", errors)
            suffixes = {Path(str(output)).suffix.lower() for output in outputs}
            if outputs and not suffixes.intersection({".pdf", ".svg", ".eps"}):
                warnings.append(
                    f"{label}: no vector output (PDF/SVG/EPS) declared; raster only is "
                    "usually a preview unless the target explicitly allows it"
                )

    return errors, warnings


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a bilingual figure manifest.")
    parser.add_argument("manifest", help="path to figures/manifest.json")
    parser.add_argument(
        "--check-files",
        action="store_true",
        help="also check that source/data/output paths exist relative to the manifest directory",
    )
    parser.add_argument("--ledger", help="terminology CSV; if given, verify concept_id values")
    parser.add_argument(
        "--lang",
        choices=["en", "zh", "bilingual"],
        default="bilingual",
        help="which captions are required (default: bilingual)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit 1 when any warning is emitted (default: warnings still exit 0)",
    )
    args = parser.parse_args(argv)

    manifest_path = Path(args.manifest)
    try:
        with manifest_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"[error] cannot read manifest {manifest_path}: {exc}", file=sys.stderr)
        return 2

    concept_ids: Optional[Set[str]] = None
    if args.ledger:
        try:
            concept_ids = _load_concepts(Path(args.ledger))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            print(f"[error] cannot read ledger {args.ledger}: {exc}", file=sys.stderr)
            return 2

    errors, warnings = validate(
        payload,
        base=manifest_path.resolve().parent,
        languages=args.lang,
        check_files=args.check_files,
        concept_ids=concept_ids,
    )
    for error in errors:
        print(f"[error] {error}")
    for warning in warnings:
        print(f"[warning] {warning}")
    print(
        f"\nValidated {manifest_path}: {len(errors)} error(s), {len(warnings)} warning(s). "
        "The checker does not judge figure quality or data truth."
    )
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
