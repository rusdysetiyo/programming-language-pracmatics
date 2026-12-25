def test_terlalu_banyak_asersi():
    teks = "python"
    panjang_harapan = 6
    awal = "py"
    akhir = "on"
    subteks = "th"
    kapital = "PYTHON"

    assert len(teks) == panjang_harapan, "Panjang teks harus sesuai"
    assert teks.startswith(awal), "Teks harus diawali 'py'"
    assert teks.endswith(akhir), "Teks harus diakhiri 'on'"
    assert subteks in teks, "Teks harus mengandung 'th'"
    assert teks.upper() == kapital, "Versi huruf besar harus sesuai"
    assert teks.islower(), "Teks harus berupa huruf kecil semua"
