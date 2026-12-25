from unittest.mock import MagicMock


def test_tanpa_asersi():
    a = 2
    b = 3
    hasil = a + b
    _ = hasil


def test_hanya_mock_assert():
    mock_layanan = MagicMock()
    nilai = "aktif"
    mock_layanan(nilai)
    mock_layanan.assert_called_with(nilai)
