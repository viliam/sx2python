from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from enum import StrEnum

from sx2python.position import Position
from sx2python.words.expressions import ExpressionABC, MemberAccess, Subscript
from sx2python.words.statements.statements import StatementABC
from sx2python.words.symbols import Symbol
from sx2python.words.word import Word, WordABC


@dataclass(frozen=True, init=False)
class Assignment(StatementABC):
    target: TargetABC
    value: ExpressionABC

    def __init__(self, position: Position, target: TargetABC, value: ExpressionABC):
        object.__setattr__(self, "target", target)
        object.__setattr__(self, "value", value)

    @property
    def position(self) -> Position:
        return self.target.position

    @property
    def content(self) -> str:
        return f"{self.target.content} = {self.value.content}"

    @property
    def content_debug(self) -> str:
        return f"Assignment[ {self.target.content_debug}, {self.value.content_debug} ]"

@dataclass(frozen=True)
class AugmentedAssign(StatementABC):
    target:  NameTarget | AttributeTarget # | SubscriptTarget
    op_assign: Symbol
    value: ExpressionABC

    @property
    def content_debug(self) -> str:
        return (
            f"AugmentedAssign[ {self.target.content_debug}, "
            f"{self.op_assign.content_debug}, {self.value.content_debug} ]"
        )


@dataclass(frozen=True)
class TargetABC(WordABC, ABC):
    pass


@dataclass(frozen=True)
class NameTarget(TargetABC):
    name: Word

    @property
    def content(self) -> str:
        return self.name.content

    @property
    def content_debug(self) -> str:
        return f"NameTarget[ {self.name.content_debug} ]"
# x = 42
# count += 1
# name: str = "Ada"


@dataclass(frozen=True)
class AttributeTarget(TargetABC):
    value: MemberAccess   # MemberAccess

    @property
    def content(self) -> str:
        return f"{self.value.content}"

    @property
    def content_debug(self) -> str:
        return f"AttributeTarget[ {self.value.content_debug} ]"

# node.line = 10
# parser.state.depth += 1

@dataclass(frozen=True)
class SubscriptTarget(TargetABC):
    value: Subscript

    @property
    def content(self) -> str:
        return f"{self.value.content}"

    @property
    def content_debug(self) -> str:
        return f"SubscriptTarget[ {self.value.content_debug} ]"

@dataclass(frozen=True)
class StarredTarget(TargetABC):
    # v praxi často NameTarget / sekvencia, prípadne Expr pri validácii
    value: NameTarget | AttributeTarget | SubscriptTarget

    @property
    def content(self) -> str:
        return f"*{self.value.content}"

    @property
    def content_debug(self) -> str:
        return f"StarredTarget[ {self.value.content_debug} ]"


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

    @property
    def content_debug(self) -> str:
        elements = ",".join(element.content_debug for element in self.elements)
        return f"SequenceTarget[ kind={self.kind.value}, elements={elements} ]"

# # tuple (súčasne aj bez zátvoriek)
# x, y = 10, 20
# (a, b) = pair
# single, = [99]
# # list
# [head, tail] = ["def", "main"]
# # vnorené (kombinácia tuple + list + StarredTarget)
# key, (left, [right, *rest]) = record