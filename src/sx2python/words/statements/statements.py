from dataclasses import dataclass
from enum import StrEnum

from sx2python.words.expressions import Variable, MemberAccess, Subscript, Command
from sx2python.words.word import WordABC
from dataclasses import dataclass


@dataclass(frozen=True)
class StatementABC(WordABC):
    pass

# Predpokladaná existujúca dátová štruktúra:
class Expr:
    """Základný uzol výrazu (už definovaný)."""


# --- Ciele na ľavej strane (targets) ---


@dataclass(frozen=True)
class Target(Expr):
    """Společný základ pre platné ciele priradenia."""


@dataclass(frozen=True)
class NameTarget(Target):
    name: str
# x = 42
# count += 1
# name: str = "Ada"


@dataclass(frozen=True)
class AttributeTarget(Target):
    value: MemberAccess   # MemberAccess
    attr: str
# node.line = 10
# parser.state.depth += 1


@dataclass(frozen=True)
class SubscriptTarget(Target):
    value: Variable | MemberAccess | Subscript | Command
    slice: Expr    # arr[0] = x, d["key"] = x, arr[i, j] = x, arr[1:5] = x
# items[0] = "first"
# matrix[i, j] = 1.0
# lines[1:3] = ["a", "b"]


@dataclass(frozen=True)
class StarredTarget(Target):
    value: NameTarget  # v praxi často NameTarget / sekvencia, prípadne Expr pri validácii
# first, *middle, last = [1, 2, 3, 4, 5]
# *head, = tokens


class SequenceKind(StrEnum):
    TUPLE = "tuple"
    LIST = "list"

@dataclass(frozen=True)
class SequenceTarget(Target):
    elements: tuple[Target, ...]
    kind: SequenceKind = SequenceKind.TUPLE
# # tuple (súčasne aj bez zátvoriek)
# x, y = 10, 20
# (a, b) = pair
# single, = [99]
# # list
# [head, tail] = ["def", "main"]
# # vnorené (kombinácia tuple + list + StarredTarget)
# key, (left, [right, *rest]) = record



#...................................... --- Uzly priradenia ---
@dataclass(frozen=True)
class Assign(StatementABC):
    targets: tuple[Target, ...]  # 1 prvok = x = y, viac = a = b = y
    value: Expr


@dataclass(frozen=True)
class AugmentedAssign(StatementABC):
    target:  NameTarget | AttributeTarget | SubscriptTarget
    op: str         # napr. "+=", "-=", "*=", "@=", ...
    value: Expr


# @dataclass(frozen=True)
# class AnnotatedAssign(StatementABC):
#     target: NameTarget | AttributeTarget | SubscriptTarget
#     annotation: Expr     # typová anotácia ako Expr
#     value: Expr | None = None  # None pre samotné `x: int`
#     is_simple: bool = True     # False napr. pri `(x): int`
# # count: int = 0
# # name: str = "lexer"
# # items: list[str] = []
#
# @dataclass(frozen=True)
# class WalrusAssign(Expr):
#     """Walrus operátor: (target := value) je zároveň výraz."""
#     target: NameTarget
#     value: Expr
