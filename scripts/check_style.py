#!/usr/bin/env python3
"""Flag academic hype and template phrasing for human review.

Usage:
    python3 scripts/check_style.py draft.tex zh_abstract.md

These are advisory prompts, not truth judgments. A finding may be a perfectly
valid sentence in context; conversely, polished prose can still overclaim.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import List, NamedTuple, Optional

try:  # script mode vs package import
    from ._textutil import line_col, mask_for_scan
except ImportError:  # pragma: no cover - exercised by CLI use
    from _textutil import line_col, mask_for_scan


class Rule(NamedTuple):
    pattern: re.Pattern
    category: str
    message: str
    unless: Optional[re.Pattern] = None


SCIENCE_UNLESS = re.compile(
    r"statisticall?y|significance (?:test|level)|p\s*[<=>]\s*0?\.\d+|"
    r"置信|检验|p\s*[<=>]\s*0?\.\d+",
    re.IGNORECASE,
)

_CLAUSE_BOUNDARY = re.compile(r"(?<=[.!?])\s+|[;；。！？]")


def _clause_context(line: str, start: int, end: int) -> str:
    """Return the sentence/clause containing [start, end), not the whole line."""
    left = 0
    right = len(line)
    for boundary in _CLAUSE_BOUNDARY.finditer(line):
        if boundary.end() <= start:
            left = boundary.end()
        elif boundary.start() >= end:
            right = boundary.start()
            break
    return line[left:right]


EN_RULES: List[Rule] = [
    Rule(
        re.compile(r"\bin recent years\b", re.I),
        "empty-frame",
        "Name the specific change, bottleneck or question instead of a decade.",
    ),
    Rule(
        re.compile(r"\b(?:has|have) (?:attracted|received) (?:increasing|growing|much) attention\b", re.I),
        "empty-frame",
        "This usually adds no information: state what changed and cite it.",
    ),
    Rule(
        re.compile(r"\bto address (?:these|those|the above|such) challenges?\b", re.I),
        "empty-frame",
        "Name the mechanism and the specific challenge it addresses.",
    ),
    Rule(
        re.compile(r"\bextensive experiments (?:demonstrate|show|verify|confirm)\b", re.I),
        "empty-frame",
        "State which comparison and number support which claim.",
    ),
    Rule(
        re.compile(r"\b(?:it is|it's) worth noting that\b|\bneedless to say\b", re.I),
        "empty-frame",
        "Usually delete; assert the point directly or give the evidence.",
    ),
    Rule(
        re.compile(r"\b(?:groundbreaking|revolutionary|game[- ]changing|paradigm[- ]shifting)\b", re.I),
        "hype",
        "Show what is new by concrete comparison or mechanism; avoid adjective inflation.",
    ),
    Rule(
        re.compile(
            r"\b(?:a )?novel\b(?!\s+view\s+synthesis)\s+(?:\w+\s+){0,2}"
            r"(?:framework|method|approach|algorithm|architecture|model)\b",
            re.I,
        ),
        "hype",
        "Show what is new by concrete comparison or mechanism; avoid adjective inflation.",
    ),
    Rule(
        re.compile(r"\b(?:state[- ]of[- ]the[- ]art|sota)\b", re.I),
        "overclaim",
        "Limit to dataset, metric, protocol, comparators and date; verify the claim.",
    ),
    Rule(
        re.compile(r"\bsignificantly\b", re.I),
        "overclaim",
        "Use an actual difference; reserve 'significant' for a named statistical test.",
        SCIENCE_UNLESS,
    ),
    Rule(
        re.compile(r"\b(?:remarkably|dramatically|substantially|tremendously)\b", re.I),
        "overclaim",
        "Replace the intensifier with the measured difference and its condition.",
    ),
    Rule(
        re.compile(r"\b(?:delve|seamless(?:ly)?|holistic|cutting[- ]edge|revolutioni[sz]e)\b", re.I),
        "hype",
        "Prefer the concrete action or property; this word often adds only tone.",
    ),
    Rule(
        re.compile(r"\bto the best of (?:our|the authors['’]) knowledge\b", re.I),
        "overclaim",
        "State the search scope and verify it; the phrase is not evidence by itself.",
    ),
    Rule(
        re.compile(r"\bfor the first time\b|\bthe first (?:work|method|framework|study)\b", re.I),
        "overclaim",
        "Priority requires a documented search and a bounded comparison.",
    ),
    Rule(
        re.compile(r"\bsimple yet effective\b", re.I),
        "hype",
        "Quantify both simplicity and effect, or delete the evaluation.",
    ),
    Rule(
        re.compile(r"\boutperforms? (?:all|every|existing|prior) (?:methods|approaches|baselines)\b", re.I),
        "overclaim",
        "Say on which data, metric and protocol, and report ties or failures.",
    ),
    Rule(
        re.compile(r"\b(?:we )?(?:are confident|believe) that\b", re.I),
        "overclaim",
        "Give the evidence and the calibrated claim; belief is not an argument.",
    ),
    Rule(
        re.compile(r"\b(?:a )?(?:novel and effective|effective and novel)\b", re.I),
        "hype",
        "Replace paired praise with the mechanism and its measured consequence.",
    ),
]

ZH_RULES: List[Rule] = [
    Rule(
        re.compile(r"近年来.{0,40}(?:受到|引起|获得).{0,20}关注"),
        "empty-frame",
        "写出具体变化、瓶颈或问题，并给依据，不用年代开场。",
    ),
    Rule(
        re.compile(r"(?:为了|为)解决(?:上述|这些|以上|这一|该)?(?:挑战|问题)"),
        "empty-frame",
        "点名具体失效机制，再写设计如何改变它。",
    ),
    Rule(
        re.compile(r"(?:大量|广泛|充分|全面|深入)的?(?:实验|研究)(?:表明|证明|验证|显示)"),
        "empty-frame",
        "写清是哪项实验、哪张表、哪个数值支持哪句话。",
    ),
    Rule(
        re.compile(r"(?:值得注意|需要指出|必须指出)的是|众所周知|不言而喻"),
        "empty-frame",
        "通常删去；直接陈述判断或给出证据。",
    ),
    Rule(
        re.compile(r"首次|率先|填补.{0,6}空白|开创性|突破性|颠覆性"),
        "overclaim",
        "优先权或突破需要检索范围和限定比较；没有就改成具体差异。",
    ),
    Rule(
        re.compile(r"(?:显著|大幅|明显)(?:地)?(?:提升|提高|改善|优于|降低|减少|增强)"),
        "overclaim",
        "给出指标差值；“显著”只在写明统计检验时使用。",
        SCIENCE_UNLESS,
    ),
    Rule(
        re.compile(r"(?:有效|很好|较好地?)(?:地)?(?:提升|提高|解决|抑制|缓解|改善)"),
        "overclaim",
        "“有效”需要条件、指标和对照，改为具体观察。",
    ),
    Rule(
        re.compile(r"(?:具有|具备)(?:很|较|更)?(?:高|强|好)的?(?:可解释性|鲁棒性|泛化能力|普适性|适用性)"),
        "overclaim",
        "写清对哪种扰动、域或数据，以及如何测量。",
    ),
    Rule(
        re.compile(r"(?:完美|彻底)(?:地)?解决"),
        "overclaim",
        "结果通常有条件；写清设置、增益和失败模式。",
    ),
    Rule(
        re.compile(r"新颖(?:且|而)?(?:有效|高效)|简单(?:而|且)?(?:有效|高效)"),
        "hype",
        "用机制对比和数值代替成对褒义词。",
    ),
    Rule(
        re.compile(r"取得了?(?:优异|良好|显著|突出|满意)的?(?:效果|性能|结果)"),
        "empty-frame",
        "用具体指标、对照、数值和条件替换评价。",
    ),
]


def scan_text(text: str, suffix: str = "") -> List[dict]:
    """Return finding dicts with 1-based line/column and matched text."""
    masked = mask_for_scan(text, suffix)
    findings = []
    for number, line in enumerate(masked.splitlines(), 1):
        if not line.strip():
            continue
        for rule in EN_RULES + ZH_RULES:
            for match in rule.pattern.finditer(line):
                # `unless` is scoped to the containing sentence/clause. A
                # p-value in the next sentence, or after a semicolon, belongs
                # to another claim and must not excuse this one.
                context = _clause_context(line, match.start(), match.end())
                if rule.unless is not None and rule.unless.search(context):
                    continue
                findings.append(
                    {
                        "line": number,
                        "column": match.start() + 1,
                        "matched": match.group(0),
                        "category": rule.category,
                        "message": rule.message,
                        "rule": rule.pattern.pattern,
                    }
                )
    findings.sort(key=lambda item: (item["line"], item["column"], item["category"]))
    return findings


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Flag hype/template phrasing for review (advisory, not a verdict)."
    )
    parser.add_argument("files", nargs="+", help="UTF-8 .md/.tex/.txt manuscript files")
    parser.add_argument(
        "--fail-on-findings",
        "--strict",
        dest="fail_on_findings",
        action="store_true",
        help="exit 1 when any prompt is emitted (default: exit 0); --strict is an alias",
    )
    args = parser.parse_args(argv)

    total = 0
    files_checked = 0
    for raw_path in args.files:
        path = Path(raw_path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"[error] cannot read {path}: {exc}", file=sys.stderr)
            return 2
        files_checked += 1
        findings = scan_text(text, path.suffix)
        for item in findings:
            total += 1
            snippet = " ".join(item["matched"].split())
            if len(snippet) > 80:
                snippet = snippet[:77] + "..."
            print(
                f"{path}:{item['line']}:{item['column']}: "
                f"[{item['category']}] \"{snippet}\" — {item['message']}"
            )

    print(
        f"\nScanned {files_checked} file(s); emitted {total} review prompt(s). "
        "Findings are prompts, not automatic errors."
    )
    if args.fail_on_findings and total:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
