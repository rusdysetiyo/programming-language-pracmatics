import unittest
import pytest


@pytest.mark.skip(reason="Sementara dilewati")
def test_skip_pytest_decorator():
    a = 2
    b = 3
    expected = 5
    assert a + b == expected


@pytest.mark.skipif(True, reason="Kondisi dilewati")
def test_skipif_pytest_decorator():
    a = 5
    b = 2
    expected = 3
    assert a - b == expected


def test_skip_pytest_call():
    pytest.skip("Dilewati saat runtime")
    a = 2
    b = 4
    expected = 8
    assert a * b == expected


@unittest.skip("Seluruh class dilewati")
class TestSkipClass(unittest.TestCase):
    def test_dalam_class_skip(self):
        expected = 4
        hasil = 2 + 2
        self.assertEqual(hasil, expected)


class TestSkipUnittest(unittest.TestCase):
    @unittest.skip("Method dilewati")
    def test_skip_unittest_decorator(self):
        expected = 6
        hasil = 3 + 3
        self.assertEqual(hasil, expected)

    def test_skip_unittest_call(self):
        self.skipTest("Dilewati dari dalam method")
        expected = 9
        hasil = 3 * 3
        self.assertEqual(hasil, expected)
