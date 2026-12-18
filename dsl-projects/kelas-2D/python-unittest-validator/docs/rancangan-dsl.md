# Rancangan Proyek Domain-Specific Language (DSL)

## 1. Identitas Proyek
- **Nama DSL:** Python Unit Test Validator DSL
- **Nama Kelompok:** `[Isi Nama Kelompok]`
- **Anggota Kelompok:**
  1. `Gharin Fawwaz - 251524102`
  2. `Rusdya Setiyo Aji - 251524122`
- **Kelas:** `2D`
- **Topik DSL:** Validasi Struktur dan Kelengkapan Unit Test Python

---

## 2. Latar Belakang dan Tujuan

### Latar Belakang
Dalam pengembangan perangkat lunak menggunakan Python, pengujian unit (*unit testing*) berperan penting untuk memastikan setiap fungsi bekerja sesuai spesifikasi. Namun, dalam praktiknya—baik pada proyek perangkat lunak maupun tugas perkuliahan—*test runner* seperti `pytest` atau `unittest` tetap dapat melaporkan status **lulus (`passed`)** meskipun berkas uji mengandung *test smells* (praktik penulisan test yang buruk), seperti:
1. **Unknown Test (Tanpa Asersi):** Fungsi pengujian tidak memiliki pernyataan asersi (`assert` atau `self.assert*`), sehingga pengujian tetap lolos tanpa benar-benar memverifikasi keluaran.
2. **Empty Test:** Fungsi pengujian tidak memiliki pernyataan eksekusi yang bermakna (misalnya hanya berisi `pass` sebagai *placeholder*).
3. **Salah Konvensi Penamaan (*Silent Discovery Miss*):** Fungsi pengujian tidak diawali prefiks `test_`, sehingga diam-diam dilewati dan tidak dijalankan oleh *test runner*.
4. **Cakupan Terlalu Minim:** Jumlah kasus uji dalam satu berkas terlalu sedikit untuk menguji skenario dasar (misalnya skenario normal dan skenario batas).

Deteksi manual terhadap pelanggaran tersebut bersifat melelahkan dan rawan terlewat, sedangkan penulisan aturan secara *hardcode* di dalam program Python membuat aturan sulit disesuaikan dengan kebutuhan proyek atau rubrik penilaian yang berbeda. Oleh karena itu, diperlukan sebuah *Domain-Specific Language* (DSL) yang bersifat deklaratif untuk mendefinisikan aturan validasi *unit test* Python sebagai *quality gate* statis sebelum pengujian dijalankan.

### Tujuan
1. Merancang DSL sederhana menggunakan notasi EBNF dan parser **Lark** untuk menuliskan aturan validasi struktur *unit test* Python.
2. Memanfaatkan **Tree-sitter** (`tree-sitter-python`) untuk mem-parsing berkas *unit test* Python menjadi *Concrete Syntax Tree* (CST) dan mengekstrak informasi strukturalnya.
3. Mengembangkan *interpreter* dan *rule evaluator* yang membandingkan aturan pada berkas `.dsl` dengan hasil ekstraksi CST dari berkas `.py`.
4. Menghasilkan laporan hasil analisis statis (`PASS` / `FAIL`) secara otomatis dan mudah dibaca.

---

