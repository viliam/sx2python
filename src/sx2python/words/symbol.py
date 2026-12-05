from abc import abstractmethod, ABC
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


class Symbol(WordABC):
    def __init__(self, position: Position, content: str):
        super().__init__(position)
        self._content = content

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


class Dot(Symbol):
    def __init__(self, position: Position, kind: DotKind):
        super().__init__(position, kind.token)
        self.kind = kind


class SeparatorKind(_SymbolKindMixin, Enum):
    COMMA = ","
    SEMICOLON = ";"

    def __init__(self, token: str):
        self._token = token

    @property
    def token(self) -> str:
        return self._token


class Separator(Symbol):
    def __init__(self, position: Position, kind: SeparatorKind):
        super().__init__(position, kind.token)
        self.kind = kind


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


class Operator(Symbol):
    def __init__(self, position: Position, kind: OperatorKind):
        super().__init__(position, kind.token)
        self.kind = kind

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


class Bracket(Symbol):
    def __init__(self, position: Position, kind: BracketKind):
        super().__init__(position, kind.token)
        self.kind = kind


class OpenBracket(Bracket):
    def __init__(self, position: Position, kind: BracketKind):
        super().__init__(position, kind)


class CloseBracket(Bracket):
    def __init__(self, position: Position, kind: BracketKind):
        super().__init__(position, kind)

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