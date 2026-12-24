from dataclasses import dataclass
from enum import Enum
from typing import Protocol, runtime_checkable

from sx2python.enums import ExpType
from sx2python.position import Position
from sx2python.words.word import WordABC


@runtime_checkable
class SymbolKind(Protocol):
    @property
    def token(self) -> str: ...

    def is_prefix(self, value: str) -> bool: ...


class _SymbolKindMixin:
    """Provides default is_prefix for Enum-based SymbolKind implementations."""

    token: str

    def is_prefix(self, value: str) -> bool:
        return len(value) > 0 and self.token.startswith(value)


@dataclass(frozen=True, init=False)
class Symbol(WordABC):
    _content: str

    def __init__(self, position: Position, content: str):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_content", content)

    @property
    def content(self) -> str:
        return self._content


class DotKind(_SymbolKindMixin, Enum):
    DOT = "."

    def __init__(self, token: str):
        self._token = token

    @property
    def token(self) -> str:
        return self._token


@dataclass(frozen=True, init=False)
class Dot(Symbol):
    kind: DotKind

    def __init__(self, position: Position, kind: DotKind):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_content", kind.token)
        object.__setattr__(self, "kind", kind)


class SeparatorKind(_SymbolKindMixin, Enum):
    COMMA = ","
    SEMICOLON = ";"

    def __init__(self, token: str):
        self._token = token

    @property
    def token(self) -> str:
        return self._token


@dataclass(frozen=True, init=False)
class Separator(Symbol):
    kind: SeparatorKind

    def __init__(self, position: Position, kind: SeparatorKind):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_content", kind.token)
        object.__setattr__(self, "kind", kind)


class OperatorGroup(Enum):
    ARITHMETIC = ExpType.INT
    BOOLEAN = ExpType.BOOL
    COMPARISON = ExpType.COMPARISON
    ASSIGNMENT = ExpType.UNKNOWN

    def __init__(self, exp_type: ExpType):
        self._exp_type = exp_type

    @property
    def exp_type(self) -> ExpType:
        return self._exp_type

    def is_prefix(self, token: str) -> bool:
        return any(
            kind.is_prefix(token)
            for kind in OperatorKind
            if kind.group == self
        )


class OperatorKind(_SymbolKindMixin, Enum):
    PLUS = ("+", "ARITHMETIC")
    MINUS = ("-", "ARITHMETIC")
    TIMES = ("*", "ARITHMETIC")
    DIVIDE = ("/", "ARITHMETIC")
    MODULO = ("%", "ARITHMETIC")
    FLOOR_DIVISION = ("//", "ARITHMETIC")
    EXPONENT = ("**", "ARITHMETIC")

    AND = ("and", "BOOLEAN")
    OR = ("or", "BOOLEAN")
    AND_STRONG = ("&&", "BOOLEAN")
    OR_STRONG = ("||", "BOOLEAN")

    SMALLER = ("<", "COMPARISON")
    GREATER = (">", "COMPARISON")
    SMALLER_EQUAL = ("<=", "COMPARISON")
    GREATER_EQUAL = (">=", "COMPARISON")
    EQUAL = ("==", "COMPARISON")
    UNEQUAL = ("!=", "COMPARISON")

    ASSIGN = ("=", "ASSIGNMENT")

    def __init__(self, token: str, group_name: str):
        self._token = token
        self._group_name = group_name

    @property
    def token(self) -> str:
        return self._token

    @property
    def group(self) -> OperatorGroup:
        return OperatorGroup[self._group_name]


@dataclass(frozen=True, init=False)
class Operator(Symbol):
    kind: OperatorKind

    def __init__(self, position: Position, kind: OperatorKind):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_content", kind.token)
        object.__setattr__(self, "kind", kind)

    @property
    def exp_type(self) -> ExpType:
        return self.kind.group.exp_type


class BracketKind(_SymbolKindMixin, Enum):
    ROUND_OPEN = "("
    ROUND_CLOSE = ")"
    CURLY_OPEN = "{"
    CURLY_CLOSE = "}"
    SQUARE_OPEN = "["
    SQUARE_CLOSE = "]"

    def __init__(self, token: str):
        self._token = token

    @property
    def token(self) -> str:
        return self._token


@dataclass(frozen=True, init=False)
class Bracket(Symbol):
    kind: BracketKind

    def __init__(self, position: Position, kind: BracketKind):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_content", kind.token)
        object.__setattr__(self, "kind", kind)


@dataclass(frozen=True, init=False)
class OpenBracket(Bracket):
    pass


@dataclass(frozen=True, init=False)
class CloseBracket(Bracket):
    pass

class AssignmentKind(_SymbolKindMixin, Enum):
    ROUND_OPEN = "("

    # =  Assign 
    # +=  AddAssign
    # -=  SubAssign
    # *=  MulAssign
    # /=  DivAssign
    # //=  FloorDivAssign
    # %=  ModAssign
    # **=  PowAssign
    # &=  BitAndAssign
    # |=  BitOrAssign
    # ^=  BitXorAssign
    # <<=  ShlAssign
    # >>=  ShrAssign
    # :=  NamedExpr / WalrusAssign

    def __init__(self, token: str):
        self._token = token

    @property
    def token(self) -> str:
        return self._token