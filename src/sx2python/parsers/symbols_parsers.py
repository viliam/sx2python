# from abc import ABC
# from typing import ClassVar, TypeVar, cast
#
# from sx2python.common import SxError
# from sx2python.enums import SxErrorType
# from sx2python.parsers.parser import SxParser
# from sx2python.position import Position
# from sx2python.token_stream import TokenStream, ensure_not_end_of_file
#
# from sx2python.words.word import Word, WordABC
#
# E = TypeVar("E", bound=Symbol)
#
#
# class SymbolAbstractParser(SxParser[E], ABC):
#     symbols: ClassVar[set[SymbolKind]]
#     exception_type: ClassVar[SxErrorType]
#
#     def _peek_token(self, tokens: TokenStream) -> WordABC:
#         return tokens.peek_non_expression()
#
#     def _consume_token(self, tokens: TokenStream) -> WordABC:
#         return tokens.consume_non_expression()
#
#     def _kind_for(self, token: WordABC) -> SymbolKind | None:
#         return getattr(token, "kind", None)
#
#     def read(self, tokens: TokenStream) -> E:
#         token = self._peek_token(tokens)
#         ensure_not_end_of_file(token)
#
#         kind = self._kind_for(token)
#         if kind not in self.symbols:
#             raise SxError.at_position(token.position, self.exception_type)
#
#         consumed = self._consume_token(tokens)
#         if isinstance(consumed, Symbol):
#             return cast(E, consumed)
#         return self.create(consumed.position, kind)
#
#     def create(self, position: Position, kind: SymbolKind) -> E:
#         raise NotImplementedError
#
#
# class BracketParser(SymbolAbstractParser[Bracket]):
#
#     symbols = set(BracketKind)
#     exception_type = SxErrorType.EXPECTED_BRACKET
#
#     def create(self, position: Position, kind: SymbolKind) -> Bracket:
#         match kind:
#             case BracketKind.ROUND_OPEN | BracketKind.SQUARE_OPEN | BracketKind.CURLY_OPEN:
#                 return OpenBracket(position, kind)
#             case BracketKind.ROUND_CLOSE | BracketKind.SQUARE_CLOSE | BracketKind.CURLY_CLOSE:
#                 return CloseBracket(position, kind)
#             case _:
#                 raise SxError.at_position(position, self.exception_type)
#
#
# class OperatorExpressionParser(SymbolAbstractParser[Operator]):
#
#     symbols = set(OperatorKind)
#     exception_type = SxErrorType.EXPECTED_OPERATOR
#
#     def _peek_token(self, tokens: TokenStream) -> WordABC:
#         return tokens.peek_in_expression()
#
#     def _consume_token(self, tokens: TokenStream) -> WordABC:
#         return tokens.consume_in_expression()
#
#     def _kind_for(self, token: WordABC) -> SymbolKind | None:
#         if isinstance(token, Word):
#             match token.content:
#                 case "and":
#                     return OperatorKind.AND
#                 case "or":
#                     return OperatorKind.OR
#                 case _:
#                     return None
#         return super()._kind_for(token)
#
#     def create(self, position: Position, kind: SymbolKind) -> Operator:
#         return Operator(position, kind)
#
#
# class CommaParser(SymbolAbstractParser[Separator]):
#
#     symbols = {SeparatorKind.COMMA}
#     exception_type = SxErrorType.EXPECTED_TOKEN
#
#     def create(self, position: Position, kind: SymbolKind) -> Separator:
#         return Separator(position, kind)
#
#
# class SquareBracketParser(SymbolAbstractParser[Bracket]):
#
#     symbols = {BracketKind.SQUARE_OPEN, BracketKind.SQUARE_CLOSE}
#     exception_type = SxErrorType.EXPECTED_BRACKET
#
#     def create(self, position: Position, kind: SymbolKind) -> Bracket:
#         match kind:
#             case BracketKind.SQUARE_OPEN:
#                 return OpenBracket(position, kind)
#             case BracketKind.SQUARE_CLOSE:
#                 return CloseBracket(position, kind)
#             case _:
#                 raise SxError.at_position(position, self.exception_type)
#
#
# class DotParser(SymbolAbstractParser[Separator]):
#
#     symbols = {SeparatorKind.DOT}
#     exception_type = SxErrorType.EXPECTED_TOKEN
#
#     def create(self, position: Position, kind: SymbolKind) -> Separator:
#         return Separator(position, kind)
#
#
# class ColonParser(SymbolAbstractParser[Separator]):
#
#     symbols = {SeparatorKind.COLON}
#     exception_type = SxErrorType.EXPECTED_TOKEN
#
#     def create(self, position: Position, kind: SymbolKind) -> Separator:
#         return Separator(position, kind)
#
#
# class AssignmentSymbolParser(SymbolAbstractParser[Operator]):
#
#     symbols = {OperatorKind.ASSIGN}
#     exception_type = SxErrorType.EXPECTED_OP_ASSIGNMENT
#
#     def create(self, position: Position, kind: SymbolKind) -> Operator:
#         return Operator(position, kind)
#
