from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from enum import StrEnum

from sx2python.position import Position
from sx2python.words.expressions import ExpressionABC, MemberAccess, Subscript
from sx2python.words.statements.statements import StatementABC
from sx2python.words.symbols import Symbol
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
    op_assign: Symbol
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

    @property
    def content(self) -> str:
        return f"{self.value.content}"

# node.line = 10
# parser.state.depth += 1

@dataclass(frozen=True)
class SubscriptTarget(TargetABC):
    value: Subscript

    @property
    def content(self) -> str:
        return f"{self.value.content}"

@dataclass(frozen=True)
class StarredTarget(TargetABC):
    value: NameTarget | AttributeTarget | SubscriptTarget  # v praxi často NameTarget / sekvencia, prípadne Expr pri validácii

    @property
    def content(self) -> str:
        return f"*{self.value.content}"


# first, *middle, last = [1, 2, 3, 4, 5]
# *head, = tokens

class SequenceKind(StrEnum):
    BARE = "bare"
    TUPLE = "tuple"
    LIST = "list"

@dataclass(frozen=True)
class SequenceTarget(TargetABC):
    elements: tuple[TargetABC, ...]
    kind: SequenceKind = SequenceKind.TUPLE

    @property
    def content(self) -> str:
        c = ",".join( t.content for t in self.elements )
        if len(self.elements) == 1:
            c += ","

        if self.kind == SequenceKind.TUPLE :
            return f"({c})"
        elif self.kind == SequenceKind.BARE :
            return c
        else :
            return f"[{c}]"

# # tuple (súčasne aj bez zátvoriek)
# x, y = 10, 20
# (a, b) = pair
# single, = [99]
# # list
# [head, tail] = ["def", "main"]
# # vnorené (kombinácia tuple + list + StarredTarget)
# key, (left, [right, *rest]) = record