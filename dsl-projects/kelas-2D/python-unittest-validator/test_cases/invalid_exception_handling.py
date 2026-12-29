def test_dengan_try_except():
    pembilang = 10
    penyebut = 0
    terjadi_error = False
    try:
        _ = pembilang / penyebut
    except ZeroDivisionError:
        terjadi_error = True
    assert terjadi_error


def test_dengan_raise():
    nilai = "valid"
    expected = "valid"
    assert nilai == expected
    raise RuntimeError("Raise manual di dalam test")
