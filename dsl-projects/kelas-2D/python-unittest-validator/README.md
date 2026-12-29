# Python Unit Test Validator DSL

DSL deklaratif untuk memeriksa struktur dan kualitas dasar *unit test* Python (`pytest` dan `unittest`) secara statis, tanpa menjalankan kode test.

## Identitas
- **Kelas:** 2D
- **Nama Kelompok:** `Ingin Balik Kampung, Namun Terhalang Tubes`
- **Anggota:**
  - Gharin Fawwaz - 251524102
  - Rusdya Setiyo Aji - 251524122

## Cara Menjalankan

Butuh Python 3.10 ke atas.

```bash
python -m pip install -r requirements.txt
python run_tests.py
python main.py test_cases/sample_valid.py
```

## Contoh Aturan

```text
CHECK UNIT_TEST
    REQUIRE PREFIX test_
    REQUIRE ASSERT
    MAX ASSERT_COUNT 5
    FORBID SLEEP
END
```

Daftar lengkap ada di [`test_cases/rules.dsl`](test_cases/rules.dsl).

## Struktur Proyek

| Berkas | Isi |
|---|---|
| `grammar.lark` | Grammar DSL |
| `main.py` | Parser DSL, analisis, dan laporan |
| `run_tests.py` | Menjalankan TC-01 sampai TC-16 |
| `test_cases/` | Berkas uji, aturan, skenario, dan hasil pengujian |
| `docs/rancangan-dsl.md` | Dokumentasi rancangan lengkap |

## Hasil Pengujian

| Kode | Berkas | Jenis | Aturan yang diharapkan FAIL | Hasil | Status |
|---|---|---|---|---|---|
| TC-01 | `sample_valid.py` | Valid (`pytest`) | - | 15/15 | Sesuai |
| TC-02 | `valid_unittest.py` | Valid (`unittest`) | - | 15/15 | Sesuai |
| TC-03 | `invalid_prefix.py` | Tidak valid | `REQUIRE PREFIX test_` | 14/15 | Sesuai |
| TC-04 | `invalid_class_prefix.py` | Tidak valid | `REQUIRE CLASS_PREFIX Test` | 14/15 | Sesuai |
| TC-05 | `invalid_no_assert.py` | Tidak valid | `REQUIRE ASSERT`, `MIN ASSERT_COUNT 1` | 13/15 | Sesuai |
| TC-06 | `invalid_max_assert.py` | Tidak valid | `MAX ASSERT_COUNT 5` | 14/15 | Sesuai |
| TC-07 | `invalid_assert_message.py` | Tidak valid | `REQUIRE ASSERT_MESSAGE` | 14/15 | Sesuai |
| TC-08 | `invalid_empty_test.py` | Tidak valid | `FORBID EMPTY_TEST`, `REQUIRE ASSERT`, `MIN ASSERT_COUNT 1` | 12/15 | Sesuai |
| TC-09 | `invalid_trivial_assert.py` | Tidak valid | `FORBID TRIVIAL_ASSERT` | 14/15 | Sesuai |
| TC-10 | `invalid_duplicate_assert.py` | Tidak valid | `FORBID DUPLICATE_ASSERT` | 14/15 | Sesuai |
| TC-11 | `invalid_conditional.py` | Tidak valid | `FORBID CONDITIONAL` | 14/15 | Sesuai |
| TC-12 | `invalid_sleep.py` | Tidak valid | `FORBID SLEEP` | 14/15 | Sesuai |
| TC-13 | `invalid_print.py` | Tidak valid | `FORBID PRINT` | 14/15 | Sesuai |
| TC-14 | `invalid_skip.py` | Tidak valid | `FORBID SKIP` | 14/15 | Sesuai |
| TC-15 | `invalid_exception_handling.py` | Tidak valid | `FORBID EXCEPTION_HANDLING` | 14/15 | Sesuai |
| TC-16 | `invalid_magic_number.py` | Tidak valid | `FORBID MAGIC_NUMBER` | 14/15 | Sesuai |
