from dataclasses import dataclass
from enum import StrEnum

from sx2python.words.expressions import MemberAccess, Subscript
from sx2python.words.word import WordABC


@dataclass(frozen=True)
class StatementABC(WordABC):
    pass