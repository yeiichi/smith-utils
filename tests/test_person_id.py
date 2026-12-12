import hashlib
import json

import pytest

from smith_utils.person_id import PersonID, generate_person_id


def test_generate_person_id_uses_family_first_order_by_default():
    result = generate_person_id("山田　海　太郎", "東京都　千代田区 1-1")

    assert result.family_name == "山田"
    assert result.middle_names == ("海",)
    assert result.given_name == "太郎"
    assert result.clean_name == "山田 海 太郎"
    assert result.clean_address == "東京都 千代田区 1-1"
    assert result.person_id == result.digest


def test_generate_person_id_supports_explicit_given_first_order():
    result = generate_person_id("Donald Trump", "  New　York ")

    assert result.family_name == "Donald"
    assert result.given_name == "Trump"

    result = generate_person_id("Donald Trump", "  New　York ", order="given-first")

    assert result.family_name == "Trump"
    assert result.middle_names == ()
    assert result.given_name == "Donald"
    assert result.clean_name == "Donald Trump"
    assert result.clean_address == "New York"


@pytest.mark.parametrize("order", ["family-first", "given-first"])
def test_generate_person_id_treats_single_token_as_family_name(order):
    result = generate_person_id("山田", "東京都", order=order)

    assert result.family_name == "山田"
    assert result.middle_names == ()
    assert result.given_name is None


def test_generate_person_id_applies_nfkc_without_case_folding():
    result = generate_person_id("Ｄｏｎａｌｄ　Ｔｒｕｍｐ", "東京都　ＡＢＣ")

    assert result.clean_name == "Donald Trump"
    assert result.clean_address == "東京都 ABC"


def test_generate_person_id_digest_is_stable_and_structured():
    result = generate_person_id("山田 太郎", "東京都 千代田区")
    payload = json.dumps(
        {"address": result.clean_address, "name": result.clean_name},
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    expected = hashlib.sha256(("person-id:v1\0" + payload).encode()).hexdigest()

    assert result.digest == expected
    assert generate_person_id("山田　太郎", "東京都　千代田区").digest == result.digest
    assert generate_person_id("山田 太郎", "東京都 港区").digest != result.digest


@pytest.mark.parametrize(
    ("name", "address", "message"),
    [
        (None, "東京都", "name must be"),
        ("山田", None, "address must be"),
    ],
)
def test_generate_person_id_rejects_non_string_inputs(name, address, message):
    with pytest.raises(TypeError, match=message):
        generate_person_id(name, address)


def test_generate_person_id_returns_frozen_result():
    result = generate_person_id("山田 太郎", "東京都")

    assert isinstance(result, PersonID)
    with pytest.raises(AttributeError):
        result.digest = "changed"


def test_generate_person_id_rejects_unknown_name_order():
    with pytest.raises(ValueError, match="order must be"):
        generate_person_id("山田 太郎", "東京都", order="unknown")
