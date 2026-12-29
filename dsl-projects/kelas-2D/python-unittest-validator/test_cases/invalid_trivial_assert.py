import unittest


def test_trivial_pytest():
    nilai = 10
    assert True, "Asersi selalu benar"
    assert 1 == 1, "Perbandingan konstanta identik"
    assert nilai == nilai, "Perbandingan variabel dengan dirinya sendiri"


class TestTrivialUnittest(unittest.TestCase):
    def test_trivial_unittest(self):
        angka = 5
        self.assertTrue(True, "Asersi boolean literal True")
        self.assertEqual(angka, angka, "Membandingkan variabel dengan dirinya sendiri")