## 3. Praktik atau Standar Acuan
- **Nama standar/praktik:** Konvensi *Test Discovery* Python (`unittest` & `pytest`) serta Taksonomi *Test Smells* (`tsDetect` / xUnit Guidelines)
- **Sumber referensi:**
  - Python Software Foundation — *`unittest` — Unit testing framework*: https://docs.python.org/3/library/unittest.html
  - `pytest` Documentation — *Conventions for Python test discovery*: https://docs.pytest.org/en/stable/explanation/goodpractices.html
  - Peruma, A., Almalki, K., Newman, C. D., Mkaouer, M. W., Ouni, A., & Palomba, F. (2020) — *tsDetect: An Open Source Test Smells Detection Tool* (ESEC/FSE '20): https://doi.org/10.1145/3368089.3417921
- **Ketentuan yang digunakan:**
  1. **Konvensi Penamaan (`test_*`):** Setiap fungsi atau metode pengujian harus diawali dengan prefiks `test_` agar dapat dikenali oleh *test runner*.
  2. **Keberadaan Asersi (*Unknown Test*):** Mengacu pada definisi *Unknown Test* di `tsDetect`, setiap fungsi pengujian wajib memiliki minimal satu pernyataan asersi (`assert` pada `pytest` atau pemanggilan `self.assert*` pada `unittest`).
  3. **Larangan Test Kosong (*Empty Test*):** Mengacu pada definisi *Empty Test* di `tsDetect`, fungsi pengujian tidak boleh kosong atau hanya berisi `pass` tanpa pernyataan yang dapat dieksekusi.
  4. **Jumlah Minimal Pengujian:** Berkas pengujian harus memiliki jumlah fungsi uji minimal sesuai ambang batas yang ditentukan pada aturan DSL.

---

## 4. Rancangan DSL
- **Karakteristik:** DSL bersifat deklaratif (*rule-based*), ringkas, dan mudah dibaca menyerupai bahasa Inggris teknis. Setiap blok pemeriksaan diawali dengan `CHECK UNIT_TEST`, diikuti satu atau lebih aturan (*rules*), dan ditutup dengan `END`.
- **Pengguna:** Mahasiswa, pengajar/asisten praktikum, atau pengembang Python yang ingin memvalidasi kelengkapan dasar berkas *unit test* secara cepat.
- **Ruang Lingkup:** Validasi struktur statis berkas *unit test* Python (`.py`) yang mencakup jumlah minimal fungsi uji, prefiks nama fungsi uji, keberadaan pernyataan asersi, dan larangan fungsi uji kosong (`pass`).

### Contoh Penggunaan DSL
```text
CHECK UNIT_TEST
    MIN TEST_COUNT 2
    REQUIRE PREFIX test_
    REQUIRE ASSERT
    FORBID EMPTY_TEST
END
```

---

## 5. Grammar DSL

### Spesifikasi EBNF
```ebnf
check_statement     = "CHECK", "UNIT_TEST", rule, { rule }, "END" ;
rule                = min_test_rule
                    | prefix_rule
                    | require_assert_rule
                    | forbid_empty_rule ;
min_test_rule       = "MIN", "TEST_COUNT", number ;
prefix_rule         = "REQUIRE", "PREFIX", name ;
require_assert_rule = "REQUIRE", "ASSERT" ;
forbid_empty_rule   = "FORBID", "EMPTY_TEST" ;
```

### Implementasi Grammar Lark (`grammar.lark`)
```lark
start: check_statement

check_statement: "CHECK" "UNIT_TEST" rule+ "END"

rule: min_test_rule
    | prefix_rule
    | require_assert_rule
    | forbid_empty_rule

min_test_rule: "MIN" "TEST_COUNT" NUMBER
prefix_rule: "REQUIRE" "PREFIX" NAME
require_assert_rule: "REQUIRE" "ASSERT"
forbid_empty_rule: "FORBID" "EMPTY_TEST"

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
Aturan validasi ditulis di dalam berkas `.dsl` (contoh: `test_cases/rules.dsl`):

| No | Aturan DSL | Parameter | Makna / Kondisi `PASS` |
|----|------------|-----------|------------------------|
| 1 | `MIN TEST_COUNT <n>` | `n` (bilangan bulat `>= 0`) | Jumlah fungsi uji (`function_definition`) pada berkas Python minimal sebanyak `n`. |
| 2 | `REQUIRE PREFIX <prefix>` | `prefix` (identifier, misal `test_`) | Seluruh fungsi uji (atau fungsi pada berkas test) harus diawali dengan `<prefix>` (mengabaikan metode bawaan `unittest` seperti `setUp` / `tearDown` jika berada di dalam class `TestCase`). |
| 3 | `REQUIRE ASSERT` | — | Setiap fungsi uji wajib memiliki minimal satu pernyataan `assert` (`assert_statement`) atau pemanggilan `self.assert*` (`call`). |
| 4 | `FORBID EMPTY_TEST` | — | Tidak boleh ada fungsi uji yang tubuhnya kosong atau hanya berisi `pass` (`pass_statement`) / docstring saja. |

### Proses Semantic Analysis
Analisis semantik dilakukan dengan menggabungkan hasil ekstraksi CST **Tree-sitter** (`tree-sitter-python`) dan objek aturan hasil interpretasi **Lark**:
1. **Ekstraksi CST (Jalur Source Code):**
   - Menelusuri seluruh node `function_definition` di dalam berkas `.py`.
   - Untuk setiap fungsi, mencatat nama fungsi (`identifier`), memeriksa apakah di dalam `block`-nya terdapat `assert_statement` atau pemanggilan `self.assert*`, serta memeriksa apakah fungsi hanya berisi `pass_statement` (atau docstring tanpa aksi).
2. **Interpretasi DSL (Jalur Rules):**
   - Parser Lark mengubah berkas `.dsl` menjadi parse tree, lalu *interpreter* menerjemahkan setiap node aturan (`min_test_rule`, `prefix_rule`, `require_assert_rule`, `forbid_empty_rule`) menjadi objek/struktur aturan.
3. **Evaluasi Aturan:**
   - Setiap aturan dibandingkan dengan data hasil ekstraksi CST.
   - Jika seluruh syarat aturan terpenuhi, status evaluasi adalah `PASS`; jika ada pelanggaran (misalnya fungsi uji tanpa `assert` atau berisi `pass`), statusnya adalah `FAIL` beserta detail nama fungsi yang melanggar.

---

## 10. Referensi
1. Peruma, A., Almalki, K., Newman, C. D., Mkaouer, M. W., Ouni, A., & Palomba, F. (2020). *tsDetect: An Open Source Test Smells Detection Tool*. In *Proceedings of the 28th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE ’20)*, November 8–13, 2020, Virtual Event, USA, pp. 1–5. ACM. https://doi.org/10.1145/3368089.3417921 (Situs proyek: https://testsmells.github.io/)
2. Python Software Foundation. *`unittest` — Unit testing framework*. Python 3 Documentation. https://docs.python.org/3/library/unittest.html
3. `pytest` Development Team. *Good Integration Practices — Conventions for Python test discovery*. https://docs.pytest.org/en/stable/explanation/goodpractices.html



