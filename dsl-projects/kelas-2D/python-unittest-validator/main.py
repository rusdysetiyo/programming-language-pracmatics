"""Python Unit Test Validator DSL.

Pemakaian: python main.py <berkas_test.py> [berkas_aturan.dsl]
Exit code: 0 = semua aturan PASS, 1 = ada FAIL, 2 = galat (DSL/berkas).
"""
import ast
import sys
from pathlib import Path

from lark import Lark
from lark.exceptions import LarkError

BASE = Path(__file__).resolve().parent
PARSER = Lark((BASE / "grammar.lark").read_text(encoding="utf-8"), parser="lalr")

ALLOWED_NUMBERS = {0, 1, -1}
# Jumlah argumen posisional sebelum `msg` pada metode unittest
MSG_POSITION = {
    **dict.fromkeys(["assertTrue", "assertFalse", "assertIsNone", "assertIsNotNone"], 1),
    **dict.fromkeys([
        "assertEqual", "assertNotEqual", "assertIs", "assertIsNot", "assertIn",
        "assertNotIn", "assertIsInstance", "assertNotIsInstance", "assertGreater",
        "assertGreaterEqual", "assertLess", "assertLessEqual", "assertRegex",
        "assertNotRegex", "assertCountEqual", "assertListEqual", "assertTupleEqual",
        "assertSetEqual", "assertDictEqual", "assertSequenceEqual",
        "assertMultiLineEqual"], 2),
    **dict.fromkeys(["assertAlmostEqual", "assertNotAlmostEqual"], 3),
}


class DSLError(Exception):
    pass


# ---------- Interpretasi DSL (Lark) ----------
def load_rules(text):
    """Kembalikan daftar (nama_aturan, nilai) sesuai urutan penulisan."""
    try:
        tree = PARSER.parse(text)
    except LarkError as e:
        raise DSLError(f"Sintaks DSL tidak valid:\n{e}") from e

    rules = {}
    for node in tree.children[0].children:
        name, value = node.data.removesuffix("_rule"), None
        if name == "forbid":
            name = str(node.children[0].data)
        elif node.children:
            token = node.children[0]
            value = int(token) if token.type == "NUMBER" else str(token)
        if name in rules and rules[name] != value:
            raise DSLError(f"Aturan '{label(name, None)}' ditulis ganda dengan nilai berbeda")
        rules[name] = value

    if rules.get("min_assert", 0) > rules.get("max_assert", float("inf")):
        raise DSLError("MIN ASSERT_COUNT tidak boleh lebih besar dari MAX ASSERT_COUNT")
    return list(rules.items())


LABELS = {
    "prefix": "REQUIRE PREFIX", "class_prefix": "REQUIRE CLASS_PREFIX",
    "require_assert": "REQUIRE ASSERT", "require_message": "REQUIRE ASSERT_MESSAGE",
    "min_assert": "MIN ASSERT_COUNT", "max_assert": "MAX ASSERT_COUNT",
    "empty_test": "FORBID EMPTY_TEST", "trivial_assert": "FORBID TRIVIAL_ASSERT",
    "duplicate_assert": "FORBID DUPLICATE_ASSERT", "conditional": "FORBID CONDITIONAL",
    "sleep": "FORBID SLEEP", "print_call": "FORBID PRINT", "skip": "FORBID SKIP",
    "exception_handling": "FORBID EXCEPTION_HANDLING",
    "magic_number": "FORBID MAGIC_NUMBER",
}


def label(name, value):
    return LABELS[name] if value is None else f"{LABELS[name]} {value}"


# ---------- Ekstraksi source code (ast) ----------
def dotted(node):
    """`pytest.mark.skip(...)` -> 'pytest.mark.skip'."""
    if isinstance(node, ast.Call):
        node = node.func
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def assertions(func):
    found = [n for n in ast.walk(func) if isinstance(n, ast.Assert) or (
        isinstance(n, ast.Call) and (dotted(n) == "pytest.raises"
                                     or dotted(n).startswith("self.assert")))]
    return sorted(found, key=lambda n: (n.lineno, n.col_offset))


