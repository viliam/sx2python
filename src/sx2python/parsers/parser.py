from abc import ABC, abstractmethod

from sx2python.text import Text
from sx2python.words.word import Word


class SxParser[TWord: Word](ABC):
    _instance = None

    @classmethod
    def i(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @abstractmethod
    def read(self, text: Text) -> TWord: ...
