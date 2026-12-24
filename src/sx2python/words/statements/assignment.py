from __future__ import annotations

from dataclasses import dataclass

from sx2python.position import Position
from sx2python.words.expressions import ExpressionABC, MemberAccess
from sx2python.words.statements.statements import StatementABC
from sx2python.words.symbol import Operator
from sx2python.words.word import Word, WordABC


@dataclass(frozen=True)
class Assignment(StatementABC):
    target: Target
    value: ExpressionABC

    @property
    def position(self) -> Position:
        return self.target.position

    @property
    def content(self) -> str:
        return f"{self.target.content} = {self.value.content}"

@dataclass(frozen=True)
class AugmentedAssign(StatementABC):
    target:  NameTarget | AttributeTarget | SubscriptTarget
    op_assign: Operator
    value: ExpressionABC


@dataclass(frozen=True)
class Target(WordABC):
    pass


@dataclass(frozen=True)
class NameTarget(Target):
    name: Word

# x = 42
# count += 1
# name: str = "Ada"


@dataclass(frozen=True)
class AttributeTarget(Target):
    value: MemberAccess   # MemberAccess
    attr: str
# node.line = 10
# parser.state.depth += 1