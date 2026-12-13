import uuid
from dataclasses import asdict

import pytest

from smith_utils.person_id import (
    PersonFingerprint,
    compute_person_fingerprint,
    create_user_identity,
)

TEST_KEY = bytes(range(32))


@pytest.mark.parametrize(
    ("name", "address", "message"),
    [
        (None, "東京都", "name must be"),
        ("山田", None, "address must be"),
    ],
)
def test_fingerprint_rejects_non_string_inputs(name, address, message):
    with pytest.raises(TypeError, match=message):
        compute_person_fingerprint(
            name, address, secret_key=TEST_KEY, key_version="key-1"
        )


def test_fingerprint_rejects_unknown_name_order():
    with pytest.raises(ValueError, match="order must be"):
        compute_person_fingerprint(
            "山田 太郎",
            "東京都",
            secret_key=TEST_KEY,
            key_version="key-1",
            order="unknown",
        )


def test_fingerprint_is_keyed_normalized_and_contains_only_digest_and_key_version():
    expected = PersonFingerprint(
        digest="d22fdba0ad73488cb0bcb1e83fa2f5f00a1e14abc35cbfa8610db65113e668ab",
        key_version="key-1",
    )
    fingerprint = compute_person_fingerprint(
        " 山田　太郎 ", "東京都　ＡＢＣ", secret_key=TEST_KEY, key_version="key-1"
    )
    same_profile = compute_person_fingerprint(
        "山田 太郎", "東京都 ABC", secret_key=bytearray(TEST_KEY), key_version="key-1"
    )
    different_case = compute_person_fingerprint(
        "山田 太郎", "東京都 abc", secret_key=TEST_KEY, key_version="key-1"
    )

    assert fingerprint == same_profile == expected
    assert fingerprint.digest != different_case.digest
    assert asdict(fingerprint) == {"digest": expected.digest, "key_version": "key-1"}


def test_account_id_survives_profile_updates_and_key_rotation():
    account = create_user_identity(
        "山田 太郎", "東京都", secret_key=TEST_KEY, key_version="key-1"
    )
    another_account = create_user_identity(
        "山田 太郎", "東京都", secret_key=TEST_KEY, key_version="key-1"
    )
    updated = account.with_updated_profile(
        "山田 太郎", "大阪府", secret_key=TEST_KEY, key_version="key-1"
    )
    rotated = updated.with_updated_profile(
        "山田 太郎", "大阪府", secret_key=TEST_KEY[::-1], key_version="key-2"
    )

    assert uuid.UUID(account.user_id).version == 4
    assert account.user_id != another_account.user_id
    assert account.fingerprint == another_account.fingerprint
    assert updated.user_id == rotated.user_id == account.user_id
    assert updated.fingerprint.digest != account.fingerprint.digest
    assert rotated.fingerprint.digest != updated.fingerprint.digest
    assert rotated.fingerprint.key_version == "key-2"
    assert "山田" not in repr(account)
    assert "東京都" not in repr(account)


def test_create_user_identity_reuses_an_existing_uuidv4():
    user_id = str(uuid.uuid4())
    account = create_user_identity(
        "山田 太郎", "東京都", secret_key=TEST_KEY, key_version="key-1", user_id=user_id
    )

    assert account.user_id == user_id


@pytest.mark.parametrize("user_id", ["", "0" * 64, str(uuid.NAMESPACE_DNS)])
def test_create_user_identity_rejects_ids_other_than_uuidv4(user_id):
    with pytest.raises(ValueError, match="user_id must be a UUIDv4"):
        create_user_identity(
            "山田 太郎",
            "東京都",
            secret_key=TEST_KEY,
            key_version="key-1",
            user_id=user_id,
        )


@pytest.mark.parametrize(("name", "address"), [("　", "東京都"), ("山田", "\t")])
def test_fingerprint_rejects_blank_profile_fields(name, address):
    with pytest.raises(ValueError, match="name and address must not be blank"):
        compute_person_fingerprint(
            name, address, secret_key=TEST_KEY, key_version="key-1"
        )


@pytest.mark.parametrize(
    ("secret_key", "key_version", "error", "message"),
    [
        ("x" * 32, "key-1", TypeError, "secret_key must be bytes or bytearray"),
        (b"x" * 31, "key-1", ValueError, "secret_key must be exactly 32 bytes"),
        (b"x" * 33, "key-1", ValueError, "secret_key must be exactly 32 bytes"),
        (TEST_KEY, 1, TypeError, "key_version must be a str"),
        (TEST_KEY, " ", ValueError, "key_version must not be blank"),
    ],
)
def test_fingerprint_requires_valid_key_configuration(
    secret_key, key_version, error, message
):
    with pytest.raises(error, match=message):
        compute_person_fingerprint(
            "山田 太郎", "東京都", secret_key=secret_key, key_version=key_version
        )
