from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from enum import Enum, auto, nonmember

from sx2python.enums import ExpType
from sx2python.words.word import WordABC


@dataclass(frozen=True)
class Symbol(WordABC):
    symbol_kind: SymbolKind

    @property
    def content(self) -> str:
        return self.symbol_kind.token

    @property
    def content_debug(self) -> str:
        return f"Symbol[ {self.content} ]"


class SymbolGroup(Enum):
    OPERATOR = auto()
    ASSIGNMENT = auto()
    SEPARATOR = auto()
    NULLABILITY = auto()
    GENERICS = auto()
    BRACKET = auto()


class SymbolType(Enum):
    ARITHMETIC = auto()
    BOOLEAN = auto()
    COMPARISON = auto()
    VOID = auto()

    def get_exp_type(self) -> ExpType:
        match self:
            case SymbolType.ARITHMETIC:
                return ExpType.INT
            case SymbolType.BOOLEAN:
                return ExpType.BOOL
            case SymbolType.COMPARISON:
                return ExpType.COMPARISON
            case SymbolType.VOID:
                return ExpType.VOID

class SymbolKind(Enum):

    PLUS = ("+", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)
    MINUS = ("-", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)
    TIMES = ("*", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)
    DIVIDE = ("/", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)
    MODULO = ("%", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)
    FLOOR_DIVISION = ("//", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)
    EXPONENT = ("**", SymbolGroup.OPERATOR, SymbolType.ARITHMETIC)

    AND = ("and", SymbolGroup.OPERATOR, SymbolType.BOOLEAN)
    OR = ("or", SymbolGroup.OPERATOR, SymbolType.BOOLEAN)
    AND_STRONG = ("&&", SymbolGroup.OPERATOR, SymbolType.BOOLEAN)
    OR_STRONG = ("||", SymbolGroup.OPERATOR, SymbolType.BOOLEAN)

    SMALLER = ("<", SymbolGroup.OPERATOR, SymbolType.COMPARISON)
    GREATER = (">", SymbolGroup.OPERATOR, SymbolType.COMPARISON)
    SMALLER_EQUAL = ("<=", SymbolGroup.OPERATOR, SymbolType.COMPARISON)
    GREATER_EQUAL = (">=", SymbolGroup.OPERATOR, SymbolType.COMPARISON)
    EQUAL = ("==", SymbolGroup.OPERATOR, SymbolType.COMPARISON)
    UNEQUAL = ("!=", SymbolGroup.OPERATOR, SymbolType.COMPARISON)

    ROUND_OPEN = ("(", SymbolGroup.BRACKET)
    ROUND_CLOSE = (")", SymbolGroup.BRACKET)
    CURLY_OPEN = ("{", SymbolGroup.BRACKET)
    CURLY_CLOSE = ("}", SymbolGroup.BRACKET)
    SQUARE_OPEN = ("[", SymbolGroup.BRACKET)
    SQUARE_CLOSE = ("]", SymbolGroup.BRACKET)

    COMMA = (",", SymbolGroup.SEPARATOR)
    SEMICOLON = (";", SymbolGroup.SEPARATOR)
    COLON = (":", SymbolGroup.SEPARATOR)
    DOT = (".", SymbolGroup.SEPARATOR)

    ASSIGN = ("=", SymbolGroup.ASSIGNMENT)
    ADD_ASSIGN = ("+=", SymbolGroup.ASSIGNMENT)
    SUB_ASSIGN = ("-=", SymbolGroup.ASSIGNMENT)
    MUL_ASSIGN = ("*=", SymbolGroup.ASSIGNMENT)
    DIV_ASSIGN = ("/=", SymbolGroup.ASSIGNMENT)
    FLOORDIV_ASSIGN = ("//=", SymbolGroup.ASSIGNMENT)
    MOD_ASSIGN = ("%=", SymbolGroup.ASSIGNMENT)
    POW_ASSIGN = ("**=", SymbolGroup.ASSIGNMENT)
    BITAND_ASSIGN = ("&=", SymbolGroup.ASSIGNMENT)
    BITOR_ASSIGN = ("|=", SymbolGroup.ASSIGNMENT)
    BITXOR_ASSIGN = ("^=", SymbolGroup.ASSIGNMENT)
    SHL_ASSIGN = ("<<=", SymbolGroup.ASSIGNMENT)
    SHR_ASSIGN = (">>=", SymbolGroup.ASSIGNMENT)
    WALRUS_ASSIGN = (":=", SymbolGroup.ASSIGNMENT)


    BY_GROUP_AND_TOKEN: nonmember[dict[SymbolGroup, dict[str, SymbolKind]]]
    ALL_TOKENS: nonmember[set[str]]


    def __new__(cls, token: str, symbol_group: SymbolGroup, symbol_type: SymbolType = SymbolType.VOID):
        obj = object.__new__(cls)
        obj.token = token
        obj.symbol_group = symbol_group
        obj.symbol_type = symbol_type
        return obj

    def is_prefix(self, value: str) -> bool:
        return len(value) > 0 and self.token.startswith(value)

    @staticmethod
    def get_symbol(token: str):
        for e in SymbolKind:
            if e.token == token:
                return e
        return None

    @staticmethod
    def is_known_token(symbol_group: SymbolGroup, token: str) -> bool:
        group_tokens = SymbolKind.BY_GROUP_AND_TOKEN.get(symbol_group)
        if not group_tokens:
            return False
        return any(key.startswith(token) for key in group_tokens)

    @staticmethod
    def is_know(token: str) -> bool:
        return token in SymbolKind.ALL_TOKENS

grouped: dict[SymbolGroup, list[SymbolKind]] = defaultdict(list)
for entry in SymbolKind:
    grouped[entry.symbol_group].append(entry)

SymbolKind.BY_GROUP_AND_TOKEN = {
    group: {item.token: item for item in group_items}
    for group, group_items in grouped.items()
}
SymbolKind.ALL_TOKENS = {
    token
    for inner_map in SymbolKind.BY_GROUP_AND_TOKEN.values()
    for token in inner_map
}

