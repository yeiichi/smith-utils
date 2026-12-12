"""Extract prefectures from Japanese addresses."""

from dataclasses import dataclass
import re

from .text.normalization import _normalize_nfkc_whitespace

__all__ = ["PrefectureAddress", "extract_prefecture"]

_PREFECTURES = (
    "北海道",
    "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県",
    "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県",
    "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県",
    "三重県", "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県",
    "鳥取県", "島根県", "岡山県", "広島県", "山口県",
    "徳島県", "香川県", "愛媛県", "高知県",
    "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県",
)

# Normalization collapses whitespace to single ASCII spaces before matching.
_PREFECTURE_PATTERN = re.compile("|".join(" ?".join(name) for name in _PREFECTURES))


@dataclass(frozen=True)
class PrefectureAddress:
    """A canonical prefecture name (or ``None``) and the full normalized address."""

    prefecture: str | None
    address: str


def extract_prefecture(address: str) -> PrefectureAddress:
    """Normalize an address and extract a prefecture from its beginning.

    Apply Unicode NFKC and collapse whitespace to single ASCII spaces,
    trimming both ends and preserving letter case. A full prefecture name
    must begin the normalized address. Spaces between its characters are
    allowed, and the result retains the full normalized address.

    Raises:
        TypeError: If ``address`` is not a string.
    """
    if not isinstance(address, str):
        raise TypeError("address must be a str")

    normalized = _normalize_nfkc_whitespace(address)
    match = _PREFECTURE_PATTERN.match(normalized)
    prefecture = match[0].replace(" ", "") if match else None
    return PrefectureAddress(prefecture, normalized)
