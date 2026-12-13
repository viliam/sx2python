import pytest

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.word_parser import WordParser
from sx2python.position import Position


@pytest.mark.parametrize(
    ("lines", "position", "expected_position", "expected_word_position", "expected_word_content"),
    [
        pytest.param(["Hello"], Position(0, 0), Position(5, 0), Position(0, 0), "Hello", id="single-word"),
        pytest.param(["Hello World"], Position(0, 0), Position(5, 0), Position(0, 0), "Hello", id="first-word"),
        pytest.param(["Hello World"], Position(5, 0), Position(11, 0), Position(6, 0), "World", id="second-word"),
        pytest.param(["   Hello"], Position(0, 0), Position(8, 0), Position(3, 0), "Hello", id="leading-whitespace"),
    ],
)
def test_read_word(lines, position, expected_position, expected_word_position, expected_word_content):
    tokens = Lexer().tokenize(lines)
    while (tokens.peek().position.y, tokens.peek().position.x) < (position.y, position.x):
        tokens.consume()
    word = WordParser().read(tokens)

    assert tokens.position == expected_position
    assert word.content == expected_word_content
    assert word.position == expected_word_position


def test_read_empty_text():
    """Test that 'read' raises SxError when text is empty."""
    tokens = Lexer().tokenize([""])

    with pytest.raises(SxError) as context:
        WordParser().read(tokens)

    assert context.value.typ == SxErrorType.EXPECTED_TOKEN