def method_name(call):
    return dotted(call).split(".")[-1]


def message_index(call):
    return MSG_POSITION.get(method_name(call)) if dotted(call).startswith("self.") else None


def checked_parts(a):
    """Ekspresi yang diperiksa oleh asersi (tanpa pesan)."""
    if isinstance(a, ast.Assert):
        return [a.test]
    index = message_index(a)
    args = a.args if index is None else a.args[:index]
    return list(args) + [k.value for k in a.keywords if k.arg != "msg"]


def has_message(a):
    if isinstance(a, ast.Assert):
        return a.msg is not None
    # pytest.raises / assertRaises tidak punya pesan posisional: dikecualikan
    if "raises" in method_name(a).lower():
        return True
    index = message_index(a)
    return any(k.arg == "msg" for k in a.keywords) or (index is not None and len(a.args) > index)


def is_trivial(a):
    if isinstance(a, ast.Assert):
        t = a.test
        if isinstance(t, ast.Constant):
            return bool(t.value)
        return (isinstance(t, ast.Compare) and len(t.ops) == 1
                and isinstance(t.ops[0], ast.Eq)
                and ast.dump(t.left) == ast.dump(t.comparators[0]))
    name, args = method_name(a), a.args
    if name in ("assertTrue", "assertFalse") and args:
        return isinstance(args[0], ast.Constant) and args[0].value is (name == "assertTrue")
    return name == "assertEqual" and len(args) >= 2 and ast.dump(args[0]) == ast.dump(args[1])


def signature(a):
    head = "assert" if isinstance(a, ast.Assert) else dotted(a)
    return head + "|" + "|".join(ast.dump(p) for p in checked_parts(a))


def magic_numbers(a):
    return [n.value for part in checked_parts(a) for n in ast.walk(part)
            if isinstance(n, ast.Constant) and type(n.value) in (int, float)
            and n.value not in ALLOWED_NUMBERS]


def is_empty(func):
    return all(isinstance(s, ast.Pass) or (
        isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
        and (s.value.value is Ellipsis or isinstance(s.value.value, str)))
        for s in func.body)


def collect_functions(body, cls=None):
    """Fungsi top-level dan method class, sebagai pasangan (fungsi, class)."""
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield node, cls
        elif isinstance(node, ast.ClassDef):
            yield from collect_functions(node.body, node)


def called_names(functions):
    """Nama fungsi yang dipanggil oleh fungsi lain (dianggap helper)."""
    names = set()
    for func, _ in functions:
        for n in ast.walk(func):
            if isinstance(n, ast.Call):
                name = dotted(n)
                if name.startswith(("self.", "cls.")):
                    name = name.split(".", 1)[1]
                if name != func.name:
                    names.add(name)
    return names


# ---------- Evaluasi aturan ----------
def skip_violations(func, cls):
    decorators = list(func.decorator_list) + (list(cls.decorator_list) if cls else [])
    skip_names = {"pytest.mark.skip", "pytest.mark.skipif", "unittest.skip",
                  "unittest.skipIf", "unittest.skipUnless", "skip", "skipIf", "skipUnless"}
    lines = [d.lineno for d in decorators if dotted(d) in skip_names]
    lines += [n.lineno for n in ast.walk(func)
              if isinstance(n, ast.Call) and dotted(n) in ("pytest.skip", "self.skipTest")]
    return lines


