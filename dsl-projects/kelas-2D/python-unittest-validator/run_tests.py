"""Menjalankan TC-01 s.d. TC-16 pada test_cases/test_cases.md.

Pemakaian: python run_tests.py
Exit code: 0 = semua test case sesuai ekspektasi, 1 = ada yang tidak sesuai.
"""
import sys

from main import BASE, evaluate, load_rules, report

CASES = BASE / "test_cases"

# (kode, berkas, {aturan yang diharapkan FAIL: nama yang dilaporkan})
TEST_CASES = [
    ("TC-01", "sample_valid.py", {}),
    ("TC-02", "valid_unittest.py", {}),
    ("TC-03", "invalid_prefix.py",
     {"REQUIRE PREFIX test_": {"cek_pengurangan", "verifikasi_perkalian"}}),
    ("TC-04", "invalid_class_prefix.py",
     {"REQUIRE CLASS_PREFIX Test": {"CekKalkulator"}}),
    ("TC-05", "invalid_no_assert.py",
     {"REQUIRE ASSERT": {"test_tanpa_asersi", "test_hanya_mock_assert"},
      "MIN ASSERT_COUNT 1": {"test_tanpa_asersi", "test_hanya_mock_assert"}}),
    ("TC-06", "invalid_max_assert.py",
     {"MAX ASSERT_COUNT 5": {"test_terlalu_banyak_asersi"}}),
    ("TC-07", "invalid_assert_message.py",
     {"REQUIRE ASSERT_MESSAGE": {"test_multi_assert_tanpa_pesan", "test_self_assert_tanpa_pesan"}}),
    ("TC-08", "invalid_empty_test.py",
     {"FORBID EMPTY_TEST": {"test_hanya_pass", "test_hanya_ellipsis", "test_hanya_docstring"},
      "REQUIRE ASSERT": {"test_hanya_pass", "test_hanya_ellipsis", "test_hanya_docstring"},
      "MIN ASSERT_COUNT 1": {"test_hanya_pass", "test_hanya_ellipsis", "test_hanya_docstring"}}),
    ("TC-09", "invalid_trivial_assert.py",
     {"FORBID TRIVIAL_ASSERT": {"test_trivial_pytest", "test_trivial_unittest"}}),
    ("TC-10", "invalid_duplicate_assert.py",
     {"FORBID DUPLICATE_ASSERT": {"test_duplikat_pytest", "test_duplikat_unittest"}}),
    ("TC-11", "invalid_conditional.py",
     {"FORBID CONDITIONAL": {"test_dengan_if", "test_dengan_for", "test_dengan_while", "test_dengan_match", "test_dengan_ekspresi_kondisional"}}),
    ("TC-12", "invalid_sleep.py",
     {"FORBID SLEEP": {"test_dengan_time_sleep", "test_dengan_direct_sleep"}}),
    ("TC-13", "invalid_print.py",
     {"FORBID PRINT": {"test_dengan_print"}}),
    ("TC-14", "invalid_skip.py",
     {"FORBID SKIP": {"test_dalam_class_skip", "test_skip_pytest_call", "test_skip_pytest_decorator", "test_skip_unittest_call", "test_skip_unittest_decorator", "test_skipif_pytest_decorator"}}),
    ("TC-15", "invalid_exception_handling.py",
     {"FORBID EXCEPTION_HANDLING": {"test_dengan_try_except", "test_dengan_raise"}}),
    ("TC-16", "invalid_magic_number.py",
     {"FORBID MAGIC_NUMBER": {"test_magic_number_langsung", "test_magic_number_bersarang",
                              "test_magic_number_keyword_arg"}}),
]


def main():
    rules = load_rules((CASES / "rules.dsl").read_text(encoding="utf-8"))
    matched = 0
    for code, filename, expected in TEST_CASES:
        source = (CASES / filename).read_text(encoding="utf-8")
        total, results = evaluate(source, rules)
        actual = {name: {where for _, where, _ in found}
                  for name, found in results if found}
        ok = actual == expected
        matched += ok
        print(f"=== {code}: {filename} ===")
        print(report(total, results))
        print(f"Status test case: {'SESUAI' if ok else 'TIDAK SESUAI'}")
        if not ok:
            print(f"  Diharapkan FAIL: {expected}")
            print(f"  Hasil FAIL     : {actual}")
        print()
    print(f"Total: {matched}/{len(TEST_CASES)} test case sesuai ekspektasi")
    return 0 if matched == len(TEST_CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
