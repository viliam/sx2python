from sx2python.enums import ReservedWordEnum
from sx2python.words.symbols import SymbolGroup, SymbolKind, Symbol
from sx2python.words.word import Word


class TokenStreamPrefixMixin:
    def is_prefix_int(self) -> bool:
        token = self.peek_in_expression()
        return isinstance(token, Word) and token.content[:1].isdigit()

    def is_prefix_variable(self) -> bool:
        from sx2python.token_stream import InvalidToken

        token = self.peek_in_expression()
        if isinstance(token, Word):
            is_identifier = token.content[:1].isalpha() or token.content[:1] == "_"
            return is_identifier and not ReservedWordEnum.is_word(token.content)
        return isinstance(token, InvalidToken) and token.content == "_"

    def is_prefix_operator(self) -> bool:
        token = self.peek_in_expression()
        return  isinstance(token, Symbol) and token.symbol_kind.symbol_group == SymbolGroup.OPERATOR

    def is_prefix_assignment(self) -> bool:
        token = self.peek_in_expression()
        return  isinstance(token, Symbol) and token.symbol_kind.symbol_group == SymbolGroup.ASSIGNMENT

    def is_prefix_star(self) -> bool:
        token = self.peek_in_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.TIMES


    def is_prefix_bracket_open(self) -> bool:
        token = self.peek_non_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.ROUND_OPEN

    def is_prefix_bracket_closed(self) -> bool:
        token = self.peek_non_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.ROUND_CLOSE

    def is_prefix_square_bracket_open(self) -> bool:
        token = self.peek_non_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.SQUARE_OPEN

    def is_prefix_square_bracket_closed(self) -> bool:
        token = self.peek_non_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.SQUARE_CLOSE

    def is_prefix_comma(self) -> bool:
        token = self.peek_in_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.COMMA

    def is_prefix_command_postfix(self) -> bool:
        return self.is_prefix_bracket_open()

    def is_prefix_array_postfix(self) -> bool:
        return self.is_prefix_square_bracket_open()

    def is_prefix_member_access_postfix(self) -> bool:
        token = self.peek_non_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.DOT

    def is_prefix_expression_delimiter(self) -> bool:
        token = self.peek_in_expression()
        return (
            isinstance(token, Symbol) and
            token.symbol_kind in (
                SymbolKind.ROUND_CLOSE,
                SymbolKind.SQUARE_CLOSE,
                SymbolKind.COMMA,
                SymbolKind.DOT,
                SymbolKind.COLON
            )
        )

    def is_prefix_sequence_delimiter(self) -> bool:
        token = self.peek_in_expression()
        return (
                isinstance(token, Symbol) and
                token.symbol_kind in (
                    SymbolKind.ROUND_CLOSE,
                    SymbolKind.SQUARE_CLOSE,
                )
        )


    def is_prefix_colon(self) -> bool:
        token = self.peek_in_expression()
        return  isinstance(token, Symbol) and token.symbol_kind == SymbolKind.COLON