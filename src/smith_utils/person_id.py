"""Generate stable identifiers from a person's name and address."""

from __future__ import annotations

from dataclasses import dataclass
import json

from .crypto import get_text_digest
from .text import NameOrder, normalize_text, parse_japanese_name

__all__ = ["PersonID", "generate_person_id"]


@dataclass(frozen=True)
class PersonID:
    """A normalized person name/address pair and its stable digest."""

    family_name: str | None
    middle_names: tuple[str, ...]
    given_name: str | None
    clean_name: str
    clean_address: str
    digest: str

    @property
    def person_id(self) -> str:
        """Return the digest as the generated person ID."""
        return self.digest


def generate_person_id(
    name: str,
    address: str,
    *,
    order: NameOrder = "family-first",
) -> PersonID:
    """Generate a person ID from a name and address.

    Name components are separated by Unicode whitespace, including Japanese
    full-width spaces. A single name component is treated as a family name.
    For multiple components, ``order`` determines whether the first or last
    component is the family name. The default is ``"family-first"``; pass
    ``order="given-first"`` for names such as ``"Donald Trump"``.

    Both the name and address are NFKC-normalized, trimmed, and collapsed to
    single ASCII spaces. Letter case is preserved. The digest is a versioned
    SHA-256 hash of an unambiguous JSON representation of the clean name and
    address.

    Args:
        name: Person name.
        address: Person address.
        order: Name component order, either ``"family-first"`` or
            ``"given-first"``.

    Returns:
        A frozen :class:`PersonID` containing parsed and cleaned values.

    Raises:
        TypeError: If ``name`` or ``address`` is not a string.
        ValueError: If ``order`` is not a supported name order.
    """
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(address, str):
        raise TypeError("address must be a str")

    parsed_name = parse_japanese_name(name, order=order)
    clean_address = normalize_text(address, ignore_case=False)
    digest = _make_digest(parsed_name.normalized, clean_address)
    return PersonID(
        family_name=parsed_name.family_name,
        middle_names=parsed_name.middle_names,
        given_name=parsed_name.given_name,
        clean_name=parsed_name.normalized,
        clean_address=clean_address,
        digest=digest,
    )


def _make_digest(clean_name: str, clean_address: str) -> str:
    payload = json.dumps(
        {"address": clean_address, "name": clean_name},
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    return get_text_digest("person-id:v1\0" + payload)
