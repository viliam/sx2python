from enum import Enum, auto


class SxErrorType(Enum):
    INVALID_END_OF_EXPRESSION = auto()
    END_OF_FILE = auto()
    EXPECTED_INT = auto()
    UNEXPECTED_PREFIX = auto()
    EXPECTED_DATA_TYPE = auto()
    EXPECTED_BRACKET = auto()
    EXPECTED_OPERATOR = auto()
    EXPECTED_OP_ASSIGNMENT = auto()
    EXPECTED_TOKEN = auto()
    UNKNOWN_OPERATOR = auto()

class ExpTypeWithPriority:
    def __init__(self, priority: int):
        self.priority = priority


class ExpType(Enum):
    VOID = ExpTypeWithPriority(0)
    INT = ExpTypeWithPriority(1)
    BOOL = ExpTypeWithPriority(3)
    COMPARISON = ExpTypeWithPriority(2)
    UNKNOWN = ExpTypeWithPriority(-1)


class ReservedWordEnum(str, Enum):
    INT = "int"
    BOOL = "bool"
    RETURN = "return"
    IF = "if"
    VOID = "void"
    TRUE = "true"
    FALSE = "false"
    AND = "and"
    OR = "or"

    def matches(self, s: str) -> bool:
        return self.value == s

    @property
    def symbol(self) -> str:
        return self.value

    @staticmethod
    def make_symbol(reserved_word: str) -> "ReservedWordEnum | None":
        try:
            return ReservedWordEnum(reserved_word)
        except ValueError:
            return None

    @staticmethod
    def is_word(value: str) -> bool:
        return value in ReservedWordEnum._value2member_map_

    def __str__(self) -> str:  # keep Java toString behavior
        return self.value


class ReservedWordGroupEnum(Enum):
    DATA_TYPE = frozenset({ReservedWordEnum.INT, ReservedWordEnum.BOOL})
    INSTRUCTION_WORD = frozenset({ReservedWordEnum.RETURN, ReservedWordEnum.IF})
    DATA_VALUE = frozenset({ReservedWordEnum.VOID, ReservedWordEnum.TRUE, ReservedWordEnum.FALSE})

    def __init__(self, members: frozenset[ReservedWordEnum]):
        self.members: frozenset[ReservedWordEnum] = members

    def contains(self, word: ReservedWordEnum | str) -> bool:
        if isinstance(word, str):
            word = ReservedWordEnum.make_symbol(word)
        return word in self.members


class SymbolEnum(str, Enum):
    # ARITM
    PLUS = "+"
    MINUS = "-"
    TIMES = "*"
    DIVIDE = "/"
    MODULO = "%"
    FLOOR_DIVISION = "//"
    EXPONENT = "**"

    # BOOL
    AND = "and"
    OR = "or"
    AND_STRONG = "&&"
    OR_STRONG = "||"

    # COMPARISON
    SMALLER = "<"
    GREATER = ">"
    SMALLER_EQUAL = "<="
    GREATER_EQUAL = ">="
    EQUAL = "=="
    UNEQUAL = "!="

    ASSIGN = "="

    BRACKET_NORM_OPEN = "("
    BRACKET_NORM_CLOSE = ")"
    PARENTHESIS_BLOCK_OPEN = "{"
    PARENTHESIS_BLOCK_CLOSE = "}"
    SQUARE_BRACKET_OPEN = "["
    SQUARE_BRACKET_CLOSE = "]"

    COMMA = ","
    SEMICOLON = ";"
    DOT = "."

    @property
    def symbol(self) -> str:
        return self.value

    def __str__(self) -> str:
        return self.value

    @staticmethod
    def make_symbol(s: str) -> "SymbolEnum | None":
        try:
            return SymbolEnum(s)
        except ValueError:
            return None

    def is_prefix(self, a: str) -> bool:
        if not a:
            return False
        return self.value[0] == a[0]


class SymbolGroupEnum(Enum):
    OP_ARITH = frozenset(
        {
            SymbolEnum.PLUS,
            SymbolEnum.MINUS,
            SymbolEnum.TIMES,
            SymbolEnum.MODULO,
            SymbolEnum.DIVIDE,
            SymbolEnum.FLOOR_DIVISION,
            SymbolEnum.EXPONENT,
        }
    )
    OP_BOOL = frozenset({SymbolEnum.AND, SymbolEnum.AND_STRONG, SymbolEnum.OR, SymbolEnum.OR_STRONG})
    OP_COMPARISON = frozenset(
        {
            SymbolEnum.SMALLER,
            SymbolEnum.SMALLER_EQUAL,
            SymbolEnum.GREATER,
            SymbolEnum.GREATER_EQUAL,
            SymbolEnum.EQUAL,
            SymbolEnum.UNEQUAL,
        }
    )
    OP_EXP = frozenset(
        {
            SymbolEnum.PLUS,
            SymbolEnum.MINUS,
            SymbolEnum.TIMES,
            SymbolEnum.MODULO,
            SymbolEnum.DIVIDE,
            SymbolEnum.FLOOR_DIVISION,
            SymbolEnum.EXPONENT,
            SymbolEnum.AND,
            SymbolEnum.AND_STRONG,
            SymbolEnum.OR,
            SymbolEnum.OR_STRONG,
            SymbolEnum.SMALLER,
            SymbolEnum.SMALLER_EQUAL,
            SymbolEnum.GREATER,
            SymbolEnum.GREATER_EQUAL,
            SymbolEnum.EQUAL,
            SymbolEnum.UNEQUAL,
        }
    )
    OP_ASSIGNMENT = frozenset({SymbolEnum.ASSIGN})
    COMMAS = frozenset({SymbolEnum.COMMA, SymbolEnum.SEMICOLON})
    DOT = frozenset({SymbolEnum.DOT})
    BRACKET = frozenset(
        {
            SymbolEnum.BRACKET_NORM_OPEN,
            SymbolEnum.BRACKET_NORM_CLOSE,
            SymbolEnum.PARENTHESIS_BLOCK_OPEN,
            SymbolEnum.PARENTHESIS_BLOCK_CLOSE,
        }
    )
    SQUARE_BRACKET = frozenset({SymbolEnum.SQUARE_BRACKET_OPEN, SymbolEnum.SQUARE_BRACKET_CLOSE})

    def __init__(self, members: frozenset[SymbolEnum]):
        self._members: frozenset[SymbolEnum] = members

    def contains(self, word: SymbolEnum | str) -> bool:
        if isinstance(word, str):
            word = SymbolEnum.make_symbol(word)
        return word in self.members

    def is_prefix(self, a: str) -> bool:
        return any(sy.is_prefix(a) for sy in self.members)

    @property
    def members(self) -> frozenset[SymbolEnum]:
        return self._members
