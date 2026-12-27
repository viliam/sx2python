import pytest

from sx2python.lexer import Lexer
from sx2python.position import Position
from sx2python.token_stream import Continuation, EndOfInput, InvalidToken, LineBreak
from sx2python.words.symbols import Symbol, SymbolKind
from sx2python.words.word import Word


@pytest.mark.parametrize(
    ("lines", "expected_tokens"),
    [
        pytest.param(
            ["  item23 + 4, obj.name"],
            [
                (Word, "item23", Position(2, 0), None),
                (Symbol, "+", Position(9, 0), SymbolKind.PLUS),
                (Word, "4", Position(11, 0), None),
                (Symbol, ",", Position(12, 0), SymbolKind.COMMA),
                (Word, "obj", Position(14, 0), None),
                (Symbol, ".", Position(17, 0), SymbolKind.DOT),
                (Word, "name", Position(18, 0), None),
                (EndOfInput, "", Position(22, 0), None),
            ],
            id="words-operators-and-member-access",
        ),
        pytest.param(
            ["23dd name2"],
            [
                (Word, "23dd", Position(0, 0), None),
                (Word, "name2", Position(5, 0), None),
                (EndOfInput, "", Position(10, 0), None),
            ],
            id="numeric-and-alphabetic-words",
        ),
        pytest.param(
            ["_a m_n z_ q__2+x"],
            [
                (Word, "_a", Position(0, 0), None),
                (Word, "m_n", Position(3, 0), None),
                (Word, "z_", Position(7, 0), None),
                (Word, "q__2", Position(10, 0), None),
                (Symbol, "+", Position(14, 0), SymbolKind.PLUS),
                (Word, "x", Position(15, 0), None),
                (EndOfInput, "", Position(16, 0), None),
            ],
            id="underscores-in-words",
        ),
        pytest.param(
            ["** // <= >= == != && ||"],
            [
                (Symbol, "**", Position(0, 0), SymbolKind.EXPONENT),
                (Symbol, "//", Position(3, 0), SymbolKind.FLOOR_DIVISION),
                (Symbol, "<=", Position(6, 0), SymbolKind.SMALLER_EQUAL),
                (Symbol, ">=", Position(9, 0), SymbolKind.GREATER_EQUAL),
                (Symbol, "==", Position(12, 0), SymbolKind.EQUAL),
                (Symbol, "!=", Position(15, 0), SymbolKind.UNEQUAL),
                (Symbol, "&&", Position(18, 0), SymbolKind.AND_STRONG),
                (Symbol, "||", Position(21, 0), SymbolKind.OR_STRONG),
                (EndOfInput, "", Position(23, 0), None),
            ],
            id="operators",
        ),
        pytest.param(
            ["**= //= <<= >>="],
            [
                (Symbol, "**=", Position(0, 0), SymbolKind.POW_ASSIGN),
                (Symbol, "//=", Position(4, 0), SymbolKind.FLOORDIV_ASSIGN),
                (Symbol, "<<=", Position(8, 0), SymbolKind.SHL_ASSIGN),
                (Symbol, ">>=", Position(12, 0), SymbolKind.SHR_ASSIGN),
                (EndOfInput, "", Position(15, 0), None),
            ],
            id="longest-assignment-symbols",
        ),
        pytest.param(
            ["and or candy origin"],
            [
                (Symbol, "and", Position(0, 0),  SymbolKind.AND),
                (Symbol, "or", Position(4, 0), SymbolKind.OR),
                (Word, "candy", Position(7, 0), None),
                (Word, "origin", Position(13, 0), None),
                (EndOfInput, "", Position(19, 0), None),
            ],
            id="reserved-word-prefixes",
        ),
        pytest.param(
            ["({[)]},;:."],
            [
                (Symbol, "(", Position(0, 0), SymbolKind.ROUND_OPEN),
                (Symbol, "{", Position(1, 0), SymbolKind.CURLY_OPEN),
                (Symbol, "[", Position(2, 0), SymbolKind.SQUARE_OPEN),
                (Symbol, ")", Position(3, 0), SymbolKind.ROUND_CLOSE),
                (Symbol, "]", Position(4, 0), SymbolKind.SQUARE_CLOSE),
                (Symbol, "}", Position(5, 0), SymbolKind.CURLY_CLOSE),
                (Symbol, ",", Position(6, 0), SymbolKind.COMMA),
                (Symbol, ";", Position(7, 0), SymbolKind.SEMICOLON),
                (Symbol, ":", Position(8, 0), SymbolKind.COLON),
                (Symbol, ".", Position(9, 0), SymbolKind.DOT),
                (EndOfInput, "", Position(10, 0), None),
            ],
            id="symbols",
        ),
        pytest.param(
            ["a + " + "\\", "  b", "", "c"],
            [
                (Word, "a", Position(0, 0), None),
                (Symbol, "+", Position(2, 0), SymbolKind.PLUS),
                (Continuation, "\\", Position(4, 0), None),
                (LineBreak, "\n", Position(5, 0), None),
                (Word, "b", Position(2, 1), None),
                (LineBreak, "\n", Position(3, 1), None),
                (LineBreak, "\n", Position(0, 2), None),
                (Word, "c", Position(0, 3), None),
                (EndOfInput, "", Position(1, 3), None),
            ],
            id="continuation-and-line-breaks",
        ),
        pytest.param(
            ["name @ value"],
            [
                (Word, "name", Position(0, 0), None),
                (InvalidToken, "@", Position(5, 0), None),
                (Word, "value", Position(7, 0), None),
                (EndOfInput, "", Position(12, 0), None),
            ],
            id="invalid-token",
        ),
        pytest.param(
            [],
            [(EndOfInput, "", Position(0, 0), None)],
            id="empty-input",
        ),
        pytest.param(
            [" first ", "last"],
            [
                (Word, "first", Position(1, 0), None),
                (LineBreak, "\n", Position(7, 0), None),
                (Word, "last", Position(0, 1), None),
                (EndOfInput, "", Position(4, 1), None),
            ],
            id="line-break",
        ),
    ],
)
def test_tokenizes_expected_tokens_and_positions(lines, expected_tokens):
    stream = Lexer().tokenize(lines)
    actual_tokens = [
        (type(token), token.content, token.position, getattr(token, "symbol_kind", None)) for token in stream.tokens
    ]

    assert expected_tokens == actual_tokens
