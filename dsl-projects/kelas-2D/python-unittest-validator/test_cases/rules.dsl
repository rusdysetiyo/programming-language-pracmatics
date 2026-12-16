# Aturan validasi standar untuk berkas unit test Python
CHECK UNIT_TEST
    MIN TEST_COUNT 2
    REQUIRE PREFIX test_
    REQUIRE ASSERT
    FORBID EMPTY_TEST
END
