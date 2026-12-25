def test_penjumlahan():
    a = 2
    b = 3
    expected = 5
    hasil = a + b
    assert hasil == expected


def cek_pengurangan():
    a = 5
    b = 2
    expected = 3
    hasil = a - b
    assert hasil == expected


class TestPerkalian:
    def verifikasi_perkalian(self):
        a = 3
        b = 4
        expected = 12
        hasil = a * b
        assert hasil == expected
