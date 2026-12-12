import pytest

from smith_utils.address import PrefectureAddress, extract_prefecture


@pytest.mark.parametrize("prefecture", (
    "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 "
    "茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 "
    "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 "
    "三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 "
    "鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 "
    "福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県"
).split())
def test_extract_each_prefecture(prefecture):
    address = f"{prefecture}例示町1-2"
    assert extract_prefecture(address) == PrefectureAddress(prefecture, address)


@pytest.mark.parametrize(("raw", "prefecture", "normalized"), [
    ("　大阪府　大阪市 \tＡbＣ－１２　ﾋﾞﾙ ", "大阪府", "大阪府 大阪市 AbC-12 ビル"),
    ("　東　京\t都 千代田区", "東京都", "東 京 都 千代田区"),
    ("神奈川県", "神奈川県", "神奈川県"),
    ("東京都千代田区（株）", "東京都", "東京都千代田区(株)"),
    ("千代田区　１－１　東京都ビル", None, "千代田区 1-1 東京都ビル"),
    ("〒１００－０００１　東京都千代田区", None, "〒100-0001 東京都千代田区"),
    ("東京 千代田区", None, "東京 千代田区"),
    ("京都市", None, "京都市"),
    ("", None, ""),
    ("　\t\n", None, ""),
])
def test_extract_prefecture_normalizes_address(raw, prefecture, normalized):
    result = extract_prefecture(raw)
    assert result == PrefectureAddress(prefecture, normalized)
    assert extract_prefecture(result.address) == result


@pytest.mark.parametrize("value", [None, 123])
def test_extract_prefecture_requires_a_string(value):
    with pytest.raises(TypeError, match="address must be a str"):
        extract_prefecture(value)
