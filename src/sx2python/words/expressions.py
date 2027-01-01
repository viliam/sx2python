from abc import ABC
from dataclasses import dataclass

from sx2python.words.symbols import Symbol
from sx2python.words.word import Word, WordABC


@dataclass(frozen=True)
class ExpressionABC(WordABC, ABC):
    pass
    # @property
    # @abstractmethod
    # def exp_type(self) -> ExpType: ...

    # @abstractmethod
    # def visit(self, visitor):
    #     pass

@dataclass(frozen=True)
class WordExpressionABC(ExpressionABC, ABC):
    pass

@dataclass(frozen=True)
class Variable(WordExpressionABC):

    word: Word

    @property
    def content(self) -> str:
        return self.word.content

    @property
    def content_debug(self) -> str:
        return f"Variable[ {self.word.content_debug} ]"


@dataclass(frozen=True)
class Parameters(WordABC):
    parameters: tuple[ExpressionABC, ...]

    @property
    def content(self) -> str:
        return ",".join(p.content for p in self.parameters)

    @property
    def content_debug(self) -> str:
        c = ",".join(p.content_debug for p in self.parameters)

        return f"Parameters[ {c} ]"


@dataclass(frozen=True)
class CommandPostfix(WordABC):
    parameters: Parameters

    @property
    def content(self) -> str:
        return  f"({self.parameters.content})"

    @property
    def content_debug(self) -> str:
        return f"CommandPostfix[ {self.parameters.content_debug} ]"


@dataclass(frozen=True)
class Command(ExpressionABC):
    expression: ExpressionABC
    command_postfix: CommandPostfix

    @property
    def content(self) -> str:
        return self.expression.content + self.command_postfix.content

    @property
    def content_debug(self) -> str:
        return f"Command[ {self.expression.content_debug}, {self.command_postfix.content_debug} ]"



@dataclass(frozen=True)
class Integer(WordExpressionABC):
    integer: int

    @property
    def content(self) -> str:
        return str(self.integer)

    @property
    def content_debug(self) -> str:
        return f"Integer[ {self.integer} ]"


@dataclass(frozen=True)
class Expression(ExpressionABC):
    v1: ExpressionABC
    op: Symbol
    v2: ExpressionABC

    @property
    def content(self) -> str:
        return self.v1.content + self.op.content + self.v2.content

    @property
    def content_debug(self) -> str:
        return f"Expression[ {self.v1.content_debug}, {self.op.content_debug}, {self.v2.content_debug} ]"


@dataclass(frozen=True)
class BracketExpression(ExpressionABC):
    expression: ExpressionABC

    @property
    def content(self) -> str:
        return f"({self.expression.content})"

    @property
    def content_debug(self) -> str:
        return f"BracketExpression[ {self.expression.content_debug} ]"

@dataclass(frozen=True)
class SubscriptABC(WordABC, ABC):
    pass

@dataclass(frozen=True)
class IndexSubscript(SubscriptABC):
    expression: ExpressionABC

    @property
    def content(self) -> str:
        return self.expression.content

    @property
    def content_debug(self) -> str:
        return f"IndexSubscript[ {self.expression.content_debug} ]"


@dataclass(frozen=True)
class SliceSubscript(SubscriptABC):
    start: ExpressionABC | None
    stop: ExpressionABC | None
    step: ExpressionABC | None

    @property
    def content(self) -> str:
        start = "" if self.start is None else self.start.content
        stop = "" if self.stop is None else self.stop.content

        if self.step is None:
            return f"{start}:{stop}"

        step = self.step.content
        return f"{start}:{stop}:{step}"

    @property
    def content_debug(self) -> str:
        start = "None" if self.start is None else self.start.content_debug
        stop = "None" if self.stop is None else self.stop.content_debug
        step = "None" if self.step is None else self.step.content_debug
        return f"SliceSubscript[ start={start}, stop={stop}, step={step} ]"


@dataclass(frozen=True)
class SubscriptPostfix(ExpressionABC):
    elements: tuple[SubscriptABC, ...]

    @property
    def content(self) -> str:
        elements_str = ",".join(e.content for e in self.elements)
        return f"[{elements_str}]"

    @property
    def content_debug(self) -> str:
        elements = ",".join(element.content_debug for element in self.elements)
        return f"SubscriptPostfix[ {elements} ]"


@dataclass(frozen=True)
class Subscript(ExpressionABC):
    expression: ExpressionABC
    subscript_postfix: SubscriptPostfix

    @property
    def content(self) -> str:
        return self.expression.content + self.subscript_postfix.content

    @property
    def content_debug(self) -> str:
        return f"Subscript[ {self.expression.content_debug}, {self.subscript_postfix.content_debug} ]"


@dataclass(frozen=True)
class MemberAccessPostfix(WordABC):
    name: Word

    @property
    def content(self) -> str:
        return self.name.content

    @property
    def content_debug(self) -> str:
        return f"MemberAccessPostfix[ {self.name.content_debug} ]"


@dataclass(frozen=True)
class MemberAccess(ExpressionABC):
    expression: ExpressionABC
    member_access_postfix: MemberAccessPostfix

    @property
    def content(self) -> str:
        return f"{self.expression.content}.{self.member_access_postfix.content}"

    @property
    def content_debug(self) -> str:
        return f"MemberAccess[ {self.expression.content_debug}, {self.member_access_postfix.content_debug} ]"


@dataclass(frozen=True)
class SequenceExpressionABC(ExpressionABC, ABC):
    elements: tuple[ExpressionABC, ...]


@dataclass(frozen=True)
class TupleExpression(SequenceExpressionABC):

    @property
    def content(self) -> str:
        c = ",".join(e.content for e in self.elements)
        return f"({c},)" if len(self.elements) == 1 else f"({c})"

    @property
    def content_debug(self) -> str:
        elements = ",".join(element.content_debug for element in self.elements)
        return f"TupleExpression[ {elements} ]"


@dataclass(frozen=True)
class ListExpression(SequenceExpressionABC):

    @property
    def content(self) -> str:
        c = ",".join(e.content for e in self.elements)
        return f"[{c}]"

    @property
    def content_debug(self) -> str:
        elements = ",".join(element.content_debug for element in self.elements)
        return f"ListExpression[ {elements} ]"