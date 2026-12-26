"""Menjalankan test case pada test_cases/. Pemakaian: python run_tests.py"""
from main import BASE, DSLError, evaluate, load_rules, report

CASES = BASE / "test_cases"
source = (CASES / "sample_valid.py").read_text(encoding="utf-8")


def run(title, dsl):
    print(f"=== {title} ===")
    try:
        print(report(*evaluate(source, load_rules(dsl))))
    except DSLError as e:
        print(f"GALAT: {e}")
    print()


def block(*rules):
    return "CHECK UNIT_TEST\n" + "\n".join(rules) + "\nEND\n"


supported = ["REQUIRE PREFIX test_", "REQUIRE ASSERT", "FORBID EMPTY_TEST"]
run("TC-01 persis seperti test_cases.md (4 aturan)",
    block("MIN TEST_COUNT 2", *supported))
run("TC-01 tanpa MIN TEST_COUNT (3 aturan)", block(*supported))
run("sample_valid.py dengan rules.dsl (15 aturan)",
    (CASES / "rules.dsl").read_text(encoding="utf-8"))
