import time
from time import sleep


def test_dengan_time_sleep():
    jeda = 0.01
    time.sleep(jeda)
    hasil = 2 + 2
    expected = 4
    assert hasil == expected


def test_dengan_direct_sleep():
    jeda = 0.01
    sleep(jeda)
    hasil = 3 + 3
    expected = 6
    assert hasil == expected
