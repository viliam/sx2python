from collections.abc import Callable

from sx2python.enums import ReservedWordEnum, ReservedWordGroupEnum
from sx2python.words.symbol import BracketKind, DotKind, OperatorGroup, SeparatorKind

class PrefixMixin:
    def is_prefix_int(self) -> bool:
        return self.next_char_in_expression().isdigit()

    def is_prefix_letter(self) -> bool:
        return self.next_char_in_expression().isalpha() or self.next_char() == "_"

    def is_prefix_operator(self) -> bool:
        a = self.next_char_in_expression()
        return (
            OperatorGroup.COMPARISON.is_prefix(a)
            or OperatorGroup.ARITHMETIC.is_prefix(a)
            or OperatorGroup.ASSIGNMENT.is_prefix(a)
            or OperatorGroup.BOOLEAN.is_prefix(a)
        )

    def is_prefix_bracket_open(self) -> bool:
        a = self.next_char()
        return BracketKind.ROUND_OPEN.is_prefix(a)

    def is_prefix_bracket_closed(self) -> bool:
        a = self.next_char()
        return BracketKind.ROUND_CLOSE.is_prefix(a)

    def is_prefix_square_bracket_open(self) -> bool:
        a = self.next_char()
        return BracketKind.SQUARE_OPEN.is_prefix(a)

    def is_prefix_square_bracket_closed(self) -> bool:
        a = self.next_char()
        return BracketKind.SQUARE_CLOSE.is_prefix(a)

    def is_prefix_comma(self) -> bool:
        a = self.next_char_in_expression()
        return SeparatorKind.COMMA.is_prefix(a)

    def is_prefix_variable(self) -> bool:
        return self._is_named_prefix(lambda word: not ReservedWordEnum.is_word(word))

    def is_prefix_data_type(self) -> bool:
        return self._is_named_prefix(ReservedWordGroupEnum.DATA_TYPE.contains)

    def is_prefix_command(self) -> bool:
        return self._is_named_prefix(
            lambda word: not ReservedWordEnum.is_word(word)
            and (not self._is_valid_position(self.position.x, self.position.y) or self.is_prefix_bracket_open())
        )

    def is_prefix_array_postfix(self) -> bool:
        return self.is_prefix_square_bracket_open()

    def is_prefix_member_access_postfix(self) -> bool:
        a = self.next_char()
        return DotKind.DOT.is_prefix(a)

    def is_prefix_command_postfix(self) -> bool:
        return self.is_prefix_bracket_open()

    def _is_named_prefix(self, is_prefix: Callable[[str], bool]) -> bool:
        if not self.is_prefix_letter():
            return False

        position = self.position
        try:
            self.next_char_position()
            word = self.look_ahead()

            self.position = self.position.add_x(len(word))
            return is_prefix(word)
        finally:
            self.position = position
