import pytest

from sx2python.lexer import Lexer
from sx2python.position import Position
from sx2python.token_stream import Continuation, EndOfInput, InvalidToken, LineBreak
from sx2python.words.symbol import (
    BracketKind,
    CloseBracket,
    OpenBracket,
    Operator,
    OperatorKind,
    Separator,
    SeparatorKind,
)
from sx2python.words.word import Word


@pytest.mark.parametrize(
    ("lines", "expected_tokens"),
    [
        pytest.param(
            ["  item23 + 4, obj.name"],
            [
                (Word, "item23", Position(2, 0), None),
                (Operator, "+", Position(9, 0), OperatorKind.PLUS),
                (Word, "4", Position(11, 0), None),
                (Separator, ",", Position(12, 0), SeparatorKind.COMMA),
                (Word, "obj", Position(14, 0), None),
                (Separator, ".", Position(17, 0), SeparatorKind.DOT),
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
                (Operator, "+", Position(14, 0), OperatorKind.PLUS),
                (Word, "x", Position(15, 0), None),
                (EndOfInput, "", Position(16, 0), None),
            ],
            id="underscores-in-words",
        ),
        pytest.param(
            ["** // <= >= == != && ||"],
            [
                (Operator, "**", Position(0, 0), OperatorKind.EXPONENT),
                (Operator, "//", Position(3, 0), OperatorKind.FLOOR_DIVISION),
                (Operator, "<=", Position(6, 0), OperatorKind.SMALLER_EQUAL),
                (Operator, ">=", Position(9, 0), OperatorKind.GREATER_EQUAL),
                (Operator, "==", Position(12, 0), OperatorKind.EQUAL),
                (Operator, "!=", Position(15, 0), OperatorKind.UNEQUAL),
                (Operator, "&&", Position(18, 0), OperatorKind.AND_STRONG),
                (Operator, "||", Position(21, 0), OperatorKind.OR_STRONG),
                (EndOfInput, "", Position(23, 0), None),
            ],
            id="operators",
        ),
        pytest.param(
            ["and or candy origin"],
            [
                (Word, "and", Position(0, 0), None),
                (Word, "or", Position(4, 0), None),
                (Word, "candy", Position(7, 0), None),
                (Word, "origin", Position(13, 0), None),
                (EndOfInput, "", Position(19, 0), None),
            ],
            id="reserved-word-prefixes",
        ),
        pytest.param(
            ["({[)]},;:."],
            [
                (OpenBracket, "(", Position(0, 0), BracketKind.ROUND_OPEN),
                (OpenBracket, "{", Position(1, 0), BracketKind.CURLY_OPEN),
                (OpenBracket, "[", Position(2, 0), BracketKind.SQUARE_OPEN),
                (CloseBracket, ")", Position(3, 0), BracketKind.ROUND_CLOSE),
                (CloseBracket, "]", Position(4, 0), BracketKind.SQUARE_CLOSE),
                (CloseBracket, "}", Position(5, 0), BracketKind.CURLY_CLOSE),
                (Separator, ",", Position(6, 0), SeparatorKind.COMMA),
                (Separator, ";", Position(7, 0), SeparatorKind.SEMICOLON),
                (Separator, ":", Position(8, 0), SeparatorKind.COLON),
                (Separator, ".", Position(9, 0), SeparatorKind.DOT),
                (EndOfInput, "", Position(10, 0), None),
            ],
            id="symbols",
        ),
        pytest.param(
            ["a + " + "\\", "  b", "", "c"],
            [
                (Word, "a", Position(0, 0), None),
                (Operator, "+", Position(2, 0), OperatorKind.PLUS),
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
        (type(token), token.content, token.position, getattr(token, "kind", None)) for token in stream.tokens
    ]

    assert expected_tokens == actual_tokens
