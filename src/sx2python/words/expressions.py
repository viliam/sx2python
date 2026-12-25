from abc import ABC, abstractmethod
from dataclasses import dataclass

from sx2python.enums import ExpType
from sx2python.position import Position
from sx2python.words.symbol import Bracket, Operator, Symbol
from sx2python.words.word import Word, WordABC


@dataclass(frozen=True)
class ExpressionABC(WordABC):
    @property
    @abstractmethod
    def exp_type(self) -> ExpType: ...

    # @abstractmethod
    # def visit(self, visitor):
    #     pass


@dataclass(frozen=True, init=False)
class WordExpression(ExpressionABC, ABC):
    _content: str

    def __init__(self, word: Word):
        object.__setattr__(self, "position", word.position)
        object.__setattr__(self, "_content", word.content)

    @property
    def content(self) -> str:
        return self._content


@dataclass(frozen=True, init=False)
class Variable(WordExpression):
    _exp_type: ExpType

    def __init__(self, word: Word):
        super().__init__(word)
        object.__setattr__(self, "_exp_type", ExpType.UNKNOWN)

    @property
    def exp_type(self) -> ExpType:
        return self._exp_type


@dataclass(frozen=True, init=False)
class Parameters(WordABC):
    _parameters: tuple[ExpressionABC, ...]

    def __init__(self, position: Position, parameters: list[ExpressionABC]):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_parameters", tuple(parameters))

    @property
    def content(self) -> str:
        return ",".join(p.content for p in self._parameters)

    @property
    def parameters(self) -> tuple[ExpressionABC, ...]:
        return self._parameters


@dataclass(frozen=True, init=False)
class CommandPostfix(WordABC):
    _bracket_open: Bracket
    _parameters: Parameters
    _bracket_close: Bracket

    def __init__(self, bracket_open: Bracket, parameters: Parameters, bracket_close: Bracket):
        object.__setattr__(self, "position", bracket_open.position)
        object.__setattr__(self, "_bracket_open", bracket_open)
        object.__setattr__(self, "_parameters", parameters)
        object.__setattr__(self, "_bracket_close", bracket_close)

    @property
    def parameters(self) -> Parameters:
        return self._parameters

    @property
    def content(self) -> str:
        return self._bracket_open.content + self._parameters.content + self._bracket_close.content


@dataclass(frozen=True, init=False)
class Command(ExpressionABC):
    _expression: ExpressionABC
    _command_postfix: CommandPostfix

    def __init__(self, expression: ExpressionABC, command_postfix: CommandPostfix):
        object.__setattr__(self, "position", expression.position)
        object.__setattr__(self, "_expression", expression)
        object.__setattr__(self, "_command_postfix", command_postfix)

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        return self._expression.content + self._command_postfix.content


@dataclass(frozen=True, init=False)
class DataType(WordExpression):
    _exp_type: ExpType

    def __init__(self, word: Word):
        super().__init__(word)
        object.__setattr__(self, "_exp_type", ExpType.VOID)

    @property
    def exp_type(self) -> ExpType:
        return self._exp_type


@dataclass(frozen=True, init=False)
class Integer(WordExpression):
    _integer: int

    def __init__(self, integer: int, word: Word):
        super().__init__(word)
        object.__setattr__(self, "_integer", integer)

    @property
    def integer(self) -> int:
        return self._integer

    @property
    def exp_type(self) -> ExpType:
        return ExpType.INT


@dataclass(frozen=True, init=False)
class Expression(ExpressionABC):
    _v1: ExpressionABC
    _op: Operator
    _v2: ExpressionABC

    def __init__(self, v1: ExpressionABC, op: Operator, v2: ExpressionABC):
        object.__setattr__(self, "position", v1.position)
        object.__setattr__(self, "_v1", v1)
        object.__setattr__(self, "_op", op)
        object.__setattr__(self, "_v2", v2)

    @property
    def exp_type(self) -> ExpType:
        return max(self._v1.exp_type, self._v2.exp_type, self._op.exp_type, key=lambda x: x.value.priority)

    @property
    def content(self) -> str:
        return self._v1.content + self._op.content + self._v2.content


