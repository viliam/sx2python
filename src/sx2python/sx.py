from collections.abc import Sequence

from sx2python.common import SxError
from sx2python.lexer import Lexer
from sx2python.parsers.parser import SxParser
from sx2python.words.word import WordABC


def analyze[TWord: WordABC](lines: Sequence[str], parser: SxParser[TWord]) -> TWord:
    source_lines = tuple(lines)

    try:
        tokens = Lexer().tokenize(source_lines)
        return parser.read(tokens)
    except SxError as error:
        row = error.position.y
        source_line = source_lines[row] if 0 <= row < len(source_lines) else None
        error.set_source_line(source_line)
        raise