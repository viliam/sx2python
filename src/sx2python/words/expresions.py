from abc import abstractmethod, ABC

from src.sx2python.enums import ExpType
from src.sx2python.position import Position
from src.sx2python.words.symbol import Bracket, Operator, Symbol
from src.sx2python.words.word import WordABC, Word


class ExpressionABC(WordABC):

    @property
    @abstractmethod
    def exp_type(self) -> ExpType:
        pass

    # @abstractmethod
    # def visit(self, visitor):
    #     pass

class WordExpression(ExpressionABC, ABC):

    def __init__(self, word: Word):
        super().__init__(word.position)
        self._content = word.content

    @property
    def content(self) -> str:
        return self._content


class Variable(WordExpression):

    def __init__(self, word: Word):
        super().__init__(word)
        self._expType = ExpType.UNKNOWN

    @property
    def exp_type(self) -> ExpType:
        return self._expType


class Parameters(WordABC):
    def __init__(self, position: Position, parameters: list[ExpressionABC]):
        super().__init__(position)
        self._parameters = parameters

    @property
    def content(self) -> str:
        return ",".join([p.content for p in self._parameters])

    @property
    def parameters(self) -> list[ExpressionABC]:
        return self._parameters


class CommandPostfix(WordABC):

    def __init__(self, bracket_open: Bracket, parameters: Parameters, bracket_close: Bracket):
        super().__init__(bracket_open.position)
        self._bracket_open = bracket_open
        self._parameters = parameters
        self._bracket_close = bracket_close

    @property
    def parameters(self) -> Parameters:
        return self._parameters

    @property
    def content(self) -> str:
        return self._bracket_open.content + self._parameters.content + self._bracket_close.content


class Command(ExpressionABC):

    def __init__(self, expression: ExpressionABC, command_postfix: CommandPostfix):
        super().__init__(expression.position)
        self._expression = expression
        self._command_postfix = command_postfix

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        return self._expression.content + self._command_postfix.content


class DataType(WordExpression):

    def __init__(self, word: Word):
        super().__init__(word)
        self._expType = ExpType.VOID

    @property
    def exp_type(self) -> ExpType:
        return self._expType


class Integer(WordExpression):

    def __init__(self, integer: int, word: Word):
        super().__init__(word)
        self._integer = integer

    @property
    def integer(self) -> int:
        return self._integer

    @property
    def exp_type(self) -> ExpType:
        return ExpType.INT


class Expression(ExpressionABC):

    def __init__(self, v1: ExpressionABC, op: Operator, v2: ExpressionABC):
        super().__init__(v1.position)
        self._v1 = v1
        self._op = op
        self._v2 = v2

    @property
    def exp_type(self) -> ExpType:
        return max(
            self._v1.exp_type,
            self._v2.exp_type,
            self._op.exp_type,
            key = lambda x: x.value.priority
        )

    @property
    def content(self) -> str:
        return self._v1.content + self._op.content + self._v2.content


class BracketExpression(ExpressionABC):

    def __init__(self, z1: Bracket, expression: ExpressionABC, z2: Bracket):
        super().__init__(z1.position)
        self._z1 = z1
        self._z2 = z2
        self._expression = expression

    @property
    def exp_type(self) -> ExpType:
        return self._expression.exp_type

    @property
    def content(self) -> str:
        return self._z1.content + self._expression.content + self._z2.content

class ArrayPostfix(ExpressionABC):

    def __init__(self, bracket_open: Bracket, elements: list[ExpressionABC], bracket_close: Bracket):
        super().__init__(bracket_open.position)
        self._bracket_open = bracket_open
        self._elements = elements
        self._bracket_close = bracket_close

    @property
    def elements(self) -> list[ExpressionABC]:
        return self._elements

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        elements_str = ",".join([e.content for e in self._elements])
        return self._bracket_open.content + elements_str + self._bracket_close.content


class Array(ExpressionABC):

    def __init__(self, expression: ExpressionABC, array_postfix: ArrayPostfix):
        super().__init__(expression.position)
        self._expression = expression
        self.array_postfix = array_postfix

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        return self._expression.content + self.array_postfix.content

class MemberAccessPostfix(WordABC):

    def __init__(self, dot: "Symbol", name: Word):
        super().__init__(dot.position)
        self._dot = dot
        self._name = name

    @property
    def name(self) -> str:
        return self._name.content

    @property
    def content(self) -> str:
        return self._dot.content + self._name.content


class MemberAccess(ExpressionABC):

    def __init__(self, expression: ExpressionABC, member_access_postfix: MemberAccessPostfix):
        super().__init__(expression.position)
        self._expression = expression
        self._member_access_postfix = member_access_postfix

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        return self._expression.content + self._member_access_postfix.content
