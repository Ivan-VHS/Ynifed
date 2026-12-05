"""Predictive parser for Ynifed-Core's initial pure-contract subset."""

from __future__ import annotations

from .ast import (
    Assert, Binary, Boolean, Expr, Function, Integer, Let, Module, Name, Old,
    Parameter, Return, Span, Statement, Token, Unary,
)
from .lexer import Lexer


class ParseError(ValueError):
    pass


_PRECEDENCE = {
    "=>": 1,
    "||": 2,
    "&&": 3,
    "==": 4, "!=": 4, "<": 4, "<=": 4, ">": 4, ">=": 4,
    "+": 5, "-": 5,
    "*": 6, "/": 6, "%": 6,
}


class Parser:
    def __init__(self, tokens: tuple[Token, ...]):
        self.tokens = tokens
        self.position = 0

    @classmethod
    def from_source(cls, source: str, file: str = "<memory>") -> "Parser":
        return cls(Lexer(source, file).tokenize())

    @property
    def current(self) -> Token:
        return self.tokens[self.position]

    def at(self, value: str) -> bool:
        return self.current.value == value

    def take(self) -> Token:
        token = self.current
        if token.kind != "EOF":
            self.position += 1
        return token

    def accept(self, value: str) -> Token | None:
        if self.at(value):
            return self.take()
        return None

    def expect(self, value: str) -> Token:
        if not self.at(value):
            token = self.current
            raise ParseError(
                f"{token.span.file}:{token.span.line}:{token.span.column}: "
                f"expected {value!r}, found {token.value!r}"
            )
        return self.take()

    def expect_identifier(self) -> Token:
        token = self.current
        if token.kind != "IDENT":
            raise ParseError(
                f"{token.span.file}:{token.span.line}:{token.span.column}: expected identifier"
            )
        return self.take()

    def parse(self) -> Module:
        start = self.current.span
        module_name: str | None = None
        functions: list[Function] = []

        if self.accept("module"):
            module_name = self.expect_identifier().value
            self.expect("{")
            while not self.at("}") and self.current.kind != "EOF":
                functions.append(self.parse_function())
            self.expect("}")
        else:
            while self.current.kind != "EOF":
                functions.append(self.parse_function())

        if self.current.kind != "EOF":
            token = self.current
            raise ParseError(
                f"{token.span.file}:{token.span.line}:{token.span.column}: unexpected trailing token"
            )
        if not functions:
            raise ParseError("module must contain at least one function")
        names = [function.name for function in functions]
        if len(names) != len(set(names)):
            raise ParseError("function names must be unique within a module")
        return Module(module_name, tuple(functions), start)

    def parse_function(self) -> Function:
        start = self.expect("fn").span
        name = self.expect_identifier().value
        self.expect("(")
        parameters: list[Parameter] = []
        if not self.at(")"):
            while True:
                param_token = self.expect_identifier()
                self.expect(":")
                type_name = self.expect_identifier().value
                parameters.append(Parameter(param_token.value, type_name, param_token.span))
                if not self.accept(","):
                    break
        self.expect(")")
        self.expect("->")
        return_type = self.expect_identifier().value

        effect: str | None = None
        if self.accept("pure"):
            effect = None
        elif self.accept("effect"):
            effect = self.expect_identifier().value

        requires: list[Expr] = []
        ensures: list[Expr] = []
        while self.at("requires") or self.at("ensures"):
            if self.accept("requires"):
                requires.append(self.parse_expression())
                self.expect(";")
            elif self.accept("ensures"):
                ensures.append(self.parse_expression())
                self.expect(";")

        self.expect("{")
        self.expect("prove")
        self.expect("{")
        statements: list[Statement] = []
        saw_return = False
        while not self.at("}") and self.current.kind != "EOF":
            if saw_return:
                raise ParseError("return must be the final statement in the initial proof subset")
            if self.accept("let"):
                statement_start = self.tokens[self.position - 1].span
                variable = self.expect_identifier().value
                self.expect(":")
                type_name = self.expect_identifier().value
                self.expect("=")
                expression = self.parse_expression()
                self.expect(";")
                statements.append(Let(variable, type_name, expression, statement_start))
            elif self.accept("assert"):
                statement_start = self.tokens[self.position - 1].span
                expression = self.parse_expression()
                self.expect(";")
                statements.append(Assert(expression, statement_start))
            elif self.accept("return"):
                statement_start = self.tokens[self.position - 1].span
                expression = self.parse_expression()
                self.expect(";")
                statements.append(Return(expression, statement_start))
                saw_return = True
            else:
                token = self.current
                raise ParseError(
                    f"{token.span.file}:{token.span.line}:{token.span.column}: "
                    f"statement is not supported in the initial proof subset"
                )
        self.expect("}")
        self.expect("}")
        if not saw_return:
            raise ParseError(f"function {name!r} must return a value in the initial proof subset")
        if not ensures:
            raise ParseError(f"function {name!r} must declare at least one ensures clause")
        if len({item.name for item in parameters}) != len(parameters):
            raise ParseError(f"function {name!r} has duplicate parameter names")

        return Function(
            name=name,
            parameters=tuple(parameters),
            return_type=return_type,
            effect=effect,
            requires=tuple(requires),
            ensures=tuple(ensures),
            statements=tuple(statements),
            span=start,
        )

    def parse_expression(self, minimum_precedence: int = 1) -> Expr:
        token = self.take()

        if token.kind == "INTEGER":
            left: Expr = Integer(token.span, int(token.value))
        elif token.value == "true":
            left = Boolean(token.span, True)
        elif token.value == "false":
            left = Boolean(token.span, False)
        elif token.value == "!":
            left = Unary(token.span, "!", self.parse_expression(7))
        elif token.value == "-":
            left = Unary(token.span, "-", self.parse_expression(7))
        elif token.value == "(":
            left = self.parse_expression()
            self.expect(")")
        elif token.value == "old":
            self.expect("(")
            name_token = self.expect_identifier()
            self.expect(")")
            left = Old(token.span, Name(name_token.span, name_token.value))
        elif token.kind == "IDENT" or token.value == "result":
            left = Name(token.span, token.value)
        else:
            raise ParseError(
                f"{token.span.file}:{token.span.line}:{token.span.column}: "
                f"expected expression, found {token.value!r}"
            )

        while True:
            operator = self.current.value
            precedence = _PRECEDENCE.get(operator, 0)
            if precedence < minimum_precedence:
                break
            op_token = self.take()
            next_minimum = precedence if operator == "=>" else precedence + 1
            right = self.parse_expression(next_minimum)
            left = Binary(op_token.span, operator, left, right)

        return left


def parse_source(source: str, file: str = "<memory>") -> Module:
    return Parser.from_source(source, file).parse()
