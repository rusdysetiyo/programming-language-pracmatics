import unittest


def _tambah(a, b):
    return a + b


def test_magic_number_langsung():
    a = 20
    b = 22
    hasil = _tambah(a, b)
    assert hasil == 42


def test_magic_number_bersarang():
    expected = 5
    assert _tambah(2, 3) == expected


class TestMagicNumberUnittest(unittest.TestCase):
    def test_magic_number_keyword_arg(self):
        nilai = 3.141
        target = 3.142
        self.assertAlmostEqual(nilai, target, places=2)
