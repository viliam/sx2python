from abc import abstractmethod
from typing import TypeVar, cast

from sx2python.common import SxError
from sx2python.enums import ReservedWordGroupEnum, SxErrorType
from sx2python.parsers.parser import SxParser
from sx2python.parsers.word_parser import WordParser
from sx2python.token_stream import TokenStream
from sx2python.words.word import Word

E = TypeVar("E", bound=Word)


class ReservedWordAbstractParser(SxParser[E]):

    def read(self, tokens: TokenStream) -> E:
        word = WordParser().read(tokens)
        if not self.reserved_word.contains(word.content):
            position = tokens.position
            raise SxError.at_position(position, self.sx_error_type)

        return cast(E, word)

    @property
    @abstractmethod
    def reserved_word(self) -> ReservedWordGroupEnum: ...

    @property
    @abstractmethod
    def sx_error_type(self) -> SxErrorType: ...
