"""Shared, dependency-free text helpers for the three advisory checkers."""

from __future__ import annotations

import re
from collections import Counter
from typing import Iterable, Tuple


def _blank(match: re.Match) -> str:
    """Replace matched text with spaces while preserving line structure."""
    return re.sub(r"[^\r\n]", " ", match.group(0))


_FENCED_CODE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE = re.compile(r"`[^`\r\n]+`")
_URL = re.compile(r"https?://[^\s)\]}>]+", re.IGNORECASE)


def mask_for_scan(text: str, suffix: str = "") -> str:
    """Mask code, URLs, citations and (for TeX) maths/comments.

    The result keeps the same line count so line numbers remain useful. This
    is a deliberately conservative helper: it is for advisory scans, not for
    interpreting a manuscript.
    """
    out = _FENCED_CODE.sub(_blank, text)
    out = _INLINE_CODE.sub(_blank, out)
    out = _URL.sub(_blank, out)

    if suffix.lower() == ".tex":
        # Remove TeX comments while keeping line breaks. A percent escaped as
        # \% is data, not a comment.
        lines = []
        for line in out.splitlines(keepends=True):
            cut = None
            escaped = False
            for idx, char in enumerate(line):
                if char == "%" and not escaped:
                    cut = idx
                    break
                if char == "\\":
                    escaped = not escaped
                else:
                    escaped = False
            if cut is not None:
                line = line[:cut] + re.sub(r"[^\r\n]", " ", line[cut:])
            lines.append(line)
        out = "".join(lines)
        commands = (
            r"\\(?:cite|citep|citet|citealp|ref|eqref|autoref|label|url|href|"
            r"includegraphics|bibliography|bibliographystyle|input|include)"
            r"(?:\[[^\]]*\])?\{[^{}]*\}"
        )
        out = re.sub(commands, _blank, out)

        # Mask common TeX maths forms. Do not apply dollar-maths masking to
        # Markdown, where a stray dollar sign could otherwise swallow prose.
        out = re.sub(r"\$\$.*?\$\$", _blank, out, flags=re.DOTALL)
        out = re.sub(r"\$(?!\$).*?(?<!\\)\$", _blank, out, flags=re.DOTALL)
        out = re.sub(r"\\\(.*?\\\)", _blank, out, flags=re.DOTALL)
        out = re.sub(r"\\\[.*?\\\]", _blank, out, flags=re.DOTALL)

    return out


def line_col(text: str, offset: int) -> Tuple[int, int]:
    """Return 1-based line and column for a character offset."""
    offset = max(0, min(offset, len(text)))
    line = text.count("\n", 0, offset) + 1
    last_newline = text.rfind("\n", 0, offset)
    col = offset - last_newline
    return line, col


_RESULT_NUMBER = re.compile(
    r"(?<![A-Za-z0-9_.])"
    r"([+\-−]?\d+(?:\.\d+)?)"
    r"\s*(%|％|dB|ms|s|sec|min|h|×|x|FPS|fps|FLOPs|GB|MB|G|M|B)?"
    r"(?![A-Za-z0-9])"
)


def extract_result_numbers(text: str, suffix: str = "") -> Counter:
    """Extract likely quantitative tokens for translation consistency checks.

    Captures decimals and integers carrying a percentage or common CV unit.
    Plain integers (figure numbers, seeds, years) are intentionally ignored.
    """
    masked = mask_for_scan(text, suffix)
    found = Counter()
    for match in _RESULT_NUMBER.finditer(masked):
        number, unit = match.group(1), match.group(2)
        if "." not in number and not unit:
            continue
        if unit == "％":
            unit = "%"
        number = number.replace("−", "-")
        token = number + (unit.lower() if unit else "")
        found[token] += 1
    return found


def format_percentages(counter: Counter) -> str:
    return ", ".join(f"{key} ×{value}" for key, value in sorted(counter.items()))


def iter_masked_lines(original: str, masked: str) -> Iterable[Tuple[int, str]]:
    """Yield (1-based line number, masked line), tolerating trailing newlines."""
    for number, line in enumerate(masked.splitlines(), 1):
        yield number, line
