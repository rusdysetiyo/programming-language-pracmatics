def test_dengan_print():
    a = 3
    b = 4
    hasil = a * b
    expected = 12
    print("Hasil perkalian:", hasil)
    assert hasil == expected
