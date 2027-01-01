import pytest

from sx2python.common import SxError
from sx2python.enums import ExpType, SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.expression_parsers import ExpressionParser, IntegerParser, SimpleExpressionParser
from sx2python.position import Position


def test_read_invalid_integer_raises_error():
    tokens = Lexer().tokenize(["abc"])  # not an integer

    with pytest.raises(SxError) as context:
        IntegerParser().read(tokens)

    assert context.value.typ == SxErrorType.EXPECTED_INT


@pytest.mark.parametrize(
    ("word", "expected_type"),
    [
        pytest.param("23", ExpType.INT, id="integer"),
        pytest.param("ahoj", ExpType.UNKNOWN, id="variable"),
    ],
)
def test_read_simple_expression(word, expected_type):
    tokens = Lexer().tokenize([word])
    SimpleExpressionParser().read(tokens)


@pytest.mark.parametrize(
    "word",
    [
        pytest.param("android", id="and-prefix"),
        pytest.param("origin", id="or-prefix"),
        pytest.param("candy", id="and-suffix"),
    ],
)
def test_read_similar_operator_prefix_as_variable(word):
    result = ExpressionParser().read(Lexer().tokenize([word]))
    assert result.content == word


def test_incomplete_operator_prefix_is_validated_by_operator_parser():
    with pytest.raises(SxError) as context:
        ExpressionParser().read(Lexer().tokenize(["1 ! 2"]))

    assert context.value.typ == SxErrorType.INVALID_END_OF_EXPRESSION
    assert context.value.position == Position(2, 0)


def test_read_binary_expression_preserves_right_associative_tree():
    result = ExpressionParser().read(Lexer().tokenize(["1+2*3"]))

    assert result.content == "1+2*3"
    assert result.v1.content == "1"
    assert result.v2.content == "2*3"


def test_read_command():
    tokens = Lexer().tokenize(["func(1, 2)"])
    result = ExpressionParser().read(tokens)
    assert result.content == "func(1,2)"


def test_read_member_access():
    tokens = Lexer().tokenize(["obj.name"])
    result = ExpressionParser().read(tokens)
    assert result.content == "obj.name"


def test_read_chained_member_access():
    tokens = Lexer().tokenize(["a.b.c"])
    result = ExpressionParser().read(tokens)
    assert result.content == "a.b.c"


@pytest.mark.parametrize("word", ["nejaka_variable", "_leading", "trailing_", "many__underscores2"])
def test_read_variable_with_underscores(word):
    result = ExpressionParser().read(Lexer().tokenize([word]))

    assert result.content == word


def test_read_underscore_variable_adjacent_to_operator():
    result = ExpressionParser().read(Lexer().tokenize(["nejaka_variable+_other"]))

    assert result.content == "nejaka_variable+_other"


def test_read_member_access_with_command():
    tokens = Lexer().tokenize(["obj.method(1)"])
    result = ExpressionParser().read(tokens)
    assert result.content == "obj.method(1)"


def test_expression_error_includes_source_position():
    tokens = Lexer().tokenize(["23+@"])

    with pytest.raises(SxError) as context:
        ExpressionParser().read(tokens)

    assert context.value.typ == SxErrorType.UNEXPECTED_PREFIX
    assert context.value.position == Position(3, 0)
    assert context.value.source_line is None
    assert "column = 3" in str(context.value)
