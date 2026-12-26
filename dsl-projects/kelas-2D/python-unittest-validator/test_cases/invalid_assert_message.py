import unittest


def test_multi_assert_tanpa_pesan():
    a = 6
    b = 4
    expected_jumlah = 10
    expected_selisih = 2

    assert a + b == expected_jumlah
    assert a - b == expected_selisih, "Selisih harus sesuai"


class TestPesanUnittest(unittest.TestCase):
    def test_self_assert_tanpa_pesan(self):
        kata = "halo"
        expected_upper = "HALO"
        expected_len = 4

        self.assertEqual(kata.upper(), expected_upper)
        self.assertEqual(len(kata), expected_len)
