# Rancangan Proyek Domain-Specific Language (DSL)

## 1. Identitas Proyek
- **Nama DSL:** Python Unit Test Validator DSL
- **Nama Kelompok:** `Ingin Balik Kampung, Namun Terhalang Tubes`
- **Anggota Kelompok:**
  1. `Gharin Fawwaz - 251524102`
  2. `Rusdya Setiyo Aji - 251524122`
- **Kelas:** `2D`
- **Topik DSL:** Validasi Struktur dan Kualitas Dasar Unit Test Python

---

## 2. Latar Belakang dan Tujuan

### Latar Belakang
Dalam pengembangan perangkat lunak menggunakan Python, pengujian unit (*unit testing*) berperan penting untuk memastikan setiap fungsi bekerja sesuai spesifikasi. Namun, dalam praktiknya, baik pada proyek perangkat lunak maupun tugas perkuliahan, *test runner* seperti `pytest` atau `unittest` tetap dapat melaporkan status **lulus (`passed`)** meskipun berkas uji mengandung *test smells* (praktik penulisan test yang buruk). Test smell didefinisikan sebagai gejala pada kode test yang menunjukkan masalah yang lebih dalam (Garousi & Küçük, 2018) dan konsepnya diperkenalkan oleh van Deursen et al. (2001). Contoh pelanggaran yang menjadi fokus DSL ini:

1. **Unknown Test (Tanpa Asersi):** Fungsi pengujian tidak memiliki pernyataan asersi, sehingga test tetap lolos tanpa memverifikasi keluaran. Garousi & Küçük (2018) mencatat bahwa ketiadaan asersi membuat test tidak mampu mendeteksi cacat pada *production code*.
2. **Empty Test:** Fungsi pengujian tidak memiliki pernyataan yang dapat dieksekusi (misalnya hanya berisi `pass` sebagai *placeholder*).
3. **Assertion Roulette:** Beberapa asersi tanpa pesan penjelas, sehingga sulit diketahui asersi mana yang gagal.
4. **Asersi Tidak Bermakna:** *Redundant Assertion* (misalnya `assert True`) dan *Duplicate Assert*.
5. **Eager Test:** Satu fungsi uji memverifikasi terlalu banyak hal sekaligus.
6. **Logika dan Efek Samping dalam Test:** *Conditional Test Logic*, *Sleepy Test*, *Redundant Print*, *Ignored Test*, *Exception Handling*, dan *Magic Number Test*.
7. **Salah Konvensi Penamaan (*Silent Discovery Miss*):** Fungsi pengujian tidak diawali prefiks `test_`, atau class pengujian tidak diawali `Test` (dan bukan turunan `unittest.TestCase`), sehingga diam-diam dilewati oleh *test runner*. Kesalahan pada nama class lebih berbahaya karena membuat seluruh method di dalamnya dilewati. *(Istilah "Silent Discovery Miss" adalah istilah buatan penulis untuk menamai masalah ini, bukan istilah baku dari literatur.)*

Deteksi manual terhadap pelanggaran tersebut melelahkan dan rawan terlewat, sedangkan penulisan aturan secara *hardcode* di dalam program Python membuat aturan sulit disesuaikan dengan kebutuhan proyek atau rubrik penilaian yang berbeda. Oleh karena itu, diperlukan sebuah *Domain-Specific Language* (DSL) deklaratif untuk mendefinisikan aturan validasi *unit test* Python sebagai *quality gate* statis sebelum pengujian dijalankan.

### Tujuan
1. Merancang DSL sederhana menggunakan notasi EBNF dan parser **Lark** untuk menuliskan aturan validasi *unit test* Python.
2. Memanfaatkan **Tree-sitter** (`tree-sitter-python`) untuk mem-parsing berkas *unit test* menjadi *Concrete Syntax Tree* (CST) dan mengekstrak informasi strukturalnya.
3. Mengembangkan *interpreter* dan *rule evaluator* yang membandingkan aturan pada berkas `.dsl` dengan hasil ekstraksi CST dari berkas `.py`.
4. Menghasilkan laporan hasil analisis statis (`PASS` / `FAIL`) secara otomatis dan mudah dibaca.

---

