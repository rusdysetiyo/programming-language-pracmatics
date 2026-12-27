def test_dengan_if():
    nilai = 10
    batas = 5
    status = "kecil"
    if nilai > batas:
        status = "besar"
    expected = "besar"
    assert status == expected


def test_dengan_for():
    angka_list = [1, 2, 3]
    total = 0
    for item in angka_list:
        total += item
    expected = 6
    assert total == expected


def test_dengan_while():
    hitung = 0
    batas = 3
    while hitung < batas:
        hitung += 1
    assert hitung == batas


def test_dengan_match():
    kode = "OK"
    match kode:
        case "OK":
            hasil = True
        case _:
            hasil = False
    assert hasil


def test_dengan_ekspresi_kondisional():
    nilai = 8
    batas = 5
    label = "lulus" if nilai >= batas else "gagal"
    expected = "lulus"
    assert label == expected
