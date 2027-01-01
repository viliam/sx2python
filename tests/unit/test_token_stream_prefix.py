import pytest

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.lexer import Lexer
from sx2python.position import Position
from sx2python.token_stream import Continuation, LineBreak


def _assert_prefix(method_name, source, expected):
    stream = Lexer().tokenize([source])
    token = stream.peek()
    position = stream.position

    for _ in range(2):
        assert getattr(stream, method_name)() == expected
        assert stream.peek() is token
        assert stream.position == position


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param("23dd", True, id="integer-prefix"),
        pytest.param("name", False, id="variable"),
        pytest.param("", False, id="empty"),
        pytest.param("@", False, id="invalid-token"),
    ],
)
def test_integer_prefix(source, expected):
    _assert_prefix("is_prefix_int", source, expected)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param("name", True, id="variable"),
        pytest.param("name_with_underscores2", True, id="underscored-variable"),
        pytest.param("_leading", True, id="leading-underscore-variable"),
        pytest.param("trailing_", True, id="trailing-underscore-variable"),
        pytest.param("int", False, id="data-type"),
        pytest.param("and", False, id="operator"),
        pytest.param("_", True, id="underscore"),
        pytest.param("@", False, id="invalid-token"),
        pytest.param("23", False, id="integer"),
    ],
)
def test_variable_prefix_and_reserved_words(source, expected):
    _assert_prefix("is_prefix_variable", source, expected)


# @pytest.mark.parametrize(
#     ("source", "expected"),
#     [
#         pytest.param("+", True, id="symbol"),
#         pytest.param("and", True, id="and-word"),
#         pytest.param("or", True, id="or-word"),
#         pytest.param("ad", True, id="incomplete-word"),
#         pytest.param("android", True, id="word-prefix"),
#         pytest.param("!", True, id="incomplete-symbol"),
#         pytest.param("name", False, id="variable"),
#         pytest.param("@", False, id="invalid-token"),
#     ],
# )
# def test_operator_prefix_includes_word_and_incomplete_operator_candidates(source, expected):
#     _assert_prefix("is_prefix_operator", source, expected)


@pytest.mark.parametrize(
    ("method_name", "source", "expected"),
    [
        pytest.param("is_prefix_bracket_open", "(", True, id="round-open"),
        pytest.param("is_prefix_bracket_open", ")", False, id="round-close-not-open"),
        pytest.param("is_prefix_bracket_open", "[", False, id="square-not-round"),
        pytest.param("is_prefix_bracket_closed", ")", True, id="round-close"),
        pytest.param("is_prefix_bracket_closed", "(", False, id="round-open-not-close"),
        pytest.param("is_prefix_square_bracket_open", "[", True, id="square-open"),
        pytest.param("is_prefix_square_bracket_open", "(", False, id="round-not-square-open"),
        pytest.param("is_prefix_square_bracket_closed", "]", True, id="square-close"),
        pytest.param("is_prefix_square_bracket_closed", ")", False, id="round-not-square-close"),
    ],
)
def test_bracket_prefixes(method_name, source, expected):
    _assert_prefix(method_name, source, expected)


