from __future__ import annotations

import unittest

from ynifed.proof.lexer import LexError, Lexer
from ynifed.proof.parser import ParseError, parse_source
from ynifed.proof.proof import ProofEngine


SAFE = """
module arithmetic {
    fn safe_increment(value: u8) -> u8 pure
    requires value < 255;
    ensures result == old(value) + 1;
    {
        prove {
            return value + 1;
        }
    }
}
"""

UNSAFE = """
module arithmetic {
    fn unsafe_increment(value: u8) -> u8 pure
    ensures result == old(value) + 1;
    {
        prove {
            return value + 1;
        }
    }
}
"""

CONTRADICTORY = """
module arithmetic {
    fn unreachable(value: u8) -> u8 pure
    requires value < 10;
    requires value > 20;
    ensures result == old(value);
    {
        prove {
            return value;
        }
    }
}
"""


class LexerTests(unittest.TestCase):
    def test_tokenizes_contract_operators_and_spans(self) -> None:
        tokens = Lexer("requires a <= b && c != 0; :: ->> ~>").tokenize()
        values = [token.value for token in tokens]
        self.assertEqual(values[:-1], [
            "requires", "a", "<=", "b", "&&", "c", "!=", "0", ";", "::", "->>", "~>"
        ])
        self.assertEqual(tokens[0].span.line, 1)
        self.assertEqual(tokens[0].span.column, 1)

    def test_hexadecimal_integer_is_normalized(self) -> None:
        tokens = Lexer("0xFF").tokenize()
        self.assertEqual(tokens[0].value, "255")

    def test_unknown_character_is_rejected(self) -> None:
        with self.assertRaises(LexError):
            Lexer("fn f() -> u8 { # }").tokenize()


class ParserTests(unittest.TestCase):
    def test_parses_minimal_module_and_contract(self) -> None:
        module = parse_source(SAFE, "safe.ynf")
        self.assertEqual(module.name, "arithmetic")
        self.assertEqual(len(module.functions), 1)
        self.assertEqual(module.functions[0].name, "safe_increment")
        self.assertEqual(len(module.functions[0].requires), 1)
        self.assertEqual(len(module.functions[0].ensures), 1)

    def test_requires_semicolon_is_mandatory(self) -> None:
        malformed = SAFE.replace("requires value < 255;", "requires value < 255")
        with self.assertRaises(ParseError):
            parse_source(malformed)

    def test_function_requires_postcondition(self) -> None:
        malformed = SAFE.replace("ensures result == old(value) + 1;", "")
        with self.assertRaises(ParseError):
            parse_source(malformed)

    def test_reserved_words_cannot_be_parameter_names(self) -> None:
        malformed = SAFE.replace("value: u8", "result: u8")
        with self.assertRaises(ParseError):
            parse_source(malformed)


class ProofEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            import z3  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("z3-solver optional dependency is not installed")

    def test_safe_increment_is_proven(self) -> None:
        module = parse_source(SAFE, "safe.ynf")
        report = ProofEngine().prove_function(module.functions[0], SAFE, "safe.ynf")
        self.assertEqual(report.status, "PROVEN")
        self.assertTrue(report.obligations)
        self.assertTrue(all(item.status == "PROVEN" for item in report.obligations))

    def test_missing_precondition_returns_counterexample(self) -> None:
        module = parse_source(UNSAFE, "unsafe.ynf")
        report = ProofEngine().prove_function(module.functions[0], UNSAFE, "unsafe.ynf")
        self.assertEqual(report.status, "REFUTED")
        self.assertTrue(any(item.counterexample for item in report.obligations))

    def test_contradictory_preconditions_are_rejected(self) -> None:
        module = parse_source(CONTRADICTORY)
        report = ProofEngine().prove_function(module.functions[0], CONTRADICTORY)
        self.assertEqual(report.status, "REFUTED")
        self.assertIn("contradictory", report.message)

    def test_effectful_function_is_not_reported_as_proven(self) -> None:
        source = SAFE.replace("pure", "effect IO")
        module = parse_source(source)
        report = ProofEngine().prove_function(module.functions[0], source)
        self.assertEqual(report.status, "UNKNOWN")
        self.assertIn("effectful", report.message)

    def test_report_binds_source_solver_and_target_configuration(self) -> None:
        module = parse_source(SAFE)
        report = ProofEngine(target_bits=32, timeout_ms=2_000).prove_function(
            module.functions[0], SAFE
        )
        self.assertEqual(len(report.source_sha256), 64)
        self.assertNotEqual(report.source_sha256, "0" * 64)
        self.assertEqual(report.target_bits, 32)
        self.assertEqual(report.timeout_ms, 2_000)
        self.assertEqual(report.compiler_version, "0.1.0a1")


if __name__ == "__main__":
    unittest.main()
