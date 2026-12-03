from abc import ABC, abstractmethod

from sx2python.text import Text
from sx2python.utils.singleton import ABCSingletonMeta
from sx2python.words.word import Word


class SxParser[TWord: Word](ABC, metaclass=ABCSingletonMeta):

    @abstractmethod
    def read(self, text: Text) -> TWord: ...
