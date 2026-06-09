from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.parsers.parser import SxParser
from sx2python.position import Position
from sx2python.text import Text
from sx2python.words.word import Word


class WordParser(SxParser[Word]):
    def _next_char_position(self, text: Text):
        text.next_char_position()

    def read(self, text: Text) -> Word:
        self._next_char_position(text)
        position = text.position
        begin_x = position.x
        word = text.look_ahead()

        if not word:
            raise SxError.create(SxErrorType.EXPECTED_TOKEN, text.position, text.line)

        end_x = begin_x + len(word)
        text.position = Position(end_x, position.y)
        return Word(position, word)


class WordExpressionParser(WordParser):
    def _next_char_position(self, text: Text):
        text.next_char_position_in_expression()
