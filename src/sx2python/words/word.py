from abc import ABC, abstractmethod
from dataclasses import dataclass

from sx2python.position import Position


@dataclass(frozen=True)
class WordABC(ABC):
    position: Position

    @property
    @abstractmethod
    def content(self) -> str: ...


@dataclass(frozen=True)
class Word(WordABC):
    content: str = ""

    @classmethod
    def from_word(cls, word: "Word"):
        return cls(word.position, word.content)

    def __str__(self):
        return self.content or ""
