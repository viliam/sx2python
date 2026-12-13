from abc import ABC, abstractmethod

from sx2python.token_stream import TokenStream
from sx2python.utils.singleton import ABCSingletonMeta
from sx2python.words.word import WordABC


class SxParser[TWord: WordABC](ABC, metaclass=ABCSingletonMeta):

    @abstractmethod
    def read(self, tokens: TokenStream) -> TWord: ...
