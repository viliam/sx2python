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