@pytest.mark.parametrize(
    ("method_name", "source", "expected"),
    [
        pytest.param("is_prefix_comma", ",", True, id="comma"),
        pytest.param("is_prefix_comma", ";", False, id="semicolon"),
        pytest.param("is_prefix_comma", ".", False, id="dot-not-comma"),
        pytest.param("is_prefix_comma", ":", False, id="colon-not-comma"),
        pytest.param("is_prefix_command_postfix", "(", True, id="command-postfix"),
        pytest.param("is_prefix_command_postfix", "[", False, id="array-not-command-postfix"),
        pytest.param("is_prefix_array_postfix", "[", True, id="array-postfix"),
        pytest.param("is_prefix_array_postfix", "(", False, id="command-not-array-postfix"),
        pytest.param("is_prefix_member_access_postfix", ".", True, id="member-access"),
        pytest.param("is_prefix_member_access_postfix", ",", False, id="comma-not-member-access"),
        pytest.param("is_prefix_member_access_postfix", ":", False, id="colon-not-member-access"),
        pytest.param("is_prefix_member_access_postfix", ";", False, id="semicolon-not-member-access"),
        pytest.param("is_prefix_member_access_postfix", "+", False, id="operator"),
    ],
)
def test_comma_and_postfix_prefixes(method_name, source, expected):
    _assert_prefix(method_name, source, expected)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(".", True, id="dot"),
        pytest.param(")", True, id="round-close"),
        pytest.param("]", True, id="square-close"),
        pytest.param(",", True, id="comma"),
        pytest.param("(", False, id="round-open"),
        pytest.param("[", False, id="square-open"),
        pytest.param("}", False, id="curly-close"),
        pytest.param(";", False, id="semicolon"),
        pytest.param(":", True, id="colon"),
        pytest.param("+", False, id="operator"),
        pytest.param("name", False, id="variable"),
        pytest.param("", False, id="empty"),
    ],
)
def test_expression_delimiter_prefixes(source, expected):
    _assert_prefix("is_prefix_expression_delimiter", source, expected)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(":", True, id="colon"),
        pytest.param(".", False, id="dot"),
        pytest.param(",", False, id="comma"),
        pytest.param(";", False, id="semicolon"),
    ],
)
def test_colon_prefix_is_specific_to_colon_separator(source, expected):
    _assert_prefix("is_prefix_colon", source, expected)


@pytest.mark.parametrize(
    "method_name",
    [
        pytest.param("is_prefix_int", id="integer"),
        pytest.param("is_prefix_variable", id="variable"),
        pytest.param("is_prefix_operator", id="operator"),
        pytest.param("is_prefix_bracket_open", id="bracket-open"),
        pytest.param("is_prefix_bracket_closed", id="bracket-closed"),
        pytest.param("is_prefix_square_bracket_open", id="square-bracket-open"),
        pytest.param("is_prefix_square_bracket_closed", id="square-bracket-closed"),
        pytest.param("is_prefix_comma", id="comma"),
        pytest.param("is_prefix_command_postfix", id="command-postfix"),
        pytest.param("is_prefix_array_postfix", id="array-postfix"),
        pytest.param("is_prefix_member_access_postfix", id="member-access-postfix"),
        pytest.param("is_prefix_expression_delimiter", id="expression-delimiter"),
        pytest.param("is_prefix_colon", id="colon"),
    ],
)
def test_eof_returns_false_for_all_prefix_predicates(method_name):
    stream = Lexer().tokenize([])

    assert not getattr(stream, method_name)()
    assert stream.position == Position(0, 0)


def test_non_expression_prefixes_skip_line_breaks_without_consuming():
    stream = Lexer().tokenize(["(", "[", "."])
    stream.consume()
    first_line_break = stream.peek()
    position = stream.position

    assert stream.is_prefix_array_postfix()
    assert stream.peek() is first_line_break
    assert stream.position == position
    assert isinstance(stream.peek(), LineBreak)

    stream.consume_non_expression()
    second_line_break = stream.peek()
    position = stream.position
    assert stream.is_prefix_member_access_postfix()
    assert stream.peek() is second_line_break
    assert stream.position == position


def test_expression_prefixes_preserve_explicit_continuation_state():
    stream = Lexer().tokenize(["1 + \\", "2"])
    stream.consume()
    stream.consume()
    first_token = stream.peek()
    position = stream.position

    assert stream.is_prefix_int()
    assert stream.peek() is first_token
    assert isinstance(stream.peek(), Continuation)
    assert stream.position == position
    assert stream.peek_in_expression().content == "2"


def test_forbidden_line_break_exception_preserves_stream_and_bracket_state():
    stream = Lexer().tokenize(["1 +", "2"])
    stream.consume()
    stream.consume()
    first_token = stream.peek()
    position = stream.position

    with pytest.raises(SxError) as context:
        stream.is_prefix_int()

    assert context.value.typ == SxErrorType.EXPECTED_TOKEN
    assert stream.peek() is first_token
    assert isinstance(stream.peek(), LineBreak)
    assert stream.position == position

    with pytest.raises(SxError):
        stream.peek_in_expression()

    stream.increase_open_brackets()
    assert stream.is_prefix_int()
    assert stream.peek() is first_token
    assert stream.position == position
