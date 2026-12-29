"""Python Unit Test Validator DSL (Lark + Tree-sitter).

Pemakaian: python main.py <berkas_test.py> [berkas_aturan.dsl]
Exit code: 0 = semua aturan PASS, 1 = ada FAIL, 2 = galat (DSL/berkas).
"""
import ast  # hanya untuk membaca nilai literal (literal_eval)
import sys
from pathlib import Path

import tree_sitter_python
from lark import Lark
from lark.exceptions import LarkError
from tree_sitter import Language, Parser

BASE = Path(__file__).resolve().parent
PARSER = Lark((BASE / "grammar.lark").read_text(encoding="utf-8"), parser="lalr")
PY_PARSER = Parser(Language(tree_sitter_python.language()))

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


# ---------- Bantuan CST ----------
def text(node):
    return node.text.decode("utf-8")


def line(node):
    return node.start_point[0] + 1


def named(node):
    """Anak bernama, tanpa komentar."""
    return [c for c in node.named_children if c.type != "comment"]


def unwrap(node):
    while node.type == "parenthesized_expression":
        node = named(node)[0]
    return node


def walk(node):
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(reversed(current.children))


def literal(node):
    try:
        return ast.literal_eval(text(node))
    except (ValueError, SyntaxError):
        return None


def dotted(node):
    """`pytest.mark.skip(...)` -> 'pytest.mark.skip'."""
    node = unwrap(node)
    if node.type == "call":
        node = node.child_by_field_name("function")
    parts = []
    while node.type == "attribute":
        parts.append(text(node.child_by_field_name("attribute")))
        node = unwrap(node.child_by_field_name("object"))
    if node.type == "identifier":
        parts.append(text(node))
    return ".".join(reversed(parts))


def method_name(call):
    return dotted(call).split(".")[-1]


def arguments(call):
    """(argumen posisional, [(nama_keyword, nilai)])."""
    args = call.child_by_field_name("arguments")
    if args.type == "generator_expression":
        return [args], []
    positional, keywords = [], []
    for child in named(args):
        if child.type == "keyword_argument":
            keywords.append((text(child.child_by_field_name("name")),
                             child.child_by_field_name("value")))
        elif child.type == "dictionary_splat":
            keywords.append((None, child))
        else:
            positional.append(child)
    return positional, keywords


# ---------- Asersi ----------
def is_assertion(node):
    if node.type == "assert_statement":
        return True
    if node.type != "call":
        return False
    name = dotted(node)
    return name == "pytest.raises" or name.startswith("self.assert")


def assertions(func):
    return sorted(filter(is_assertion, walk(func)), key=lambda n: n.start_byte)


def message_index(call):
    return MSG_POSITION.get(method_name(call)) if dotted(call).startswith("self.") else None


def checked_parts(a):
    if a.type == "assert_statement":
        return named(a)[:1]
    positional, keywords = arguments(a)
    index = message_index(a)
    if index is not None:
        positional = positional[:index]
    return positional + [value for name, value in keywords if name != "msg"]


def has_message(a):
    if a.type == "assert_statement":
        return len(named(a)) > 1
    if "raises" in method_name(a).lower():
        return True
    positional, keywords = arguments(a)
    index = message_index(a)
    return (any(name == "msg" for name, _ in keywords)
            or (index is not None and len(positional) > index))


def dump(node):
    """Bentuk struktural untuk membandingkan dua ekspresi."""
    node = unwrap(node)
    if node.type in ("string", "integer", "float"):
        value = literal(node)
        return (node.type, text(node) if value is None else repr(value))
    if not node.children:
        return (node.type, text(node))
    return (node.type, tuple(dump(c) for c in node.children
                             if c.type not in ("comment", ",", "(", ")")))


def is_trivial(a):
    if a.type == "assert_statement":
        test = unwrap(named(a)[0])
        if test.type in ("true", "ellipsis"):
            return True
        if test.type in ("string", "integer", "float"):
            return bool(literal(test))
        if test.type != "comparison_operator":
            return False
        operands = named(test)
        operators = [c.type for c in test.children if not c.is_named]
        return operators == ["=="] and dump(operands[0]) == dump(operands[1])
    name = method_name(a)
    positional, _ = arguments(a)
    if name in ("assertTrue", "assertFalse") and positional:
        return unwrap(positional[0]).type == name.removeprefix("assert").lower()
    return (name == "assertEqual" and len(positional) >= 2
            and dump(positional[0]) == dump(positional[1]))


def signature(a):
    head = "assert" if a.type == "assert_statement" else dotted(a)
    return (head, tuple(dump(p) for p in checked_parts(a)))


def magic_numbers(a):
    found = []
    for part in checked_parts(a):
        for n in walk(part):
            if n.type in ("integer", "float"):
                value = literal(n)
                if type(value) in (int, float) and value not in ALLOWED_NUMBERS:
                    found.append(value)
    return found


# ---------- Ekstraksi fungsi dan class ----------
def collect_functions(block, cls=None):
    """Hasil: (fungsi, class, dekorator). class = (node, dekorator)."""
    for node in named(block):
        decorators = []
        if node.type == "decorated_definition":
            decorators = [named(d)[0] for d in named(node) if d.type == "decorator"]
            node = node.child_by_field_name("definition")
        if node.type == "function_definition":
            yield node, cls, decorators
        elif node.type == "class_definition":
            yield from collect_functions(node.child_by_field_name("body"),
                                         (node, tuple(decorators)))


