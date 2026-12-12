import json

import pytest

from src.smith_utils.text.japanese_names import parse_japanese_name


@pytest.mark.parametrize(
    ("source", "family_name", "middle_names", "given_name"),
    [
        ("山田　太郎", "山田", (), "太郎"),
        ("鈴木 花子", "鈴木", (), "花子"),
        ("遠洋　インド マグロ子", "遠洋", ("インド",), "マグロ子"),
    ],
)
def test_parse_japanese_name_assigns_name_parts(
    source, family_name, middle_names, given_name
):
    result = parse_japanese_name(source)

    assert result.family_name == family_name
    assert result.middle_names == middle_names
    assert result.given_name == given_name
    assert result.status == "ok"
    assert result.warnings == ()


def test_parse_japanese_name_supports_custom_delimiters():
    result = parse_japanese_name("山田/海/太郎", delimiters=["/"])

    assert result.normalized == "山田 海 太郎"
    assert result.family_name == "山田"
    assert result.middle_names == ("海",)
    assert result.given_name == "太郎"


def test_parse_japanese_name_supports_given_first_order():
    result = parse_japanese_name("太郎 海 山田", order="given-first")

    assert result.family_name == "山田"
    assert result.middle_names == ("海",)
    assert result.given_name == "太郎"


def test_parse_japanese_name_reports_empty_input_as_error():
    result = parse_japanese_name("　\t ")

    assert result.as_dict() == {
        "raw": "　\t ",
        "normalized": "",
        "family_name": None,
        "middle_names": [],
        "given_name": None,
        "status": "error",
        "warnings": ["empty_input"],
    }


def test_parse_japanese_name_treats_single_token_as_family_name():
    result = parse_japanese_name("山田")

    assert result.family_name == "山田"
    assert result.middle_names == ()
    assert result.given_name is None
    assert result.status == "warning"
    assert result.warnings == ("single_token",)


def test_parse_japanese_name_treats_single_token_as_family_name_in_given_first_order():
    result = parse_japanese_name("山田", order="given-first")

    assert result.family_name == "山田"
    assert result.middle_names == ()
    assert result.given_name is None


def test_parse_japanese_name_detects_unusual_patterns():
    result = parse_japanese_name(" 山田,,A太郎1 ", delimiters=[","])

    assert result.warnings == (
        "leading_delimiter",
        "trailing_delimiter",
        "repeated_delimiter",
        "unexpected_character",
        "mixed_script",
    )


def test_parse_japanese_name_warns_about_many_parts_and_long_components():
    result = parse_japanese_name("山田 海 空 とても長い名前 太郎", max_component_length=5)

    assert result.middle_names == ("海", "空", "とても長い名前")
    assert result.warnings == ("many_parts", "long_component")


def test_parse_japanese_name_warns_about_latin_name_order():
    result = parse_japanese_name("Taro Yamada")

    assert result.warnings == ("ambiguous_order",)


def test_japanese_name_serializers_are_jsonl_and_excel_ready():
    result = parse_japanese_name("遠洋 インド マグロ子")

    assert json.loads(result.to_json()) == result.as_dict()
    assert result.to_tsv() == "遠洋\tインド\tマグロ子\tok\t"


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"order": "unknown"}, "order must be"),
        ({"delimiters": [""]}, "delimiters cannot"),
        ({"max_component_length": 0}, "max_component_length must"),
    ],
)
def test_parse_japanese_name_rejects_invalid_options(kwargs, message):
    with pytest.raises(ValueError, match=message):
        parse_japanese_name("山田 太郎", **kwargs)
