"""Generate account IDs and keyed fingerprints for person matching."""

from __future__ import annotations

import hmac
import json
import uuid
from dataclasses import dataclass, replace

from .text import NameOrder, normalize_text, parse_japanese_name

__all__ = [
    "PersonFingerprint",
    "UserAccountIdentity",
    "compute_person_fingerprint",
    "create_user_identity",
]


@dataclass(frozen=True)
class PersonFingerprint:
    """An HMAC-SHA256 digest and the version of the key used to compute it."""

    digest: str
    key_version: str


@dataclass(frozen=True)
class UserAccountIdentity:
    """A permanent account ID and the fingerprint of its current profile."""

    user_id: str
    fingerprint: PersonFingerprint

    def with_updated_profile(
        self,
        name: str,
        address: str,
        *,
        secret_key: bytes | bytearray,
        key_version: str,
        order: NameOrder = "family-first",
    ) -> UserAccountIdentity:
        """Return a new identity with the same account ID and a new fingerprint."""
        fingerprint = compute_person_fingerprint(
            name, address, secret_key=secret_key, key_version=key_version, order=order
        )
        return replace(self, fingerprint=fingerprint)


def compute_person_fingerprint(
    name: str,
    address: str,
    *,
    secret_key: bytes | bytearray,
    key_version: str,
    order: NameOrder = "family-first",
) -> PersonFingerprint:
    """Compute an internal fingerprint for exact matching of normalized profiles.

    Use a dedicated, randomly generated 32-byte secret key and a stable,
    non-blank key version. Compare the key version and digest together.
    The fingerprint contains no name or address.

    Normalization preserves letter case and the order of tokens in the name.
    Both the normalized name and address must be non-blank.
    """
    if not isinstance(secret_key, (bytes, bytearray)):
        raise TypeError("secret_key must be bytes or bytearray")
    key = bytes(secret_key)
    if len(key) != 32:
        raise ValueError("secret_key must be exactly 32 bytes")
    if not isinstance(key_version, str):
        raise TypeError("key_version must be a str")
    if not key_version.strip():
        raise ValueError("key_version must not be blank")

    if not isinstance(name, str):
        raise TypeError("name must be a str")
    if not isinstance(address, str):
        raise TypeError("address must be a str")
    clean_name = parse_japanese_name(name, order=order).normalized
    clean_address = normalize_text(address, ignore_case=False)
    if not clean_name or not clean_address:
        raise ValueError("name and address must not be blank")

    payload = json.dumps(
        {"address": clean_address, "name": clean_name},
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    message = ("person-fp:v1\0" + payload).encode("utf-8")
    digest = hmac.digest(key, message, "sha256").hex()
    return PersonFingerprint(digest=digest, key_version=key_version)


def create_user_identity(
    name: str,
    address: str,
    *,
    secret_key: bytes | bytearray,
    key_version: str,
    order: NameOrder = "family-first",
    user_id: str | None = None,
) -> UserAccountIdentity:
    """Create a UUIDv4 account identity and compute its current fingerprint.

    Pass an existing UUIDv4 in ``user_id`` to reuse it. The returned ID uses
    the canonical hyphenated UUID format.
    """
    fingerprint = compute_person_fingerprint(
        name, address, secret_key=secret_key, key_version=key_version, order=order
    )
    if user_id is None:
        return UserAccountIdentity(user_id=str(uuid.uuid4()), fingerprint=fingerprint)
    if not isinstance(user_id, str):
        raise TypeError("user_id must be a str")
    try:
        existing_id = uuid.UUID(user_id)
    except ValueError as exc:
        raise ValueError("user_id must be a UUIDv4") from exc
    if existing_id.version != 4:
        raise ValueError("user_id must be a UUIDv4")
    return UserAccountIdentity(user_id=str(existing_id), fingerprint=fingerprint)
