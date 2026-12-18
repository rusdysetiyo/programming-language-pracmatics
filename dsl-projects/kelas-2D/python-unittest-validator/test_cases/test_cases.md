# Daftar Test Cases — Python Unit Test Validator DSL

Pengujian dilakukan menggunakan aturan pada [`rules.dsl`](rules.dsl):
- `MIN TEST_COUNT 2`
- `REQUIRE PREFIX test_`
- `REQUIRE ASSERT`
- `FORBID EMPTY_TEST`

---

## TC-01 — Valid Unit Test (`pytest`)
- **Berkas:** [`sample_valid.py`](sample_valid.py)
- **Deskripsi:** Berkas Python berisi 2 fungsi pengujian (`test_penjumlahan`, `test_pengurangan`) yang seluruhnya diawali `test_`, memiliki pernyataan `assert`, dan tidak kosong.
- **Ekspektasi Hasil:**
  - `MIN TEST_COUNT 2` → `PASS`
  - `REQUIRE PREFIX test_` → `PASS`
  - `REQUIRE ASSERT` → `PASS`
  - `FORBID EMPTY_TEST` → `PASS`
  - **Ringkasan:** `4/4 rules passed`
