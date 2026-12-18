"""Immutable syntax tree nodes for the Ynifed-Core proof slice."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Span:
    file: str
    line: int
    column: int
    end_line: int
    end_column: int
    offset: int


@dataclass(frozen=True, slots=True)
class Token:
    kind: str
    value: str
    span: Span


@dataclass(frozen=True, slots=True)
class Expr:
    span: Span


@dataclass(frozen=True, slots=True)
class Integer(Expr):
    value: int


@dataclass(frozen=True, slots=True)
class Boolean(Expr):
    value: bool


@dataclass(frozen=True, slots=True)
class Name(Expr):
    value: str


@dataclass(frozen=True, slots=True)
class Old(Expr):
    value: Name


@dataclass(frozen=True, slots=True)
class Unary(Expr):
    operator: str
    operand: Expr


@dataclass(frozen=True, slots=True)
class Binary(Expr):
    operator: str
    left: Expr
    right: Expr


@dataclass(frozen=True, slots=True)
class Parameter:
    name: str
    type_name: str
    span: Span


@dataclass(frozen=True, slots=True)
class Let:
    name: str
    type_name: str
    expression: Expr
    span: Span


@dataclass(frozen=True, slots=True)
class Assert:
    expression: Expr
    span: Span


@dataclass(frozen=True, slots=True)
class Return:
    expression: Expr
    span: Span


Statement = Let | Assert | Return


@dataclass(frozen=True, slots=True)
class Function:
    name: str
    parameters: tuple[Parameter, ...]
    return_type: str
    effect: str | None
    requires: tuple[Expr, ...]
    ensures: tuple[Expr, ...]
    statements: tuple[Statement, ...]
    span: Span


@dataclass(frozen=True, slots=True)
class Module:
    name: str | None
    functions: tuple[Function, ...]
    span: Span
