from src import smith_utils


def test_exports_are_available_globally():
    expected = {
        "get_file_digest",
        "get_text_digest",
        "CharCategory",
        "NewlineType",
        "normalize_file_to_lf",
        "normalize_newlines_stream",
        "random_mixed_char",
        "random_string",
        "StringDistance",
        "analyze_pair",
        "Result",
        "Relation",
        "normalize_kanji_variants",
        "normalize_text",
        "UnicodeCharNameRecord",
        "make_unicode_char_name_records",
        "FileClassification",
        "classify_file",
        "sample_positive_gaussian",
        "PersonFingerprint",
        "UserAccountIdentity",
        "compute_person_fingerprint",
        "create_user_identity",
    }

    for name in expected:
        assert hasattr(smith_utils, name), f"missing export: {name}"
        assert name in smith_utils.__all__
