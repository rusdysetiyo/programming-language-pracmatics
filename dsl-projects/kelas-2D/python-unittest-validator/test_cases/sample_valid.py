import pytest


def _hitung_tambah(a, b):
    return a + b


def verifikasi_tidak_negatif(nilai):
    assert nilai >= 0, "Nilai tidak boleh negatif"


def test_penjumlahan_sederhana():
    a = 2
    b = 3
    expected = 5
    hasil = _hitung_tambah(a, b)
    assert hasil == expected


def test_nilai_batas_dan_multi_asersi():
    nol = 0
    satu = 1
    hasil_nol = _hitung_tambah(nol, nol)
    hasil_negatif = _hitung_tambah(nol, -1)
    assert hasil_nol == 0, "Hasil penjumlahan nol harus 0"
    assert hasil_negatif == -1, "Hasil penjumlahan dengan -1 harus -1"
    verifikasi_tidak_negatif(satu)


class TestPembagian:
    def test_pembagian_nol_raises(self):
        pembilang = 10
        penyebut = 0
        with pytest.raises(ZeroDivisionError):
            _ = pembilang / penyebut

    def test_identitas_perkalian(self):
        angka = 7
        hasil = angka * 1
        assert hasil == angka, "Perkalian dengan 1 harus menghasilkan angka asal"
        assert hasil > 0, "Hasil harus lebih besar dari 0"
