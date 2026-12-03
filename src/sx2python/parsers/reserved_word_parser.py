from abc import abstractmethod
from typing import TypeVar

from sx2python.common import SxError
from sx2python.enums import ReservedWordGroupEnum, SxErrorType
from sx2python.parsers.parser import SxParser
from sx2python.parsers.word_parser import WordParser
from sx2python.text import Text
from sx2python.words.word import Word

E = TypeVar("E", bound=Word)


class ReservedWordAbstractParser(SxParser[E]):

    def read(self, text: Text) -> E:
        word = WordParser.i().read(text).content
        if not self.reserved_word.contains(word):
            raise SxError(self.sx_error_type, text.position, text.line)

        return word

    @property
    @abstractmethod
    def reserved_word(self) -> ReservedWordGroupEnum: ...

    @property
    @abstractmethod
    def sx_error_type(self) -> SxErrorType: ...