def check_function(rule, value, func, cls):
    """Daftar (baris, keterangan) pelanggaran satu aturan pada satu fungsi uji."""
    found = assertions(func)
    nodes = list(ast.walk(func))
    count = len(found)
    here = func.lineno

    if rule == "require_assert":
        return [] if count else [(here, "tidak ada asersi")]
    if rule == "min_assert":
        return [] if count >= value else [(here, f"hanya {count} asersi")]
    if rule == "max_assert":
        return [] if count <= value else [(here, f"{count} asersi")]
    if rule == "require_message":
        if count < 2:
            return []
        return [(a.lineno, "asersi tanpa pesan") for a in found if not has_message(a)]
    if rule == "empty_test":
        return [(here, "test kosong")] if is_empty(func) else []
    if rule == "trivial_assert":
        return [(a.lineno, "asersi trivial") for a in found if is_trivial(a)]
    if rule == "duplicate_assert":
        seen, result = set(), []
        for a in found:
            key = signature(a)
            if key in seen:
                result.append((a.lineno, "asersi ganda"))
            seen.add(key)
        return result
    if rule == "conditional":
        kinds = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Match, ast.IfExp)
        return [(n.lineno, "logika kondisional") for n in nodes if isinstance(n, kinds)]
    if rule == "sleep":
        return [(n.lineno, "pemanggilan sleep") for n in nodes
                if isinstance(n, ast.Call) and dotted(n) in ("sleep", "time.sleep")]
    if rule == "print_call":
        return [(n.lineno, "pemanggilan print") for n in nodes
                if isinstance(n, ast.Call) and dotted(n) == "print"]
    if rule == "skip":
        return [(line, "test di-skip") for line in skip_violations(func, cls)]
    if rule == "exception_handling":
        kinds = (ast.Try, getattr(ast, "TryStar", ast.Try), ast.Raise)
        return [(n.lineno, "try/raise di dalam test") for n in nodes if isinstance(n, kinds)]
    if rule == "magic_number":
        return [(a.lineno, "angka ajaib " + ", ".join(map(str, numbers)))
                for a in found if (numbers := magic_numbers(a))]
    raise ValueError(f"Aturan tidak dikenal: {rule}")


def evaluate(source, rules):
    """Kembalikan (jumlah_fungsi_uji, [(label, [pelanggaran])])."""
    functions = list(collect_functions(ast.parse(source).body))
    config = dict(rules)
    prefix = config.get("prefix", "test_")
    class_prefix = config.get("class_prefix", "Test")

    tests = [(f, c) for f, c in functions if f.name.startswith(prefix)]
    helpers = called_names(functions)
    misnamed = [(f, c) for f, c in functions
                if not f.name.startswith((prefix, "_"))
                and f.name not in helpers and assertions(f)]

    results = []
    for rule, value in rules:
        violations = []
        if rule == "prefix":
            violations = [(f.lineno, f.name, f"nama tidak diawali '{value}'") for f, _ in misnamed]
        elif rule == "class_prefix":
            classes = {c for _, c in tests + misnamed if c}
            violations = [
                (c.lineno, c.name, f"class tidak diawali '{value}'")
                for c in classes
                if not c.name.startswith(class_prefix)
                and not any(dotted(b) in ("TestCase", "unittest.TestCase") for b in c.bases)]
        else:
            for func, cls in tests:
                violations += [(line, func.name, why)
                               for line, why in check_function(rule, value, func, cls)]
        results.append((label(rule, value), sorted(violations)))
    return len(tests), results


def report(total, results):
    lines = [f"Fungsi uji ditemukan: {total}"]
    for name, violations in results:
        lines.append(f"  [{'FAIL' if violations else 'PASS'}] {name}")
        lines += [f"         baris {line}, {where}: {why}" for line, where, why in violations]
    passed = sum(not v for _, v in results)
    lines.append(f"Ringkasan: {passed}/{len(results)} rules passed")
    return "\n".join(lines)


def main(argv):
    if not 1 <= len(argv) <= 2:
        print(__doc__)
        return 2
    target = Path(argv[0])
    dsl = Path(argv[1]) if len(argv) == 2 else BASE / "test_cases" / "rules.dsl"
    try:
        rules = load_rules(dsl.read_text(encoding="utf-8"))
        total, results = evaluate(target.read_text(encoding="utf-8"), rules)
    except (OSError, DSLError, SyntaxError) as e:
        print(f"GALAT: {e}")
        return 2
    print(report(total, results))
    return 1 if any(v for _, v in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
