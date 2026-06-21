from abc import ABC
from typing import ClassVar, TypeVar

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.parsers.parser import SxParser
from sx2python.position import Position
from sx2python.text import Text
from sx2python.words.symbol import (
    Bracket,
    BracketKind,
    CloseBracket,
    Dot,
    DotKind,
    OpenBracket,
    Operator,
    OperatorKind,
    Separator,
    SeparatorKind,
    Symbol,
    SymbolKind,
)

E = TypeVar("E", bound=Symbol)
K = TypeVar("K", bound=SymbolKind)


class SymbolAbstractParser(SxParser[E], ABC):
    symbols: ClassVar[set[SymbolKind]]
    exception_type: ClassVar[SxErrorType]

    def _next_char_position(self, text: Text):
        return text.next_char_position()

    def read(self, text: Text) -> E:
        try:
            position = self._next_char_position(text)
            kind = self._take_symbol(text)
            return self.create(position, kind)
        except SxError as ex:
            raise SxError.create(ex.typ, text.position, text.line) from ex

    def create(self, position: Position, kind: SymbolKind) -> E:
        raise NotImplementedError

    def _take_symbol(self, text: Text) -> SymbolKind:
        s = text.take_end_of_line()
        symbols_sorted = sorted(self.symbols, key=lambda sk: len(sk.token), reverse=True)

        for sk in symbols_sorted:
            if s.startswith(sk.token):
                text.position = text.position.add_x(len(sk.token))
                return sk

        raise SxError.create(self.exception_type, text.position, text.line)


class BracketParser(SymbolAbstractParser[Bracket]):
    _instance = None
    symbols = set(BracketKind)
    exception_type = SxErrorType.EXPECTED_BRACKET

    def create(self, position: Position, kind: SymbolKind) -> Bracket:
        match kind:
            case BracketKind.ROUND_OPEN | BracketKind.SQUARE_OPEN | BracketKind.CURLY_OPEN:
                return OpenBracket(position, kind)
            case BracketKind.ROUND_CLOSE | BracketKind.SQUARE_CLOSE | BracketKind.CURLY_CLOSE:
                return CloseBracket(position, kind)
            case _:
                raise SxError.create(self.exception_type, position, "")


class OperatorExpressionParser(SymbolAbstractParser[Operator]):
    _instance = None
    symbols = set(OperatorKind)
    exception_type = SxErrorType.EXPECTED_OPERATOR

    def _next_char_position(self, text: Text):
        return text.next_char_position_in_expression()

    def create(self, position: Position, kind: SymbolKind) -> Operator:
        return Operator(position, kind)


class CommaParser(SymbolAbstractParser[Separator]):
    _instance = None
    symbols = {SeparatorKind.COMMA}
    exception_type = SxErrorType.EXPECTED_TOKEN

    def create(self, position: Position, kind: SymbolKind) -> Separator:
        return Separator(position, kind)


class SquareBracketParser(SymbolAbstractParser[Bracket]):
    _instance = None
    symbols = {BracketKind.SQUARE_OPEN, BracketKind.SQUARE_CLOSE}
    exception_type = SxErrorType.EXPECTED_BRACKET

    def create(self, position: Position, kind: SymbolKind) -> Bracket:
        match kind:
            case BracketKind.SQUARE_OPEN:
                return OpenBracket(position, kind)
            case BracketKind.SQUARE_CLOSE:
                return CloseBracket(position, kind)
            case _:
                raise SxError.create(self.exception_type, position, "")


class DotParser(SymbolAbstractParser[Dot]):
    _instance = None
    symbols = set(DotKind)
    exception_type = SxErrorType.EXPECTED_TOKEN

    def create(self, position: Position, kind: SymbolKind) -> Dot:
        return Dot(position, kind)


class AssignmentParser(SymbolAbstractParser[Operator]):
    _instance = None
    symbols = {OperatorKind.ASSIGN}
    exception_type = SxErrorType.EXPECTED_OP_ASSIGNMENT

    def create(self, position: Position, kind: SymbolKind) -> Operator:
        return Operator(position, kind)