def func_name(node):
    return text(node.child_by_field_name("name"))


def called_names(functions):
    names = set()
    for func, _, _ in functions:
        for n in walk(func):
            if n.type == "call":
                name = dotted(n)
                if name.startswith(("self.", "cls.")):
                    name = name.split(".", 1)[1]
                if name != func_name(func):
                    names.add(name)
    return names


def is_empty(func):
    def empty_statement(s):
        if s.type == "pass_statement":
            return True
        if s.type != "expression_statement" or len(named(s)) != 1:
            return False
        value = unwrap(named(s)[0])
        if value.type == "ellipsis":
            return True
        return (value.type in ("string", "concatenated_string")
                and isinstance(literal(value), str))

    return all(map(empty_statement, named(func.child_by_field_name("body"))))


def has_base_testcase(cls_node):
    bases = cls_node.child_by_field_name("superclasses")
    return bases is not None and any(
        dotted(b) in ("TestCase", "unittest.TestCase") for b in named(bases))


# ---------- Evaluasi aturan ----------
def skip_violations(func, cls, decorators):
    skip_names = {"pytest.mark.skip", "pytest.mark.skipif", "unittest.skip",
                  "unittest.skipIf", "unittest.skipUnless", "skip", "skipIf", "skipUnless"}
    all_decorators = list(decorators) + (list(cls[1]) if cls else [])
    lines = [line(d) for d in all_decorators if dotted(d) in skip_names]
    lines += [line(n) for n in walk(func)
              if n.type == "call" and dotted(n) in ("pytest.skip", "self.skipTest")]
    return lines


def check_function(rule, value, func, cls, decorators):
    found = assertions(func)
    nodes = [n for n in walk(func) if n.is_named]
    count = len(found)
    here = line(func)

    def calls(*names):
        return [n for n in nodes if n.type == "call" and dotted(n) in names]

    if rule == "require_assert":
        return [] if count else [(here, "tidak ada asersi")]
    if rule == "min_assert":
        return [] if count >= value else [(here, f"hanya {count} asersi")]
    if rule == "max_assert":
        return [] if count <= value else [(here, f"{count} asersi")]
    if rule == "require_message":
        if count < 2:
            return []
        return [(line(a), "asersi tanpa pesan") for a in found if not has_message(a)]
    if rule == "empty_test":
        return [(here, "test kosong")] if is_empty(func) else []
    if rule == "trivial_assert":
        return [(line(a), "asersi trivial") for a in found if is_trivial(a)]
    if rule == "duplicate_assert":
        seen, result = set(), []
        for a in found:
            key = signature(a)
            if key in seen:
                result.append((line(a), "asersi ganda"))
            seen.add(key)
        return result
    if rule == "conditional":
        kinds = ("if_statement", "elif_clause", "for_statement", "while_statement",
                 "match_statement", "conditional_expression")
        return [(line(n), "logika kondisional") for n in nodes if n.type in kinds]
    if rule == "sleep":
        return [(line(n), "pemanggilan sleep") for n in calls("sleep", "time.sleep")]
    if rule == "print_call":
        return [(line(n), "pemanggilan print") for n in calls("print")]
    if rule == "skip":
        return [(n, "test di-skip") for n in skip_violations(func, cls, decorators)]
    if rule == "exception_handling":
        return [(line(n), "try/raise di dalam test") for n in nodes
                if n.type in ("try_statement", "raise_statement")]
    if rule == "magic_number":
        return [(line(a), "angka ajaib " + ", ".join(map(str, numbers)))
                for a in found if (numbers := magic_numbers(a))]
    raise ValueError(f"Aturan tidak dikenal: {rule}")


def evaluate(source, rules):
    """Kembalikan (jumlah_fungsi_uji, [(label, [pelanggaran])])."""
    root = PY_PARSER.parse(source.encode("utf-8")).root_node
    if root.has_error:
        raise SyntaxError("berkas Python memiliki kesalahan sintaks")

    functions = list(collect_functions(root))
    config = dict(rules)
    prefix = config.get("prefix", "test_")
    class_prefix = config.get("class_prefix", "Test")

    tests = [f for f in functions if func_name(f[0]).startswith(prefix)]
    helpers = called_names(functions)
    misnamed = [f for f in functions
                if not func_name(f[0]).startswith((prefix, "_"))
                and func_name(f[0]) not in helpers and assertions(f[0])]

    results = []
    for rule, value in rules:
        violations = []
        if rule == "prefix":
            violations = [(line(f), func_name(f), f"nama tidak diawali '{value}'")
                          for f, _, _ in misnamed]
        elif rule == "class_prefix":
            # kunci posisi agar satu class hanya dilaporkan sekali
            classes = {c[0].start_byte: c[0] for _, c, _ in tests + misnamed if c}
            violations = [
                (line(c), func_name(c), f"class tidak diawali '{value}'")
                for c in classes.values()
                if not func_name(c).startswith(class_prefix) and not has_base_testcase(c)]
        else:
            for func, cls, decorators in tests:
                violations += [
                    (number, func_name(func), why)
                    for number, why in check_function(rule, value, func, cls, decorators)]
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
