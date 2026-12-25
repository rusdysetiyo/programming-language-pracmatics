# Daftar Test Cases — Python Unit Test Validator DSL

Pengujian berkas Python (`.py`) dilakukan menggunakan seluruh 15 aturan pada [`rules.dsl`](rules.dsl):
- `REQUIRE PREFIX test_`
- `REQUIRE CLASS_PREFIX Test`
- `REQUIRE ASSERT`
- `REQUIRE ASSERT_MESSAGE`
- `MIN ASSERT_COUNT 1`
- `MAX ASSERT_COUNT 5`
- `FORBID EMPTY_TEST`
- `FORBID TRIVIAL_ASSERT`
- `FORBID DUPLICATE_ASSERT`
- `FORBID CONDITIONAL`
- `FORBID SLEEP`
- `FORBID PRINT`
- `FORBID SKIP`
- `FORBID EXCEPTION_HANDLING`
- `FORBID MAGIC_NUMBER`

---

## TC-01 — Valid Unit Test (Gaya `pytest` + Pengecualian Valid)
- **Berkas:** [`sample_valid.py`](sample_valid.py)
- **Deskripsi:** Berkas Python bergaya `pytest` yang memuat fungsi top-level (`test_penjumlahan_sederhana`, `test_nilai_batas_dan_multi_asersi`) dan class `TestPembagian` (`test_pembagian_nol_raises`, `test_identitas_perkalian`). Sekaligus menguji pengecualian yang valid:
  - Fungsi helper `_hitung_tambah` (berawalan `_`) dan `verifikasi_tidak_negatif` (berisi `assert` tetapi dipanggil oleh fungsi uji) tidak memicu *false positive* pada `REQUIRE PREFIX test_`.
  - Fungsi dengan 1 asersi tanpa pesan (`test_penjumlahan_sederhana`) tetap valid terhadap `REQUIRE ASSERT_MESSAGE`.
  - Fungsi dengan > 1 asersi seluruhnya memiliki pesan penjelas.
  - Penggunaan `pytest.raises` dihitung sebagai asersi dan tidak melanggar `FORBID EXCEPTION_HANDLING`.
  - Angka selain pengecualian disimpan ke variabel bernama sebelum asersi, sedangkan literal `0` dan `-1` di dalam asersi tetap diizinkan oleh `FORBID MAGIC_NUMBER`.
- **Ekspektasi Hasil:** Seluruh 15 aturan `PASS` (`15/15 rules passed`).

---

## TC-02 — Valid Unit Test (Gaya `unittest.TestCase`)
- **Berkas:** [`valid_unittest.py`](valid_unittest.py)
- **Deskripsi:** Berkas Python bergaya `unittest` dengan dua class (`KalkulatorCase(unittest.TestCase)` dan `TestOperasiError(TestCase)`). Sekaligus menguji pengecualian yang valid pada gaya `unittest`:
  - `KalkulatorCase` tidak diawali `Test`, tetapi tetap valid terhadap `REQUIRE CLASS_PREFIX Test` karena merupakan turunan `unittest.TestCase`.
  - Metode hook `setUp` (tanpa asersi) tidak memicu `REQUIRE PREFIX test_`.
  - `test_penjumlahan_satu_asersi` hanya memiliki 1 asersi tanpa pesan sehingga tetap valid terhadap `REQUIRE ASSERT_MESSAGE`.
  - `test_multi_asersi_berpesan` memiliki 3 asersi yang seluruhnya berpesan (baik argumen posisional maupun `msg=`), dan hanya memakai literal pengecualian `0` dan `1.0` di dalam asersi.
  - `test_pembagian_nol_raises` menggunakan `with self.assertRaises(ZeroDivisionError)` yang dihitung sebagai asersi dan tidak melanggar `FORBID EXCEPTION_HANDLING`.
- **Ekspektasi Hasil:** Seluruh 15 aturan `PASS` (`15/15 rules passed`).

