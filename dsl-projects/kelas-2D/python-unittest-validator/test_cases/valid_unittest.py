import unittest
from unittest import TestCase


class KalkulatorCase(unittest.TestCase):
    def setUp(self):
        self.angka_a = 2
        self.angka_b = 3

    def test_penjumlahan_satu_asersi(self):
        expected = 5
        hasil = self.angka_a + self.angka_b
        self.assertEqual(hasil, expected)

    def test_multi_asersi_berpesan(self):
        hasil_nol = self.angka_a - self.angka_a
        hasil_rasio = self.angka_a / self.angka_a
        self.assertEqual(hasil_nol, 0, "Selisih angka dengan dirinya sendiri harus 0")
        self.assertEqual(hasil_rasio, 1.0, msg="Pembagian angka dengan dirinya sendiri harus 1.0")
        self.assertTrue(self.angka_b > 0, msg="Angka b harus lebih besar dari 0")


class TestOperasiError(TestCase):
    def test_pembagian_nol_raises(self):
        pembilang = 10
        penyebut = 0
        with self.assertRaises(ZeroDivisionError):
            _ = pembilang / penyebut