## 3. Praktik atau Standar Acuan
- **Nama standar/praktik:** Konvensi *Test Discovery* Python (`pytest` dan `unittest`) serta Taksonomi *Test Smells* (`tsDetect`, van Deursen et al., Garousi & Küçük).
- **Sumber referensi:**
  - Peruma et al. (2020), *tsDetect: An Open Source Test Smells Detection Tool* (ESEC/FSE '20): https://doi.org/10.1145/3368089.3417921
  - van Deursen et al. (2001), *Refactoring Test Code* (XP 2001).
  - Garousi & Küçük (2018), *Smells in software test code: A survey of knowledge in industry and academia* (Journal of Systems and Software, 138): https://doi.org/10.1016/j.jss.2017.12.013
  - `pytest` Documentation, *Conventions for Python test discovery*: https://docs.pytest.org/en/stable/explanation/goodpractices.html
  - Python Software Foundation, *`unittest` — Unit testing framework*: https://docs.python.org/3/library/unittest.html

### Disclaimer: Sumber Acuan Berbasis Java dan Adaptasi ke Python
Sebagian besar sumber acuan test smell (terutama `tsDetect`) dirancang dan dievaluasi untuk **Java dengan JUnit**, bukan Python. Karena itu, definisi smell diadaptasi oleh penulis ke ekosistem Python (`pytest` dan `unittest`). Adaptasi ini merupakan keputusan desain penulis dan **belum divalidasi secara empiris** seperti evaluasi pada makalah asli. Pemetaan konsepnya:

| Konsep di Java/JUnit (sumber acuan) | Padanan di Python (adaptasi DSL ini) |
|---|---|
| Method `public` ber-anotasi `@Test` atau bernama diawali `test` (tsDetect, Bagian 4) | Fungsi atau method diawali prefiks `test_` (konvensi `pytest`/`unittest`) |
| Berkas test dikenali dari nama yang diawali atau diakhiri `test` (tsDetect, Bagian 4) | Class diawali `Test` atau turunan `unittest.TestCase` (konvensi `pytest`/`unittest`) |
| `assertXxx(...)` JUnit | `assert` dan `self.assert*` |
| `@Test(expected=...)` | `pytest.raises` dan `self.assertRaises` |
| `@Ignore` | `@pytest.mark.skip`, `@unittest.skip`, dan sejenisnya |
| `Thread.sleep()` | `time.sleep()` |
| `System.out.println` dan sejenisnya | `print()` |
| `try/catch` dan `throw` | `try/except` dan `raise` |
| `if`, `switch`, `for`, `while`, ekspresi kondisional | `if`, `match`, `for`, `while`, ekspresi kondisional |

### Alasan Pemilihan Acuan
- **Peruma et al. (2020)** merumuskan aturan deteksi yang eksplisit per smell, sehingga dapat diterjemahkan langsung menjadi rule DSL.
- **van Deursen et al. (2001)** memberikan definisi awal *test smell* beserta refactoring untuk memperbaikinya.
- **Garousi & Küçük (2018)** merangkum literatur akademik dan industri sebagai landasan latar belakang.
- **Dokumentasi `pytest` dan `unittest`** adalah sumber resmi konvensi penemuan test di Python.

### Ketentuan yang Digunakan

| No | Ketentuan | Dasar |
|----|-----------|-------|
| 1 | **Konvensi penamaan**: fungsi atau method pengujian diawali prefiks `test_`, dan class pengujian diawali `Test` atau turunan `unittest.TestCase`, agar ditemukan *test runner*. | Dokumentasi `pytest` (fungsi atau method berawalan `test`, baik di luar maupun di dalam class `Test*`) dan `unittest` (turunan `TestCase`). Padanan di `tsDetect`: pengenalan test file dan test method dari nama berawalan atau berakhiran `test` (Bagian 4). |
| 2 | **Keberadaan asersi (*Unknown Test*)**: setiap fungsi uji memiliki minimal satu asersi. | Peruma et al. (2020), Tabel 1. |
| 3 | **Larangan test kosong (*Empty Test*)**. | Peruma et al. (2020), Tabel 1. |
| 4 | **Pesan asersi (*Assertion Roulette*)**: jika ada lebih dari satu asersi, setiap asersi harus berpesan. | Peruma et al. (2020), Tabel 1; van Deursen et al. (2001), Smell 7 dan Refactoring 5. |
| 5 | **Larangan asersi trivial (*Redundant Assertion*)** dan **asersi ganda (*Duplicate Assert*)**. | Peruma et al. (2020), Tabel 1. |
| 6 | **Larangan logika kondisional (*Conditional Test Logic*)**. | Peruma et al. (2020), Tabel 1; Garousi & Küçük (2018), Tabel 4. |
| 7 | **Larangan `sleep` (*Sleepy Test*)**, **`print` (*Redundant Print*)**, **test yang di-skip (*Ignored Test*)**, **penanganan exception (*Exception Handling*)**, dan **angka ajaib (*Magic Number Test*)**. | Peruma et al. (2020), Tabel 1. Untuk *Magic Number*, Garousi & Küçük (2018) mencatat pengecualian nilai 0, 0.0, 1, dan 1.0. |
| 8 | **Batas minimum dan maksimum jumlah asersi per fungsi uji**. Minimum 1 mengikuti *Unknown Test*. Batas maksimum merupakan **heuristik desain** yang terinspirasi *Eager Test*. | van Deursen et al. (2001), Smell 5; Garousi & Küçük (2018), Bagian 2.1. Angka ambang batas tidak ditetapkan literatur dan dapat dikonfigurasi pengguna. |

---

## 4. Rancangan DSL
- **Karakteristik:** DSL bersifat deklaratif (*rule-based*), ringkas, dan mudah dibaca menyerupai bahasa Inggris teknis. Setiap blok pemeriksaan diawali dengan `CHECK UNIT_TEST`, diikuti satu atau lebih aturan (*rules*), dan ditutup dengan `END`.
- **Pengguna:** Mahasiswa, pengajar/asisten praktikum, atau pengembang Python yang ingin memvalidasi kualitas dasar berkas *unit test* secara cepat.

### 4.1 Contoh Penggunaan DSL
```text
CHECK UNIT_TEST
    REQUIRE PREFIX test_
    REQUIRE CLASS_PREFIX Test
    REQUIRE ASSERT
    REQUIRE ASSERT_MESSAGE
    MIN ASSERT_COUNT 1
    MAX ASSERT_COUNT 5
    FORBID EMPTY_TEST
    FORBID TRIVIAL_ASSERT
    FORBID DUPLICATE_ASSERT
    FORBID CONDITIONAL
    FORBID SLEEP
    FORBID PRINT
    FORBID SKIP
    FORBID EXCEPTION_HANDLING
    FORBID MAGIC_NUMBER
END
```
Pengguna tidak wajib memakai semua aturan; cukup tulis aturan yang diinginkan.

### 4.2 Ruang Lingkup
1. Validasi **struktur statis** satu berkas *unit test* Python (`.py`) per eksekusi, berdasarkan satu berkas aturan `.dsl`.
2. Mendukung dua gaya penulisan test: fungsi/method bergaya `pytest` (`assert`) dan class turunan `unittest.TestCase` (`self.assert*`).
3. Mencakup 15 aturan: prefiks nama fungsi dan class, keberadaan dan batas jumlah asersi, pesan asersi, test kosong, asersi trivial, asersi ganda, logika kondisional, `sleep`, `print`, test yang di-skip, penanganan exception, dan angka ajaib.
4. Keluaran berupa laporan `PASS` / `FAIL` per aturan, beserta nama fungsi dan nomor baris yang melanggar.

### 4.3 Batasan
1. **Analisis hanya statis.** Kode test tidak dijalankan, sehingga DSL tidak dapat menilai apakah test benar-benar lolos, tidak *flaky*, atau memiliki *coverage* yang memadai.
2. **Kualitas asersi tidak dinilai secara semantik.** Asersi yang ada hanya dihitung. DSL tidak memeriksa apakah asersi tersebut bermakna secara logika, kecuali pola trivial yang terdefinisi pada `FORBID TRIVIAL_ASSERT`.
3. **Definisi asersi.** Yang dihitung sebagai asersi: pernyataan `assert`, pemanggilan `self.assert*` (termasuk `self.assertRaises`), serta `pytest.raises`. Pemanggilan seperti `mock.assert_called_with` **tidak** dihitung.
4. **Definisi fungsi uji dan calon test salah nama.**
   - *Fungsi uji* adalah fungsi *top-level* atau method (di class mana pun) yang namanya diawali prefiks (nilai pada `REQUIRE PREFIX`, default `test_`). Aturan lain (asersi, test kosong, dan seterusnya) dievaluasi terhadap himpunan ini.
   - *Calon test salah nama* adalah fungsi atau method yang **berisi asersi tetapi namanya tidak diawali prefiks**. Keberadaannya dilaporkan oleh `REQUIRE PREFIX`. Dikecualikan: fungsi berawalan `_` dan fungsi yang dipanggil dari fungsi lain di berkas yang sama (dianggap *helper*).
   - *Class uji* adalah class berawalan `Test` (atau nilai pada `REQUIRE CLASS_PREFIX`) atau turunan `unittest.TestCase`, yaitu class dengan basis `TestCase` atau `unittest.TestCase`.
   - Karena kandidat ditentukan dari keberadaan asersi, helper asersi yang tidak berawalan `_` dan tidak dipanggil di berkas yang sama, serta *hook* `unittest` atau *fixture* `pytest` yang berisi asersi, dapat terlapor keliru (*false positive*). Sebaliknya, test salah nama yang sama sekali tidak berisi asersi tidak terdeteksi oleh `REQUIRE PREFIX`.
5. **Aturan `ASSERT_MESSAGE`** mengikuti `tsDetect` (dengan pengecualian `pytest.raises` dan `self.assertRaises*`, yang tidak diwajibkan berpesan): pelanggaran hanya terjadi jika sebuah fungsi uji memiliki **lebih dari satu** asersi dan sebagian di antaranya tidak berpesan. Pengenalan pesan pada `self.assert*` didasarkan pada argumen `msg=` atau jumlah argumen posisional untuk metode umum (`assertEqual`, `assertTrue`, dan sejenisnya).
6. **Aturan `MAGIC_NUMBER`** bersifat **ketat**: seluruh literal numerik (`integer` dan `float`) di mana pun di dalam ekspresi asersi dianggap pelanggaran, termasuk yang bersarang. Nilai `0`, `1`, `-1`, `0.0`, `1.0` dikecualikan. `tsDetect` merumuskan aturannya sebagai literal numerik pada argumen asersi; pemeriksaan hingga ke ekspresi bersarang adalah keputusan desain penulis yang lebih ketat daripada acuan.
   - Pada `assert`, seluruh sub-ekspresi diperiksa. Contoh: `assert add(2, 3) == expected` melanggar karena `2` dan `3`; `assert apply_discount(100) == 90` melanggar karena `100` dan `90`.
   - Pada `self.assert*` dan `pytest.raises`, semua argumen diperiksa (termasuk argumen kata kunci seperti `places=2`), kecuali argumen pesan (`msg`).
   - Literal di luar ekspresi asersi tidak diperiksa. Memindahkan angka ke variabel bernama sebelum asersi (`expected = 5`) merupakan perbaikan yang diharapkan untuk smell ini.
7. **Cakupan per berkas.** Aturan jumlah minimal fungsi uji per berkas tidak disertakan karena belum ditemukan justifikasi pada literatur acuan. Validasi lintas berkas atau seluruh *test suite* di luar ruang lingkup.
8. **Penamaan berkas tidak diperiksa, dan pemeriksaan class terbatas pada nama.** Konvensi berkas `test_*.py` / `*_test.py` tidak divalidasi. Untuk class, hanya nama dan basis `unittest.TestCase` yang diperiksa; syarat `pytest` bahwa class test tidak boleh memiliki `__init__` tidak divalidasi. Prefiks `test_` pada DSL juga lebih ketat daripada `pytest`/`unittest`, yang hanya mensyaratkan awalan `test`.
9. **Adaptasi dari Java.** Sebagaimana disebut pada Bab 3, definisi smell diadaptasi dari sumber berbasis Java dan belum dievaluasi akurasinya (*precision* dan *recall*) pada kode Python.
10. **Fitur Python dinamis** (metaprogramming, fungsi uji yang dibuat dinamis, `pytest.mark.parametrize` yang diekspansi saat *runtime*) tidak dianalisis.

---

## 5. Grammar DSL

### Spesifikasi EBNF
```ebnf
check_statement  = "CHECK", "UNIT_TEST", rule, { rule }, "END" ;
rule             = min_assert_rule
                 | max_assert_rule
                 | prefix_rule
                 | class_prefix_rule
                 | require_rule
                 | forbid_rule ;
min_assert_rule  = "MIN", "ASSERT_COUNT", number ;
max_assert_rule  = "MAX", "ASSERT_COUNT", number ;
prefix_rule      = "REQUIRE", "PREFIX", name ;
class_prefix_rule = "REQUIRE", "CLASS_PREFIX", name ;
require_rule     = "REQUIRE", ( "ASSERT" | "ASSERT_MESSAGE" ) ;
forbid_rule      = "FORBID", forbid_target ;
forbid_target    = "EMPTY_TEST"
                 | "TRIVIAL_ASSERT"
                 | "DUPLICATE_ASSERT"
                 | "CONDITIONAL"
                 | "SLEEP"
                 | "PRINT"
                 | "SKIP"
                 | "EXCEPTION_HANDLING"
                 | "MAGIC_NUMBER" ;
number           = digit, { digit } ;
name             = ( letter | "_" ), { letter | digit | "_" } ;
```

### Implementasi Grammar Lark (`grammar.lark`)
```lark
start: check_statement

check_statement: "CHECK" "UNIT_TEST" rule+ "END"

?rule: min_assert_rule
     | max_assert_rule
     | prefix_rule
     | class_prefix_rule
     | require_assert_rule
     | require_message_rule
     | forbid_rule

min_assert_rule: "MIN" "ASSERT_COUNT" NUMBER
max_assert_rule: "MAX" "ASSERT_COUNT" NUMBER
prefix_rule: "REQUIRE" "PREFIX" NAME
class_prefix_rule: "REQUIRE" "CLASS_PREFIX" NAME
require_assert_rule: "REQUIRE" "ASSERT"
require_message_rule: "REQUIRE" "ASSERT_MESSAGE"

forbid_rule: "FORBID" forbid_target

?forbid_target: "EMPTY_TEST"         -> empty_test
              | "TRIVIAL_ASSERT"     -> trivial_assert
              | "DUPLICATE_ASSERT"   -> duplicate_assert
              | "CONDITIONAL"        -> conditional
              | "SLEEP"              -> sleep
              | "PRINT"              -> print_call
              | "SKIP"               -> skip
              | "EXCEPTION_HANDLING" -> exception_handling
              | "MAGIC_NUMBER"       -> magic_number

NAME: /[a-zA-Z_][a-zA-Z0-9_]*/
NUMBER: /[0-9]+/
COMMENT: /#[^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT
```

---

## 6. Rules dan Semantic Analysis

### Daftar Rules Validasi
Aturan validasi ditulis di dalam berkas `.dsl` (contoh: `test_cases/rules.dsl`). Aturan 2 sampai 14 dievaluasi **per fungsi uji** (definisi pada Bab 4.3 butir 4). Aturan 1 dievaluasi terhadap calon test salah nama, dan aturan 15 terhadap class.

| No | Aturan DSL | Smell / Konvensi | Kondisi `PASS` |
|----|------------|------------------|----------------|
| 1 | `REQUIRE PREFIX <prefix>` | *Silent Discovery Miss* (istilah penulis) | Tidak ada fungsi atau method yang berisi asersi namun namanya tidak diawali `<prefix>` (lihat Bab 4.3 butir 4). |
| 2 | `REQUIRE ASSERT` | Unknown Test | Setiap fungsi uji memiliki minimal satu asersi. Setara dengan `MIN ASSERT_COUNT 1`. |
| 3 | `MIN ASSERT_COUNT <n>` | Unknown Test (n = 1) | Setiap fungsi uji memiliki minimal `n` asersi. |
| 4 | `MAX ASSERT_COUNT <n>` | Eager Test (heuristik) | Setiap fungsi uji memiliki paling banyak `n` asersi. |
| 5 | `REQUIRE ASSERT_MESSAGE` | Assertion Roulette | Tidak ada fungsi uji dengan lebih dari satu asersi yang sebagian asersinya tanpa pesan. |
| 6 | `FORBID EMPTY_TEST` | Empty Test | Tidak ada fungsi uji yang tubuhnya hanya berisi `pass`, `...`, docstring, atau komentar. |
| 7 | `FORBID TRIVIAL_ASSERT` | Redundant Assertion | Tidak ada asersi trivial: `assert True`, `assert 1 == 1`, `assert x == x`, `self.assertTrue(True)`, `self.assertEqual(a, a)`. |
| 8 | `FORBID DUPLICATE_ASSERT` | Duplicate Assert | Tidak ada dua asersi atau lebih dengan ekspresi identik dalam satu fungsi uji. |
| 9 | `FORBID CONDITIONAL` | Conditional Test Logic | Tidak ada `if`, `for`, `while`, `match`, atau ekspresi kondisional dalam fungsi uji. |
| 10 | `FORBID SLEEP` | Sleepy Test | Tidak ada pemanggilan `time.sleep` / `sleep`. |
| 11 | `FORBID PRINT` | Redundant Print | Tidak ada pemanggilan `print`. |
| 12 | `FORBID SKIP` | Ignored Test | Tidak ada dekorator skip (`@pytest.mark.skip`, `@pytest.mark.skipif`, `@unittest.skip*`) pada fungsi atau class, dan tidak ada pemanggilan `pytest.skip()` / `self.skipTest()`. |
| 13 | `FORBID EXCEPTION_HANDLING` | Exception Handling | Tidak ada `try/except` atau `raise` dalam fungsi uji. `pytest.raises` dan `self.assertRaises` **bukan** pelanggaran. |
| 14 | `FORBID MAGIC_NUMBER` | Magic Number Test | Tidak ada literal numerik selain `0`, `1`, `-1`, `0.0`, `1.0` di mana pun dalam ekspresi asersi, termasuk argumen bersarang (lihat Bab 4.3 butir 6). |
| 15 | `REQUIRE CLASS_PREFIX <prefix>` | Silent Discovery Miss (level class) | Tidak ada class yang memuat fungsi uji atau calon test salah nama tetapi namanya tidak diawali `<prefix>` dan bukan turunan `unittest.TestCase`. Method di dalam class tersebut tetap dievaluasi oleh aturan lain. |

### Proses Semantic Analysis
Analisis semantik menggabungkan hasil ekstraksi CST **Tree-sitter** (`tree-sitter-python`) dan objek aturan hasil interpretasi **Lark**:

1. **Ekstraksi CST (Jalur Source Code):**
   - Menelusuri node `function_definition` (termasuk yang dibungkus `decorated_definition`) di *top-level* dan di dalam `class_definition`, termasuk dekoratornya.
   - Menandai setiap fungsi sebagai fungsi uji (nama berprefiks) atau calon test salah nama (berisi asersi, tidak berprefiks, bukan `_`, dan tidak dipanggil dari fungsi lain di berkas yang sama), sesuai Bab 4.3 butir 4.
   - Untuk setiap `class_definition`, memeriksa nama dan daftar basis (`argument_list`) untuk menentukan apakah class berawalan `Test` atau turunan `unittest.TestCase`.
   - Untuk setiap fungsi uji, memeriksa: asersi (`assert_statement`, `call` ke `self.assert*` atau `pytest.raises`), pesan asersi, isi kosong (`pass_statement`, `ellipsis`, docstring), struktur kontrol (`if_statement`, `for_statement`, `while_statement`, `match_statement`, `conditional_expression`), `try_statement` dan `raise_statement`, pemanggilan `sleep`, `print`, atau `skip`, literal numerik di dalam asersi (kecuali argumen pesan), serta dekorator.
2. **Interpretasi DSL (Jalur Rules):**
   - Parser Lark mengubah berkas `.dsl` menjadi parse tree, lalu fungsi `load_rules` menerjemahkan setiap node aturan menjadi pasangan (nama aturan, nilai).
   - **Validasi semantik DSL:** nilai `MIN ASSERT_COUNT` tidak boleh lebih besar daripada `MAX ASSERT_COUNT`, dan aturan yang sama tidak boleh dideklarasikan ganda dengan nilai berbeda. Pelanggaran dilaporkan sebagai kesalahan DSL sebelum evaluasi dimulai.
3. **Evaluasi Aturan:**
   - Setiap aturan dibandingkan dengan data hasil ekstraksi CST.
   - Jika seluruh syarat aturan terpenuhi, status aturan `PASS`; jika ada pelanggaran, status `FAIL` beserta nama fungsi dan nomor baris yang melanggar. Status keseluruhan berkas adalah `PASS` hanya jika semua aturan `PASS`.

## 7. Implementasi

Implementasi berada di `main.py` (Python 3.10 ke atas) dengan dependensi **Lark**, **tree-sitter**, dan **tree-sitter-python**.

| Tahap | Fungsi | Penjelasan |
|---|---|---|
| Parsing DSL | `PARSER`, `load_rules` | Lark (parser LALR) membaca `grammar.lark`. Parse tree diubah menjadi daftar pasangan (aturan, nilai), lalu divalidasi secara semantik. |
| Ekstraksi source code | `collect_functions`, `assertions`, `called_names` | Tree-sitter mengambil fungsi, method, asersi, dan pemanggilan antarfungsi. |
| Evaluasi | `check_function`, `evaluate` | Setiap aturan diperiksa dan pelanggaran dicatat beserta baris dan nama. |
| Laporan | `report` | Menampilkan `PASS`/`FAIL` per aturan dan ringkasan. |

Pemakaian:

```bash
pip install -r requirements.txt
python main.py <berkas_test.py> [berkas_aturan.dsl]
```

Jika berkas aturan tidak disebutkan, dipakai `test_cases/rules.dsl`. *Exit code*: `0` semua aturan `PASS`, `1` ada aturan `FAIL`, `2` kesalahan DSL atau berkas.

---

## 8. Pengujian

Pengujian dijalankan dengan `python run_tests.py` menggunakan 15 aturan pada `test_cases/rules.dsl`. Rincian skenario ada di [`test_cases.md`](../test_cases/test_cases.md) dan keluaran lengkap di [`hasil_pengujian.md`](../test_cases/hasil_pengujian.md).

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

**Total: 16/16 test case sesuai ekspektasi.**

---

## 9. Kesimpulan

DSL ini memungkinkan aturan kualitas *unit test* Python ditulis secara deklaratif dan diubah tanpa menyentuh kode program. Grammar Lark mendukung 15 aturan, dan ke-16 test case memberikan hasil sesuai ekspektasi untuk gaya `pytest` maupun `unittest`.

Keterbatasannya mengikuti Bab 4.3: analisis hanya statis, kualitas asersi tidak dinilai secara semantik, dan adaptasi smell dari Java belum divalidasi secara empiris.

---

## 10. Referensi
1. Peruma, A., Almalki, K., Newman, C. D., Mkaouer, M. W., Ouni, A., & Palomba, F. (2020). *tsDetect: An Open Source Test Smells Detection Tool*. In *Proceedings of the 28th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE ’20)*, November 8–13, 2020, Virtual Event, USA, pp. 1–5. ACM. https://doi.org/10.1145/3368089.3417921 (Situs proyek: https://testsmells.github.io/)
2. van Deursen, A., Moonen, L., van den Bergh, A., & Kok, G. (2001). *Refactoring Test Code*. In *Proceedings of the International Conference on Extreme Programming and Flexible Processes in Software Engineering (XP 2001)*, Cap Esterel, France, pp. 92–95.
3. Garousi, V., & Küçük, B. (2018). *Smells in software test code: A survey of knowledge in industry and academia*. *Journal of Systems and Software*, 138, 52–81. https://doi.org/10.1016/j.jss.2017.12.013
4. Python Software Foundation. *`unittest` — Unit testing framework*. Python 3 Documentation. https://docs.python.org/3/library/unittest.html
5. `pytest` Development Team. *Good Integration Practices — Conventions for Python test discovery*. https://docs.pytest.org/en/stable/explanation/goodpractices.html
