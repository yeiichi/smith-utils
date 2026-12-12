Text Normalization & Metrics
============================

.. automodule:: smith_utils.text
   :members: normalize_text, normalize_kanji_variants, parse_japanese_name, JapaneseName, NameOrder, random_string, random_mixed_char, StringDistance, analyze_pair, Relation, Result, UnicodeCharNameRecord, make_unicode_char_name_records, NewlineType, normalize_newlines_stream, normalize_file_to_lf

Japanese personal names
-----------------------

``parse_japanese_name()`` performs a deterministic split without consulting a
surname dictionary. Unicode whitespace separates components by default. The
single component is treated as the family name. For multiple components, the
first is treated as the family name, the last as the given name, and interior
components are retained as middle names.

.. code-block:: python

   from smith_utils import parse_japanese_name

   name = parse_japanese_name("遠洋　インド マグロ子")
   assert name.family_name == "遠洋"
   assert name.middle_names == ("インド",)
   assert name.given_name == "マグロ子"
   assert name.status == "ok"

Source-specific separators can be added with ``delimiters``. Use
``order="given-first"`` when the input follows Western name order. Results
provide ``as_dict()``, ``to_json()``, and ``to_tsv()`` serializers. The
``warnings`` field reports empty or single-token input, excessive components,
unexpected characters, mixed scripts, ambiguous Latin name order, long
components, and suspicious delimiter placement.

For shell use, see :ref:`parse-japanese-name-cli`.

Kanji variant normalization
---------------------------

``normalize_kanji_variants()`` applies the selected JIS X 0213-compatible
Unicode targets from MJSU 1.2.0. Bare characters use their default MJ glyph.
An attached selector must match a bundled Moji_Joho or standardized
variation sequence with a usable target. The conversion is many-to-one
and can discard glyph distinctions.

.. code-block:: python

   from smith_utils import normalize_kanji_variants

   assert normalize_kanji_variants("髙橋 國") == "高橋 國"
   assert normalize_kanji_variants("\u3530\U000E0101") == "恆"

The data is derived from the IPA's
`MJ Single-Choice Reduction Table 1.2.0 <https://moji.or.jp/mojikiban/map/>`_
and `MJ Character Information List 006.02 <https://moji.or.jp/mojikiban/mjlist/>`_.
The installed package includes the replacement table and its
CC BY-SA 2.1 Japan attribution and provenance notice.

For shell use, see :ref:`normalize-kanji-variants-cli`.
