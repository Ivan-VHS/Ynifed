"""Single-pass lexer for the initial Ynifed-Core grammar subset."""

from __future__ import annotations

from dataclasses import dataclass

from .ast import Span, Token


class LexError(ValueError):
    def __init__(self, message: str, span: Span):
        super().__init__(f"{span.file}:{span.line}:{span.column}: {message}")
        self.span = span


_MULTI = ("->>", "::", "~>", "->", "==", "!=", "<=", ">=", "&&", "||", "=>", "..")
_SINGLE = set("{}[]();,:.+-*/%<>=!&*@")
_KEYWORDS = {
    "module", "import", "type", "where", "invariant", "pact",
    "fn", "requires", "ensures", "pure", "effect", "prove",
    "let", "assert", "return", "old", "true", "false",
    "if", "else", "while", "for", "in", "loop", "state",
    "struct", "enum", "match", "foreign", "as", "impl", "result",
}


@dataclass(slots=True)
class Lexer:
    source: str
    file: str = "<memory>"

    def tokenize(self) -> tuple[Token, ...]:
        tokens: list[Token] = []
        index = 0
        line = 1
        column = 1
        length = len(self.source)

        def advance(text: str) -> None:
            nonlocal line, column
            count = text.count("\n")
            if count:
                line += count
                column = len(text.rsplit("\n", 1)[-1]) + 1
            else:
                column += len(text)

        while index < length:
            char = self.source[index]

            if char.isspace():
                advance(char)
                index += 1
                continue

            if self.source.startswith("//", index):
                end = self.source.find("\n", index)
                if end < 0:
                    break
                skipped = self.source[index:end]
                advance(skipped)
                index = end
                continue

            start_index, start_line, start_column = index, line, column

            matched = next((op for op in _MULTI if self.source.startswith(op, index)), None)
            if matched is not None:
                index += len(matched)
                advance(matched)
                tokens.append(Token(
                    "SYMBOL", matched,
                    Span(self.file, start_line, start_column, line, column, start_index),
                ))
                continue

            if char.isalpha() or char == "_":
                index += 1
                while index < length and (self.source[index].isalnum() or self.source[index] == "_"):
                    index += 1
                value = self.source[start_index:index]
                advance(value)
                kind = "KEYWORD" if value in _KEYWORDS else "IDENT"
                tokens.append(Token(kind, value, Span(
                    self.file, start_line, start_column, line, column, start_index
                )))
                continue

            if char.isdigit():
                index += 1
                if self.source.startswith(("0x", "0X"), start_index):
                    index = start_index + 2
                    while index < length and self.source[index] in "0123456789abcdefABCDEF":
                        index += 1
                    digits = self.source[start_index + 2:index]
                    if not digits:
                        raise LexError("hexadecimal integer requires at least one digit",
                                       Span(self.file, start_line, start_column, line, column, start_index))
                    value = str(int(digits, 16))
                else:
                    while index < length and self.source[index].isdigit():
                        index += 1
                    value = self.source[start_index:index]
                consumed = self.source[start_index:index]
                advance(consumed)
                tokens.append(Token("INTEGER", value, Span(
                    self.file, start_line, start_column, line, column, start_index
                )))
                continue

            if char in _SINGLE:
                index += 1
                advance(char)
                tokens.append(Token("SYMBOL", char, Span(
                    self.file, start_line, start_column, line, column, start_index
                )))
                continue

            raise LexError(
                f"unexpected character {char!r}",
                Span(self.file, start_line, start_column, start_line, start_column + 1, start_index),
            )

        eof = Span(self.file, line, column, line, column, length)
        tokens.append(Token("EOF", "", eof))
        return tuple(tokens)