@dataclass(frozen=True, init=False)
class BracketExpression(ExpressionABC):
    _z1: Bracket
    _expression: ExpressionABC
    _z2: Bracket

    def __init__(self, z1: Bracket, expression: ExpressionABC, z2: Bracket):
        object.__setattr__(self, "position", z1.position)
        object.__setattr__(self, "_z1", z1)
        object.__setattr__(self, "_z2", z2)
        object.__setattr__(self, "_expression", expression)

    @property
    def exp_type(self) -> ExpType:
        return self._expression.exp_type

    @property
    def content(self) -> str:
        return self._z1.content + self._expression.content + self._z2.content

@dataclass(frozen=True, init=False)
class SubscriptABC(WordABC, ABC):
    pass

@dataclass(frozen=True, init=False)
class IndexSubscript(SubscriptABC):
    _expression: ExpressionABC

    def __init__(self, expression: ExpressionABC):
        object.__setattr__(self, "position", expression.position)
        object.__setattr__(self, "_expression", expression)

    @property
    def expression(self) -> ExpressionABC:
        return self._expression

    @property
    def content(self) -> str:
        return self._expression.content

@dataclass(frozen=True, init=False)
class SliceSubscript(SubscriptABC):
    _start: ExpressionABC | None
    _stop: ExpressionABC | None
    _step: ExpressionABC | None

    def __init__(
            self,
            position: Position,
            start: ExpressionABC | None,
            stop: ExpressionABC | None,
            step: ExpressionABC | None = None,
    ):
        object.__setattr__(self, "position", position)
        object.__setattr__(self, "_start", start)
        object.__setattr__(self, "_stop", stop)
        object.__setattr__(self, "_step", step)

    @property
    def start(self) -> ExpressionABC | None:
        return self._start

    @property
    def stop(self) -> ExpressionABC | None:
        return self._stop

    @property
    def step(self) -> ExpressionABC | None:
        return self._step

    @property
    def content(self) -> str:
        start = "" if self._start is None else self._start.content
        stop = "" if self._stop is None else self._stop.content

        if self._step is None:
            return f"{start}:{stop}"

        step = self._step.content
        return f"{start}:{stop}:{step}"


@dataclass(frozen=True, init=False)
class SubscriptPostfix(ExpressionABC):
    _bracket_open: Bracket
    _elements: tuple[SubscriptABC, ...]
    _bracket_close: Bracket

    def __init__(self, bracket_open: Bracket, elements: list[ExpressionABC], bracket_close: Bracket):
        object.__setattr__(self, "position", bracket_open.position)
        object.__setattr__(self, "_bracket_open", bracket_open)
        object.__setattr__(self, "_elements", tuple(elements))
        object.__setattr__(self, "_bracket_close", bracket_close)

    @property
    def elements(self) -> tuple[ExpressionABC, ...]:
        return self._elements

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        elements_str = ",".join(e.content for e in self._elements)
        return self._bracket_open.content + elements_str + self._bracket_close.content


@dataclass(frozen=True, init=False)
class Subscript(ExpressionABC):
    _expression: ExpressionABC
    _subscript_postfix: SubscriptPostfix

    def __init__(self, expression: ExpressionABC, array_postfix: SubscriptPostfix):
        object.__setattr__(self, "position", expression.position)
        object.__setattr__(self, "_expression", expression)
        object.__setattr__(self, "array_postfix", array_postfix)

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        return self._expression.content + self._subscript_postfix.content


@dataclass(frozen=True, init=False)
class MemberAccessPostfix(WordABC):
    _dot: Symbol
    _name: Word

    def __init__(self, dot: "Symbol", name: Word):
        object.__setattr__(self, "position", dot.position)
        object.__setattr__(self, "_dot", dot)
        object.__setattr__(self, "_name", name)

    @property
    def name(self) -> str:
        return self._name.content

    @property
    def content(self) -> str:
        return self._dot.content + self._name.content


@dataclass(frozen=True, init=False)
class MemberAccess(ExpressionABC):
    _expression: ExpressionABC
    _member_access_postfix: MemberAccessPostfix

    def __init__(self, expression: ExpressionABC, member_access_postfix: MemberAccessPostfix):
        object.__setattr__(self, "position", expression.position)
        object.__setattr__(self, "_expression", expression)
        object.__setattr__(self, "_member_access_postfix", member_access_postfix)

    @property
    def exp_type(self) -> ExpType:
        return ExpType.UNKNOWN

    @property
    def content(self) -> str:
        return self._expression.content + self._member_access_postfix.content
