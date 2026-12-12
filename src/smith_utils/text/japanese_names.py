"""Utilities for parsing Japanese personal names."""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
import unicodedata
from collections.abc import Iterable
from typing import Literal


NameOrder = Literal["family-first", "given-first"]

_INTERNAL_NAME_PUNCTUATION = frozenset("・･-‐‑'’")


@dataclass(frozen=True)
class JapaneseName:
    """A deterministically parsed Japanese personal name."""

    raw: str
    normalized: str
    family_name: str | None
    middle_names: tuple[str, ...]
    given_name: str | None
    warnings: tuple[str, ...] = ()

    @property
    def middle_name(self) -> str:
        """Return all middle-name components as one display value."""
        return " ".join(self.middle_names)

    @property
    def status(self) -> str:
        """Return ``error``, ``warning``, or ``ok`` for this result."""
        if "empty_input" in self.warnings:
            return "error"
        if self.warnings:
            return "warning"
        return "ok"

    def as_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation."""
        return {
            "raw": self.raw,
            "normalized": self.normalized,
            "family_name": self.family_name,
            "middle_names": list(self.middle_names),
            "given_name": self.given_name,
            "status": self.status,
            "warnings": list(self.warnings),
        }

    def to_json(self) -> str:
        """Serialize the result as one JSON object suitable for JSONL."""
        return json.dumps(self.as_dict(), ensure_ascii=False)

    def to_tsv(self) -> str:
        """Serialize parsed fields as one Excel-ready tab-delimited row."""
        fields = (
            self.family_name or "",
            self.middle_name,
            self.given_name or "",
            self.status,
            ",".join(self.warnings),
        )
        return "\t".join(fields)


def parse_japanese_name(
    text: str | None,
    *,
    delimiters: Iterable[str] | None = None,
    order: NameOrder = "family-first",
    max_component_length: int = 20,
) -> JapaneseName:
    """Parse a personal name without guessing from a surname dictionary.

    Unicode whitespace is always treated as a delimiter. Additional delimiters
    can be supplied for source-specific punctuation such as commas or slashes.
    A single component is treated as a family name. For multiple components,
    the first and last components are assigned according to ``order``; any
    components between them are retained as middle names.
    """
    if order not in ("family-first", "given-first"):
        raise ValueError("order must be 'family-first' or 'given-first'")
    if max_component_length < 1:
        raise ValueError("max_component_length must be at least 1")

    raw = "" if text is None else str(text)
    source = unicodedata.normalize("NFKC", raw)
    normalized_delimiters = _normalize_delimiters(delimiters)
    delimiter_pattern = _make_delimiter_pattern(normalized_delimiters)
    parts = tuple(part for part in delimiter_pattern.split(source.strip()) if part)
    normalized = " ".join(parts)

    warnings: list[str] = []
    if not parts:
        warnings.append("empty_input")
    else:
        if delimiter_pattern.match(source):
            warnings.append("leading_delimiter")
        if delimiter_pattern.search(source) and _ends_with_delimiter(
            source, delimiter_pattern
        ):
            warnings.append("trailing_delimiter")
        if _has_repeated_delimiter(source, normalized_delimiters):
            warnings.append("repeated_delimiter")
        if len(parts) == 1:
            warnings.append("single_token")
        elif len(parts) > 3:
            warnings.append("many_parts")
        if any(_has_unexpected_character(part) for part in parts):
            warnings.append("unexpected_character")
        if any(_has_mixed_script(part) for part in parts):
            warnings.append("mixed_script")
        if all(_is_latin_component(part) for part in parts):
            warnings.append("ambiguous_order")
        if any(len(part) > max_component_length for part in parts):
            warnings.append("long_component")

    family_name, middle_names, given_name = _assign_name_parts(parts, order)
    return JapaneseName(
        raw=raw,
        normalized=normalized,
        family_name=family_name,
        middle_names=middle_names,
        given_name=given_name,
        warnings=tuple(warnings),
    )


def _normalize_delimiters(delimiters: Iterable[str] | None) -> tuple[str, ...]:
    if delimiters is None:
        return ()

    normalized: list[str] = []
    for delimiter in delimiters:
        value = unicodedata.normalize("NFKC", str(delimiter))
        if not value:
            raise ValueError("delimiters cannot contain an empty string")
        if not value.isspace() and value not in normalized:
            normalized.append(value)
    return tuple(normalized)


def _make_delimiter_pattern(delimiters: tuple[str, ...]) -> re.Pattern[str]:
    alternatives = [r"\s+"]
    alternatives.extend(
        re.escape(delimiter)
        for delimiter in sorted(delimiters, key=len, reverse=True)
    )
    return re.compile("(?:" + "|".join(alternatives) + ")")


def _ends_with_delimiter(source: str, pattern: re.Pattern[str]) -> bool:
    return any(match.end() == len(source) for match in pattern.finditer(source))


def _has_repeated_delimiter(source: str, delimiters: tuple[str, ...]) -> bool:
    if not delimiters:
        return False
    delimiter = "(?:" + "|".join(
        re.escape(value) for value in sorted(delimiters, key=len, reverse=True)
    ) + ")"
    return re.search(delimiter + r"(?:\s*" + delimiter + r")+", source) is not None


def _assign_name_parts(
    parts: tuple[str, ...], order: NameOrder
) -> tuple[str | None, tuple[str, ...], str | None]:
    if not parts:
        return None, (), None
    if len(parts) == 1:
        return parts[0], (), None
    if order == "family-first":
        return parts[0], parts[1:-1], parts[-1]
    return parts[-1], parts[1:-1], parts[0]


def _has_unexpected_character(component: str) -> bool:
    return any(
        not unicodedata.category(character).startswith(("L", "M"))
        and character not in _INTERNAL_NAME_PUNCTUATION
        for character in component
    )


def _scripts(component: str) -> set[str]:
    scripts: set[str] = set()
    for character in component:
        name = unicodedata.name(character, "")
        if "LATIN" in name:
            scripts.add("latin")
        elif "HIRAGANA" in name or "KATAKANA" in name or "CJK" in name:
            scripts.add("japanese")
        elif unicodedata.category(character).startswith("L"):
            scripts.add("other")
    return scripts


def _has_mixed_script(component: str) -> bool:
    return len(_scripts(component)) > 1


def _is_latin_component(component: str) -> bool:
    scripts = _scripts(component)
    return scripts == {"latin"}
