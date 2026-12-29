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

---

## TC-03 — Invalid Prefix Fungsi Uji (`REQUIRE PREFIX test_`)
- **Berkas:** [`invalid_prefix.py`](invalid_prefix.py)
- **Deskripsi:** Memuat fungsi top-level `cek_pengurangan` dan method `TestPerkalian.verifikasi_perkalian` yang keduanya berisi pernyataan `assert`, tidak berawalan `test_` maupun `_`, serta tidak dipanggil dari fungsi lain di berkas yang sama.
- **Ekspektasi Hasil:**
  - `REQUIRE PREFIX test_` → `FAIL` (melaporkan `cek_pengurangan` dan `verifikasi_perkalian`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-04 — Invalid Prefix Class Uji (`REQUIRE CLASS_PREFIX Test`)
- **Berkas:** [`invalid_class_prefix.py`](invalid_class_prefix.py)
- **Deskripsi:** Memuat `class CekKalkulator` yang memiliki method uji `test_penjumlahan` yang valid, tetapi nama class tidak diawali `Test` dan bukan turunan `unittest.TestCase`.
- **Ekspektasi Hasil:**
  - `REQUIRE CLASS_PREFIX Test` → `FAIL` (melaporkan `CekKalkulator`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-05 — Invalid Tanpa Asersi (`REQUIRE ASSERT` & `MIN ASSERT_COUNT 1`)
- **Berkas:** [`invalid_no_assert.py`](invalid_no_assert.py)
- **Deskripsi:** Memuat fungsi `test_tanpa_asersi` (memiliki statement eksekusi namun tanpa asersi sama sekali) dan `test_hanya_mock_assert` (hanya memanggil `mock_layanan.assert_called_with(...)` yang tidak dihitung sebagai asersi sesuai Bab 4.3 butir 3).
- **Ekspektasi Hasil:**
  - `REQUIRE ASSERT` → `FAIL` (melaporkan `test_tanpa_asersi` dan `test_hanya_mock_assert`)
  - `MIN ASSERT_COUNT 1` → `FAIL` (melaporkan `test_tanpa_asersi` dan `test_hanya_mock_assert`)
  - 13 aturan lainnya → `PASS`
  - **Ringkasan:** `13/15 rules passed`

---

## TC-06 — Invalid Melebihi Batas Asersi (`MAX ASSERT_COUNT 5`)
- **Berkas:** [`invalid_max_assert.py`](invalid_max_assert.py)
- **Deskripsi:** Memuat fungsi `test_terlalu_banyak_asersi` dengan 6 pernyataan `assert` yang semuanya unik, tidak trivial, berpesan, dan bebas *magic number*, sehingga hanya melanggar batas maksimal 5 asersi.
- **Ekspektasi Hasil:**
  - `MAX ASSERT_COUNT 5` → `FAIL` (melaporkan `test_terlalu_banyak_asersi`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-07 — Invalid Pesan Asersi (`REQUIRE ASSERT_MESSAGE`)
- **Berkas:** [`invalid_assert_message.py`](invalid_assert_message.py)
- **Deskripsi:** Memuat fungsi `test_multi_assert_tanpa_pesan` (2 `assert` dengan salah satu tanpa pesan) dan metode `TestPesanUnittest.test_self_assert_tanpa_pesan` (2 `self.assertEqual` tanpa pesan) untuk menguji deteksi *Assertion Roulette* pada gaya `pytest` maupun `unittest`.
- **Ekspektasi Hasil:**
  - `REQUIRE ASSERT_MESSAGE` → `FAIL` (melaporkan `test_multi_assert_tanpa_pesan` dan `test_self_assert_tanpa_pesan`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-08 — Invalid Test Kosong (`FORBID EMPTY_TEST`)
- **Berkas:** [`invalid_empty_test.py`](invalid_empty_test.py)
- **Deskripsi:** Memuat tiga variasi fungsi uji kosong sesuai spesifikasi: `test_hanya_pass` (`pass` dan komentar), `test_hanya_ellipsis` (`...`), dan `test_hanya_docstring` (hanya docstring).
- **Ekspektasi Hasil:**
  - `FORBID EMPTY_TEST` → `FAIL` (melaporkan `test_hanya_pass`, `test_hanya_ellipsis`, dan `test_hanya_docstring`)
  - `REQUIRE ASSERT` → `FAIL` (karena fungsi kosong tidak memiliki asersi)
  - `MIN ASSERT_COUNT 1` → `FAIL` (karena fungsi kosong tidak memiliki asersi)
  - 12 aturan lainnya → `PASS`
  - **Ringkasan:** `12/15 rules passed`

---

## TC-09 — Invalid Asersi Trivial (`FORBID TRIVIAL_ASSERT`)
- **Berkas:** [`invalid_trivial_assert.py`](invalid_trivial_assert.py)
- **Deskripsi:** Memuat pola asersi trivial pada gaya `pytest` (`assert True`, `assert 1 == 1`, `assert nilai == nilai`) dan `unittest` (`self.assertTrue(True, ...)`, `self.assertEqual(angka, angka, ...)`).
- **Ekspektasi Hasil:**
  - `FORBID TRIVIAL_ASSERT` → `FAIL` (melaporkan `test_trivial_pytest` dan `test_trivial_unittest`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-10 — Invalid Asersi Duplikat (`FORBID DUPLICATE_ASSERT`)
- **Berkas:** [`invalid_duplicate_assert.py`](invalid_duplicate_assert.py)
- **Deskripsi:** Memuat dua asersi identik dalam satu fungsi pada gaya `pytest` (`test_duplikat_pytest`) dan `unittest` (`TestDuplikatUnittest.test_duplikat_unittest`).
- **Ekspektasi Hasil:**
  - `FORBID DUPLICATE_ASSERT` → `FAIL` (melaporkan `test_duplikat_pytest` dan `test_duplikat_unittest`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-11 — Invalid Logika Kondisional (`FORBID CONDITIONAL`)
- **Berkas:** [`invalid_conditional.py`](invalid_conditional.py)
- **Deskripsi:** Memuat lima fungsi uji yang masing-masing mengandung `if`, `for`, `while`, `match`, dan ekspresi kondisional (`a if cond else b`).
- **Ekspektasi Hasil:**
  - `FORBID CONDITIONAL` → `FAIL` (melaporkan kelima fungsi uji)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-12 — Invalid Pemanggilan `sleep` (`FORBID SLEEP`)
- **Berkas:** [`invalid_sleep.py`](invalid_sleep.py)
- **Deskripsi:** Memuat pemanggilan `time.sleep(...)` (`test_dengan_time_sleep`) dan `sleep(...)` (`test_dengan_direct_sleep`) di dalam fungsi uji.
- **Ekspektasi Hasil:**
  - `FORBID SLEEP` → `FAIL` (melaporkan `test_dengan_time_sleep` dan `test_dengan_direct_sleep`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-13 — Invalid Pemanggilan `print` (`FORBID PRINT`)
- **Berkas:** [`invalid_print.py`](invalid_print.py)
- **Deskripsi:** Memuat pemanggilan `print(...)` di dalam fungsi uji `test_dengan_print`.
- **Ekspektasi Hasil:**
  - `FORBID PRINT` → `FAIL` (melaporkan `test_dengan_print`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-14 — Invalid Test yang Di-skip (`FORBID SKIP`)
- **Berkas:** [`invalid_skip.py`](invalid_skip.py)
- **Deskripsi:** Memuat seluruh pola skip: dekorator `@pytest.mark.skip`, `@pytest.mark.skipif`, `@unittest.skip` pada class dan method, serta pemanggilan `pytest.skip()` dan `self.skipTest()`.
- **Ekspektasi Hasil:**
  - `FORBID SKIP` → `FAIL` (melaporkan seluruh fungsi/class yang di-skip)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-15 — Invalid Penanganan Exception (`FORBID EXCEPTION_HANDLING`)
- **Berkas:** [`invalid_exception_handling.py`](invalid_exception_handling.py)
- **Deskripsi:** Memuat fungsi uji dengan blok `try/except` (`test_dengan_try_except`) dan pernyataan `raise` langsung (`test_dengan_raise`).
- **Ekspektasi Hasil:**
  - `FORBID EXCEPTION_HANDLING` → `FAIL` (melaporkan `test_dengan_try_except` dan `test_dengan_raise`)
  - 14 aturan lainnya → `PASS`
  - **Ringkasan:** `14/15 rules passed`

---

## TC-16 — Invalid Magic Number (`FORBID MAGIC_NUMBER`)
- **Berkas:** [`invalid_magic_number.py`](invalid_magic_number.py)
- **Deskripsi:** Memuat tiga variasi literal numerik non-pengecualian di dalam ekspresi asersi sesuai Bab 4.3 butir 6: literal langsung (`assert hasil == 42`), literal bersarang di argumen fungsi (`assert _tambah(2, 3) == expected`), dan argumen kata kunci (`self.assertAlmostEqual(..., places=2)`).
- **Ekspektasi Hasil:**
  - `FORBID MAGIC_NUMBER` → `FAIL` (melaporkan `test_magic_number_langsung`, `test_magic_number_bersarang`, dan `test_magic_number_keyword_arg`)
  - 14 aturan lainnya → `PASS`