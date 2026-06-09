from abc import ABC
from typing import ClassVar, TypeVar

from sx2python.common import SxError
from sx2python.enums import SxErrorType, SymbolEnum, SymbolGroupEnum
from sx2python.parsers.parser import SxParser
from sx2python.position import Position
from sx2python.text import Text
from sx2python.words.symbol import Bracket, OpAssignment, Operator, Symbol

E = TypeVar("E", bound=Symbol)


class SymbolAbstractParser(SxParser[E], ABC):
    symbol_group: ClassVar[SymbolGroupEnum]
    symbol_type: ClassVar[type[E]]
    exception_type: ClassVar[SxErrorType]

    def _next_char_position(self, text: Text):
        return text.next_char_position()

    def read(self, text: Text) -> E:
        try:
            position = self._next_char_position(text)
            s_symbol = self._take_symbol(text)
            e_symbol = SymbolEnum.make_symbol(s_symbol)
            return self.create(position, e_symbol)
        except SxError as ex:
            raise SxError.create(ex.typ, text.position, text.line) from ex

    def create(self, position: Position, enum: SymbolEnum | None) -> E:
        if enum is None:
            raise SxError.create(self.exception_type, position, "")
        return self.symbol_type(position, enum)

    def _take_symbol(self, text: Text) -> str:
        s = text.take_end_of_line()
        # Sort symbols by length in descending order to find the longest match first.
        symbols = sorted(self.symbol_group.members, key=lambda symbol: len(symbol.value), reverse=True)

        for sym in symbols:
            if s.startswith(sym):
                text.position = text.position.add_x(len(sym))
                return sym.value

        raise SxError.create(self.exception_type, text.position, text.line)


class BracketParser(SymbolAbstractParser[Bracket]):
    _instance = None
    symbol_group = SymbolGroupEnum.BRACKET
    symbol_type = Bracket
    exception_type = SxErrorType.EXPECTED_BRACKET


class OperatorExpressionParser(SymbolAbstractParser[Operator]):
    _instance = None
    symbol_group = SymbolGroupEnum.OP_EXP
    symbol_type = Operator
    exception_type = SxErrorType.EXPECTED_OPERATOR

    def _next_char_position(self, text: Text):
        return text.next_char_position_in_expression()


class CommaParser(SymbolAbstractParser[Symbol]):
    _instance = None
    symbol_group = SymbolGroupEnum.COMMAS
    symbol_type = Symbol
    exception_type = SxErrorType.EXPECTED_TOKEN


class SquareBracketParser(SymbolAbstractParser[Bracket]):
    _instance = None
    symbol_group = SymbolGroupEnum.SQUARE_BRACKET
    symbol_type = Bracket
    exception_type = SxErrorType.EXPECTED_BRACKET


class DotParser(SymbolAbstractParser[Symbol]):
    _instance = None
    symbol_group = SymbolGroupEnum.DOT
    symbol_type = Symbol
    exception_type = SxErrorType.EXPECTED_TOKEN


class AssignmentParser(SymbolAbstractParser[OpAssignment]):
    _instance = None
    symbol_group = SymbolGroupEnum.OP_ASSIGNMENT
    symbol_type = OpAssignment
    exception_type = SxErrorType.EXPECTED_OP_ASSIGNMENT

