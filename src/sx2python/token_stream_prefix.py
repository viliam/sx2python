from sx2python.enums import ReservedWordEnum
from sx2python.words.symbol import (
    BracketKind,
    CloseBracket,
    OpenBracket,
    Operator,
    OperatorKind,
    Separator,
    SeparatorKind,
)
from sx2python.words.word import Word


class TokenStreamPrefixMixin:
    def is_prefix_int(self) -> bool:
        token = self.peek_in_expression()
        return isinstance(token, Word) and token.content[:1].isdigit()

    def is_prefix_variable(self) -> bool:
        from sx2python.token_stream import InvalidToken

        token = self.peek_in_expression()
        if isinstance(token, Word):
            return (token.content[:1].isalpha() or token.content[:1] == "_") and not ReservedWordEnum.is_word(token.content)
        return isinstance(token, InvalidToken) and token.content == "_"

    def is_prefix_operator(self) -> bool:
        from sx2python.token_stream import InvalidToken

        token = self.peek_in_expression()
        if isinstance(token, Operator):
            return True
        if isinstance(token, Word) and token.content[:1] in ("a", "o"):
            return True
        return isinstance(token, InvalidToken) and any(
            kind.token.startswith(token.content) for kind in OperatorKind
        )

    def is_prefix_bracket_open(self) -> bool:
        token = self.peek_non_expression()
        return isinstance(token, OpenBracket) and token.kind == BracketKind.ROUND_OPEN

    def is_prefix_bracket_closed(self) -> bool:
        token = self.peek_non_expression()
        return isinstance(token, CloseBracket) and token.kind == BracketKind.ROUND_CLOSE

    def is_prefix_square_bracket_open(self) -> bool:
        token = self.peek_non_expression()
        return isinstance(token, OpenBracket) and token.kind == BracketKind.SQUARE_OPEN

    def is_prefix_square_bracket_closed(self) -> bool:
        token = self.peek_non_expression()
        return isinstance(token, CloseBracket) and token.kind == BracketKind.SQUARE_CLOSE

    def is_prefix_comma(self) -> bool:
        token = self.peek_in_expression()
        return isinstance(token, Separator) and token.kind == SeparatorKind.COMMA

    def is_prefix_command_postfix(self) -> bool:
        return self.is_prefix_bracket_open()

    def is_prefix_array_postfix(self) -> bool:
        return self.is_prefix_square_bracket_open()

    def is_prefix_member_access_postfix(self) -> bool:
        token = self.peek_non_expression()
        return isinstance(token, Separator) and token.kind == SeparatorKind.DOT

    def is_prefix_expression_delimiter(self) -> bool:
        token = self.peek_in_expression()
        return (
                isinstance(token, Separator)
                and token.kind in (
                    SeparatorKind.DOT,
                    SeparatorKind.COMMA,
                    SeparatorKind.COLON,
                )
        ) or (
                isinstance(token, CloseBracket)
                and token.kind in (
                    BracketKind.ROUND_CLOSE,
                    BracketKind.SQUARE_CLOSE,
                )
        )

    def is_prefix_colon(self) -> bool:
        token = self.peek_in_expression()
        return isinstance(token, Separator) and token.kind == SeparatorKind.COLON