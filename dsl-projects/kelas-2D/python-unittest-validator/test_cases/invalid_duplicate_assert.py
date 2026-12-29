import unittest


def test_duplikat_pytest():
    a = 4
    b = 6
    expected = 10
    hasil = a + b

    assert hasil == expected, "Hasil penjumlahan harus sesuai"
    assert hasil == expected, "Hasil penjumlahan harus sesuai"


class TestDuplikatUnittest(unittest.TestCase):
    def test_duplikat_unittest(self):
        kata = "plp"
        expected = "PLP"
        hasil = kata.upper()

        self.assertEqual(hasil, expected, "Huruf besar harus sesuai")
        self.assertEqual(hasil, expected, "Huruf besar harus sesuai")
