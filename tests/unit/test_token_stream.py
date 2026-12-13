import pytest

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.lexer import Lexer
from sx2python.position import Position
from sx2python.token_stream import EndOfInput, LineBreak
from sx2python.words.symbol import Operator
from sx2python.words.word import Word


def test_peek_is_non_destructive_and_consume_advances():
    stream = Lexer().tokenize(["a + b"])

    first = stream.peek()
    assert first is stream.peek()
    assert stream.position == Position(0, 0)
    assert isinstance(stream.consume(), Word)
    assert stream.position == Position(1, 0)
    assert isinstance(stream.peek(), Operator)
    assert isinstance(stream.consume(), Operator)
    assert stream.position == Position(3, 0)
    assert stream.consume().content == "b"
    assert isinstance(stream.peek(), EndOfInput)


def test_consume_line_break_moves_to_next_source_line():
    stream = Lexer().tokenize(["a", "b"])
    stream.consume()

    assert isinstance(stream.peek(), LineBreak)
    assert stream.peek().position == Position(1, 0)
    stream.consume()
    assert stream.position == Position(0, 1)
    assert stream.peek().content == "b"


def test_non_expression_peek_skips_line_breaks_without_consuming():
    stream = Lexer().tokenize(["a", "", "  b"])
    stream.consume()

    token = stream.peek_non_expression()
    assert token.content == "b"
    assert isinstance(stream.peek(), LineBreak)
    assert stream.position == Position(1, 0)
    assert not stream.is_end_of_file()


def test_expression_peek_skips_newline_inside_brackets_without_consuming():
    stream = Lexer().tokenize(["(1 +", " 2)"])
    stream.consume()
    stream.increase_open_brackets()
    stream.consume()
    stream.consume()

    token = stream.peek_in_expression()
    assert token.content == "2"
    assert isinstance(stream.peek(), LineBreak)
    assert stream.position == Position(4, 0)

    assert stream.consume_in_expression().content == "2"
    assert stream.position == Position(2, 1)


def test_expression_peek_skips_explicit_continuation_outside_brackets():
    stream = Lexer().tokenize(["1 + \\", "2"])
    stream.consume()
    stream.consume()

    assert stream.peek_in_expression().content == "2"
    assert stream.peek().content == "\\"
    assert stream.consume_in_expression().content == "2"
    assert stream.position == Position(1, 1)


def test_expression_peek_rejects_uncontinued_newline_outside_brackets():
    stream = Lexer().tokenize(["1 +", "2"])
    stream.consume()
    stream.consume()

    with pytest.raises(SxError) as context:
        stream.peek_in_expression()

    assert context.value.typ == SxErrorType.EXPECTED_TOKEN
    assert context.value.position == Position(3, 0)
    assert context.value.source_line is None
    assert stream.position == Position(3, 0)


def test_consume_non_expression_raises_at_eof_after_skipping_line_break():
    stream = Lexer().tokenize(["a", ""])
    stream.consume()
    assert isinstance(stream.peek(), LineBreak)

    with pytest.raises(SxError) as context:
        stream.consume_non_expression()

    assert context.value.typ == SxErrorType.END_OF_FILE
    assert context.value.position == Position(0, 1)
    assert isinstance(stream.peek(), EndOfInput)
    assert stream.position == Position(0, 1)


def test_consume_in_expression_raises_at_eof_after_continuation():
    stream = Lexer().tokenize(["1 + \\", ""])
    stream.consume()
    stream.consume()

    with pytest.raises(SxError) as context:
        stream.consume_in_expression()

    assert context.value.typ == SxErrorType.END_OF_FILE
    assert context.value.position == Position(0, 1)
    assert isinstance(stream.peek(), EndOfInput)
    assert stream.position == Position(0, 1)


@pytest.mark.parametrize(
    ("lines", "expected_position", "expected_stream_position"),
    [
        pytest.param([], Position(0, 0), Position(0, 0), id="empty-input"),
        pytest.param(["abc  "], Position(5, 0), Position(3, 0), id="trailing-whitespace"),
    ],
)
def test_consume_eof_raises_without_changing_stream_state(lines, expected_position, expected_stream_position):
    stream = Lexer().tokenize(lines)
    while not isinstance(stream.peek(), EndOfInput):
        stream.consume()

    eof = stream.peek()
    position = stream.position
    assert expected_stream_position == position

    for _ in range(2):
        with pytest.raises(SxError) as context:
            stream.consume()

        assert context.value.typ == SxErrorType.END_OF_FILE
        assert expected_position == context.value.position
        assert eof is stream.peek()
        assert position == stream.position
