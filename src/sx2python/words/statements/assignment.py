from __future__ import annotations

from abc import ABC
from dataclasses import dataclass

from sx2python.position import Position
from sx2python.words.expressions import ExpressionABC, MemberAccess
from sx2python.words.statements.statements import StatementABC
from sx2python.words.symbol import Operator
from sx2python.words.word import Word, WordABC


@dataclass(frozen=True)
class Assignment(StatementABC):
    target: TargetABC
    value: ExpressionABC

    @property
    def position(self) -> Position:
        return self.target.position

    @property
    def content(self) -> str:
        return f"{self.target.content} = {self.value.content}"

@dataclass(frozen=True)
class AugmentedAssign(StatementABC):
    target:  NameTarget | AttributeTarget # | SubscriptTarget
    op_assign: Operator
    value: ExpressionABC


@dataclass(frozen=True)
class TargetABC(WordABC, ABC):
    pass


@dataclass(frozen=True)
class NameTarget(TargetABC):
    name: Word

    @property
    def content(self) -> str:
        return self.name.content


# x = 42
# count += 1
# name: str = "Ada"


@dataclass(frozen=True)
class AttributeTarget(TargetABC):
    value: MemberAccess   # MemberAccess
    attr: str

    @property
    def content(self) -> str:
        return f"{self.value.content}.{self.attr}"


# node.line = 10
# parser.state.depth += 1