import pytest

from sx2python.common import SxError
from sx2python.enums import ReservedWordGroupEnum, SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.reserved_word_parser import ReservedWordAbstractParser
from sx2python.parsers.symbols_parsers import (
    BracketParser,
    DotParser,
    OperatorExpressionParser, ColonParser,
)
from sx2python.position import Position
from sx2python.words.symbol import Bracket, Operator, OperatorKind, Separator, SeparatorKind
from sx2python.words.word import Word


class DataTypeParser(ReservedWordAbstractParser[Word]):
    @property
    def reserved_word(self) -> ReservedWordGroupEnum:
        return ReservedWordGroupEnum.DATA_TYPE

    @property
    def sx_error_type(self) -> SxErrorType:
        return SxErrorType.EXPECTED_DATA_TYPE


def test_bracket_parser_returns_lexer_symbol():
    tokens = Lexer().tokenize(["("])
    bracket = tokens.peek()

    result = BracketParser().read(tokens)

    assert isinstance(result, Bracket)
    assert result is bracket
    assert tokens.position == Position(1, 0)


def test_bracket_parser_reports_wrong_token_without_source_context():
    tokens = Lexer().tokenize(["+"])

    with pytest.raises(SxError) as context:
        BracketParser().read(tokens)

    assert context.value.typ == SxErrorType.EXPECTED_BRACKET
    assert context.value.position == Position(0, 0)
    assert context.value.source_line is None
    assert tokens.position == Position(0, 0)


@pytest.mark.parametrize(
    ("source", "parser", "kind"),
    [
        pytest.param(".", DotParser, SeparatorKind.DOT, id="dot"),
        pytest.param(":", ColonParser, SeparatorKind.COLON, id="colon"),
    ],
)
def test_separator_parser_reads_its_specific_separator(source, parser, kind):
    tokens = Lexer().tokenize([source])

    result = parser().read(tokens)

    assert isinstance(result, Separator)
    assert result.kind == kind
    assert tokens.position == Position(1, 0)


@pytest.mark.parametrize(
    ("source", "parser"),
    [
        pytest.param(":", DotParser, id="dot-parser-rejects-colon"),
        pytest.param(".", ColonParser, id="colon-parser-rejects-dot"),
    ],
)
def test_separator_parser_rejects_other_separator_without_consuming(source, parser):
    tokens = Lexer().tokenize([source])

    with pytest.raises(SxError) as context:
        parser().read(tokens)

    assert context.value.typ == SxErrorType.EXPECTED_TOKEN
    assert tokens.position == Position(0, 0)


def test_operator_parser_converts_word_operators_in_operator_context():
    tokens = Lexer().tokenize(["and"])

    operator = OperatorExpressionParser().read(tokens)

    assert isinstance(operator, Operator)
    assert operator.kind == OperatorKind.AND
    assert tokens.position == Position(3, 0)


def test_operator_parser_reads_word_operator_after_explicit_continuation():
    tokens = Lexer().tokenize(["1 + \\", "and"])
    tokens.consume()
    tokens.consume()

    operator = OperatorExpressionParser().read(tokens)

    assert operator.kind == OperatorKind.AND
    assert tokens.position == Position(3, 1)


def test_operator_parser_rejects_non_operator_word():
    tokens = Lexer().tokenize(["andrew"])

    with pytest.raises(SxError) as context:
        OperatorExpressionParser().read(tokens)

    assert context.value.typ == SxErrorType.EXPECTED_OPERATOR


def test_reserved_word_parser_validates_word_and_preserves_token():
    tokens = Lexer().tokenize(["int"])
    word = tokens.peek()

    result = DataTypeParser().read(tokens)

    assert result is word
    assert tokens.position == Position(3, 0)


def test_reserved_word_parser_reports_mismatch_at_word_end():
    tokens = Lexer().tokenize(["integer"])

    with pytest.raises(SxError) as context:
        DataTypeParser().read(tokens)

    assert context.value.typ == SxErrorType.EXPECTED_DATA_TYPE
    assert tokens.position == Position(7, 0)
