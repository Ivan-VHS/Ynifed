"""Fail-closed contract verifier backed by the Z3 SMT solver.

This first vertical slice proves scalar, pure functions with straight-line bodies.
A missing solver, unsupported construct or solver UNKNOWN is never treated as proof.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
from typing import Any

from . import __version__ as COMPILER_VERSION
from .ast import Assert, Binary, Boolean, Expr, Function, Integer, Let, Name, Old, Return, Unary


class ProofError(ValueError):
    pass


_INTEGER_TYPES = {
    "u8": (0, 2**8 - 1), "u16": (0, 2**16 - 1),
    "u32": (0, 2**32 - 1), "u64": (0, 2**64 - 1),
    "u128": (0, 2**128 - 1),
    "i8": (-(2**7), 2**7 - 1), "i16": (-(2**15), 2**15 - 1),
    "i32": (-(2**31), 2**31 - 1), "i64": (-(2**63), 2**63 - 1),
    "i128": (-(2**127), 2**127 - 1),
    "usize": (0, 2**64 - 1), "isize": (-(2**63), 2**63 - 1),
    "int": (None, None),
}
_BOOL_TYPES = {"bool"}


@dataclass(frozen=True, slots=True)
class ObligationResult:
    name: str
    status: str
    message: str
    counterexample: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "message": self.message,
            "counterexample": dict(self.counterexample),
        }


@dataclass(frozen=True, slots=True)
class FunctionProof:
    function: str
    status: str
    obligations: tuple[ObligationResult, ...]
    source_sha256: str
    solver: str
    solver_version: str
    compiler_version: str
    target_bits: int
    timeout_ms: int
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "function": self.function,
            "status": self.status,
            "message": self.message,
            "source_sha256": self.source_sha256,
            "solver": self.solver,
            "solver_version": self.solver_version,
            "compiler_version": self.compiler_version,
            "target_bits": self.target_bits,
            "timeout_ms": self.timeout_ms,
            "obligations": [item.to_dict() for item in self.obligations],
        }


@dataclass(frozen=True, slots=True)
class _PendingObligation:
    name: str
    formula: Any


@dataclass(slots=True)
class _Context:
    z3: Any
    assumptions: list[Any]
    current_values: dict[str, Any]
    original_values: dict[str, Any]
    current_types: dict[str, str]
    original_types: dict[str, str]
    obligations: list[_PendingObligation]
    timeout_ms: int
    results: list[ObligationResult] = field(default_factory=list)


class ProofEngine:
    def __init__(self, timeout_ms: int = 5_000, target_bits: int = 64):
        if type(timeout_ms) is not int or timeout_ms <= 0:
            raise ValueError("timeout_ms must be a positive integer")
        if target_bits not in {32, 64}:
            raise ValueError("target_bits must be 32 or 64")
        self.timeout_ms = timeout_ms
        self.target_bits = target_bits

    @staticmethod
    def _load_solver() -> Any:
        try:
            import z3  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ProofError(
                "Z3 is not installed; install Ynifed-Core with the 'proof' extra"
            ) from exc
        return z3

    def _bounds(self, type_name: str) -> tuple[int | None, int | None]:
        if type_name == "bool":
            raise ProofError("boolean values do not have integer bounds")
        if type_name == "usize":
            return 0, 2**self.target_bits - 1
        if type_name == "isize":
            return -(2**(self.target_bits - 1)), 2**(self.target_bits - 1) - 1
        try:
            return _INTEGER_TYPES[type_name]
        except KeyError as exc:
            raise ProofError(f"unsupported scalar type {type_name!r}") from exc

    @classmethod
    def _symbol(cls, z3: Any, name: str, type_name: str) -> Any:
        if type_name == "bool":
            return z3.Bool(name)
        if type_name in _INTEGER_TYPES or type_name in {"usize", "isize"}:
            return z3.Int(name)
        raise ProofError(f"unsupported scalar type {type_name!r}")

    def _range_formula(self, z3: Any, value: Any, type_name: str) -> Any | None:
        if type_name == "bool" or type_name == "int":
            return None
        lower, upper = self._bounds(type_name)
        clauses = []
        if lower is not None:
            clauses.append(value >= lower)
        if upper is not None:
            clauses.append(value <= upper)
        return z3.And(*clauses) if len(clauses) > 1 else clauses[0]

    @classmethod
    def _infer_type(cls, expression: Expr, types: dict[str, str], expected: str | None = None) -> str:
        if isinstance(expression, Boolean):
            return "bool"
        if isinstance(expression, Integer):
            return expected if expected in _INTEGER_TYPES or expected in {"usize", "isize"} else "int_literal"
        if isinstance(expression, Name):
            if expression.value not in types:
                raise ProofError(f"unknown identifier {expression.value!r}")
            return types[expression.value]
        if isinstance(expression, Old):
            if expression.value.value not in types:
                raise ProofError(f"old() references unknown input {expression.value.value!r}")
            return types[expression.value.value]
        if isinstance(expression, Unary):
            operand_type = cls._infer_type(expression.operand, types, expected)
            if expression.operator == "!":
                if operand_type != "bool":
                    raise ProofError("logical negation requires bool")
                return "bool"
            if operand_type == "bool":
                raise ProofError("arithmetic negation requires an integer")
            return "int" if operand_type == "int_literal" else operand_type
        if isinstance(expression, Binary):
            left_type = cls._infer_type(expression.left, types, expected)
            right_expected = left_type if left_type not in {"int_literal", "bool"} else expected
            right_type = cls._infer_type(expression.right, types, right_expected)
            if left_type == "int_literal" and right_type not in {"int_literal", "bool"}:
                left_type = right_type
            if right_type == "int_literal" and left_type not in {"int_literal", "bool"}:
                right_type = left_type
            if expression.operator in {"&&", "||", "=>"}:
                if left_type != "bool" or right_type != "bool":
                    raise ProofError(f"operator {expression.operator} requires boolean operands")
                return "bool"
            if expression.operator in {"==", "!=", "<", "<=", ">", ">="}:
                if "bool" in {left_type, right_type} and left_type != right_type:
                    raise ProofError("boolean and integer comparison operands are incompatible")
                if left_type != right_type and "int_literal" not in {left_type, right_type}:
                    raise ProofError("comparison operands have incompatible types")
                if (left_type == "bool" or right_type == "bool") and expression.operator not in {"==", "!="}:
                    raise ProofError("boolean values support only equality comparisons")
                return "bool"
            if left_type == "bool" or right_type == "bool":
                raise ProofError(f"operator {expression.operator} requires integer operands")
            if left_type != right_type and "int_literal" not in {left_type, right_type}:
                raise ProofError("arithmetic operands have incompatible integer types")
            if left_type == "int_literal":
                return "int" if right_type == "int_literal" else right_type
            return left_type
        raise ProofError(f"unsupported expression node: {type(expression).__name__}")

    def _translate(
        self,
        expression: Expr,
        context: _Context,
        expected: str | None = None,
    ) -> tuple[Any, str]:
        z3 = context.z3
        inferred = self._infer_type(expression, context.current_types, expected)

        if isinstance(expression, Integer):
            return z3.IntVal(expression.value), inferred
        if isinstance(expression, Boolean):
            return z3.BoolVal(expression.value), "bool"
        if isinstance(expression, Name):
            try:
                return context.current_values[expression.value], context.current_types[expression.value]
            except KeyError as exc:
                raise ProofError(f"unknown identifier {expression.value!r}") from exc
        if isinstance(expression, Old):
            name = expression.value.value
            try:
                return context.original_values[name], context.original_types[name]
            except KeyError as exc:
                raise ProofError(f"old() may only reference an input parameter: {name!r}") from exc
        if isinstance(expression, Unary):
            operand, _ = self._translate(expression.operand, context, expected)
            if expression.operator == "!":
                return z3.Not(operand), "bool"
            result = -operand
            range_formula = self._range_formula(z3, result, inferred)
            if range_formula is not None:
                context.obligations.append(_PendingObligation(
                    f"arithmetic range at {expression.span.line}:{expression.span.column}",
                    range_formula,
                ))
            return result, inferred
        if isinstance(expression, Binary):
            left, left_type = self._translate(expression.left, context, expected)
            right_expected = left_type if left_type not in {"int_literal", "bool"} else expected
            right, _ = self._translate(expression.right, context, right_expected)

            op = expression.operator
            if op == "+": result = left + right
            elif op == "-": result = left - right
            elif op == "*": result = left * right
            elif op == "/":
                context.obligations.append(_PendingObligation(
                    f"non-zero divisor at {expression.span.line}:{expression.span.column}",
                    right != 0,
                ))
                result = left / right
            elif op == "%":
                context.obligations.append(_PendingObligation(
                    f"non-zero divisor at {expression.span.line}:{expression.span.column}",
                    right != 0,
                ))
                result = left % right
            elif op == "==": return left == right, "bool"
            elif op == "!=": return left != right, "bool"
            elif op == "<": return left < right, "bool"
            elif op == "<=": return left <= right, "bool"
            elif op == ">": return left > right, "bool"
            elif op == ">=": return left >= right, "bool"
            elif op == "&&": return z3.And(left, right), "bool"
            elif op == "||": return z3.Or(left, right), "bool"
            elif op == "=>": return z3.Implies(left, right), "bool"
            else: raise ProofError(f"unsupported operator {op!r}")

            result_type = self._infer_type(expression, context.current_types, expected)
            range_formula = self._range_formula(z3, result, result_type)
            if range_formula is not None:
                context.obligations.append(_PendingObligation(
                    f"arithmetic range at {expression.span.line}:{expression.span.column}",
                    range_formula,
                ))
            return result, result_type

        raise ProofError(f"unsupported expression node: {type(expression).__name__}")

    @staticmethod
    def _model_values(model: Any, symbols: dict[str, Any]) -> dict[str, str]:
        values: dict[str, str] = {}
        for name, symbol in symbols.items():
            values[name] = str(model.eval(symbol, model_completion=True))
        return values

    def _check(
        self,
        z3: Any,
        assumptions: list[Any],
        goal: Any,
        name: str,
        symbols: dict[str, Any],
    ) -> ObligationResult:
        solver = z3.Solver()
        solver.set(timeout=self.timeout_ms)
        if assumptions:
            solver.add(*assumptions)
        solver.add(z3.Not(goal))
        answer = solver.check()
        if answer == z3.unsat:
            return ObligationResult(name, "PROVEN", "negated obligation is unsatisfiable")
        if answer == z3.sat:
            return ObligationResult(
                name, "REFUTED", "counterexample found",
                self._model_values(solver.model(), symbols),
            )
        return ObligationResult(
            name, "UNKNOWN", solver.reason_unknown() or "solver returned unknown"
        )

    def prove_function(self, function: Function, source: str, file: str = "<memory>") -> FunctionProof:
        source_hash = hashlib.sha256(source.encode("utf-8")).hexdigest()
        try:
            z3 = self._load_solver()
        except ProofError as exc:
            return FunctionProof(function.name, "UNKNOWN", (), source_hash,
                                 "z3", "unavailable", COMPILER_VERSION,
                                 self.target_bits, self.timeout_ms, str(exc))

        if function.effect is not None:
            return FunctionProof(function.name, "UNKNOWN", (), source_hash,
                                 "z3", z3.get_version_string(), COMPILER_VERSION,
                                 self.target_bits, self.timeout_ms,
                                 f"effectful function ({function.effect}) is outside the initial pure proof slice")

        context: _Context | None = None
        try:
            assumptions: list[Any] = []
            values: dict[str, Any] = {}
            types: dict[str, str] = {}
            original_values: dict[str, Any] = {}
            original_types: dict[str, str] = {}
            symbols: dict[str, Any] = {}
            context = _Context(
                z3=z3, assumptions=assumptions,
                current_values=values, original_values=original_values,
                current_types=types, original_types=original_types,
                obligations=[], timeout_ms=self.timeout_ms,
            )

            for parameter in function.parameters:
                if parameter.type_name not in _INTEGER_TYPES and parameter.type_name not in _BOOL_TYPES:
                    raise ProofError(f"unsupported parameter type {parameter.type_name!r}")
                symbol = self._symbol(z3, parameter.name, parameter.type_name)
                values[parameter.name] = symbol
                original_values[parameter.name] = symbol
                types[parameter.name] = parameter.type_name
                original_types[parameter.name] = parameter.type_name
                symbols[parameter.name] = symbol
                bound = self._range_formula(z3, symbol, parameter.type_name)
                if bound is not None:
                    assumptions.append(bound)

            for requirement in function.requires:
                if self._infer_type(requirement, types) != "bool":
                    raise ProofError("requires clause must have type bool")
                pending_start = len(context.obligations)
                formula, _ = self._translate(requirement, context)
                for pending in context.obligations[pending_start:]:
                    result = self._check(z3, assumptions, pending.formula, pending.name, symbols)
                    context.results.append(result)
                    if result.status != "PROVEN":
                        return self._finish(function, source_hash, z3, context.results,
                                            "precondition contains an unproven or unsafe expression")
                assumptions.append(formula)

            consistency = z3.Solver()
            consistency.set(timeout=self.timeout_ms)
            consistency.add(*assumptions)
            consistency_result = consistency.check()
            if consistency_result == z3.unsat:
                result = ObligationResult("requires consistency", "REFUTED",
                                          "preconditions are contradictory")
                context.results.append(result)
                return self._finish(function, source_hash, z3, context.results,
                                    "contradictory preconditions")
            if consistency_result == z3.unknown:
                result = ObligationResult("requires consistency", "UNKNOWN",
                                          consistency.reason_unknown() or "solver returned unknown")
                context.results.append(result)
                return self._finish(function, source_hash, z3, context.results,
                                    "precondition consistency is unproven")

            return_expression: Expr | None = None
            for statement in function.statements:
                if isinstance(statement, Let):
                    if statement.name in values:
                        raise ProofError(f"duplicate local binding {statement.name!r}")
                    if statement.type_name not in _INTEGER_TYPES and statement.type_name not in _BOOL_TYPES:
                        raise ProofError(f"unsupported local type {statement.type_name!r}")
                    expression_type = self._infer_type(statement.expression, types, statement.type_name)
                    if expression_type not in {statement.type_name, "int_literal"}:
                        raise ProofError(
                            f"local {statement.name!r} expects {statement.type_name}, got {expression_type}"
                        )
                    pending_start = len(context.obligations)
                    value, _ = self._translate(statement.expression, context, statement.type_name)
                    for pending in context.obligations[pending_start:]:
                        result = self._check(z3, assumptions, pending.formula, pending.name, symbols)
                        context.results.append(result)
                        if result.status != "PROVEN":
                            return self._finish(function, source_hash, z3, context.results,
                                                "local initializer has an unproven safety condition")
                    bound = self._range_formula(z3, value, statement.type_name)
                    if bound is not None:
                        result = self._check(z3, assumptions, bound,
                                             f"initializer range for {statement.name}", symbols)
                        context.results.append(result)
                        if result.status != "PROVEN":
                            return self._finish(function, source_hash, z3, context.results,
                                                "local initializer is not proven to fit its declared type")
                    values[statement.name] = value
                    types[statement.name] = statement.type_name
                    symbols[statement.name] = value

                elif isinstance(statement, Assert):
                    if self._infer_type(statement.expression, types) != "bool":
                        raise ProofError("assert expression must have type bool")
                    pending_start = len(context.obligations)
                    formula, _ = self._translate(statement.expression, context)
                    for pending in context.obligations[pending_start:]:
                        result = self._check(z3, assumptions, pending.formula, pending.name, symbols)
                        context.results.append(result)
                        if result.status != "PROVEN":
                            return self._finish(function, source_hash, z3, context.results,
                                                "assertion expression is unsafe")
                    result = self._check(z3, assumptions, formula,
                                         f"assert at {statement.span.line}:{statement.span.column}", symbols)
                    context.results.append(result)
                    if result.status != "PROVEN":
                        return self._finish(function, source_hash, z3, context.results,
                                            "assertion could not be proven")
                    assumptions.append(formula)

                elif isinstance(statement, Return):
                    return_expression = statement.expression

            if return_expression is None:
                raise ProofError("function has no return expression")

            return_type = self._infer_type(return_expression, types, function.return_type)
            if return_type not in {function.return_type, "int_literal"}:
                raise ProofError(
                    f"return type mismatch: expected {function.return_type}, got {return_type}"
                )

            pending_start = len(context.obligations)
            return_value, _ = self._translate(return_expression, context, function.return_type)
            for pending in context.obligations[pending_start:]:
                result = self._check(z3, assumptions, pending.formula, pending.name, symbols)
                context.results.append(result)
                if result.status != "PROVEN":
                    return self._finish(function, source_hash, z3, context.results,
                                        "return expression has an unproven safety condition")

            return_bound = self._range_formula(z3, return_value, function.return_type)
            if return_bound is not None:
                result = self._check(z3, assumptions, return_bound, "return value range", symbols)
                context.results.append(result)
                if result.status != "PROVEN":
                    return self._finish(function, source_hash, z3, context.results,
                                        "return value may violate its declared type")

            values["result"] = return_value
            types["result"] = function.return_type
            for index, postcondition in enumerate(function.ensures, start=1):
                if self._infer_type(postcondition, types) != "bool":
                    raise ProofError("ensures clause must have type bool")
                pending_start = len(context.obligations)
                formula, _ = self._translate(postcondition, context)
                for pending in context.obligations[pending_start:]:
                    result = self._check(z3, assumptions, pending.formula, pending.name, symbols)
                    context.results.append(result)
                    if result.status != "PROVEN":
                        return self._finish(function, source_hash, z3, context.results,
                                            "postcondition expression has an unproven safety condition")
                result = self._check(z3, assumptions, formula, f"ensures[{index}]", symbols)
                context.results.append(result)
                if result.status != "PROVEN":
                    return self._finish(function, source_hash, z3, context.results,
                                        "postcondition is not proven")

            return self._finish(function, source_hash, z3, context.results,
                                "all generated proof obligations are discharged")

        except ProofError as exc:
            results = context.results if context is not None else []
            return FunctionProof(function.name, "UNKNOWN", tuple(results), source_hash,
                                 "z3", z3.get_version_string(), COMPILER_VERSION,
                                 self.target_bits, self.timeout_ms, str(exc))
        except z3.Z3Exception as exc:
            results = context.results if context is not None else []
            return FunctionProof(function.name, "UNKNOWN", tuple(results), source_hash,
                                 "z3", z3.get_version_string(), COMPILER_VERSION,
                                 self.target_bits, self.timeout_ms,
                                 f"SMT translation/solver error: {exc}")

    def _finish(
        self,
        function: Function,
        source_hash: str,
        z3: Any,
        obligations: list[ObligationResult],
        message: str,
    ) -> FunctionProof:
        status = "PROVEN" if obligations and all(
            item.status == "PROVEN" for item in obligations
        ) else ("UNKNOWN" if any(item.status == "UNKNOWN" for item in obligations) else "REFUTED")
        return FunctionProof(
            function.name, status, tuple(obligations), source_hash,
            "z3", z3.get_version_string(), COMPILER_VERSION,
            self.target_bits, self.timeout_ms, message,
        )
