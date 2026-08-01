from collections.abc import Callable

from sx2python.common import SxError
from sx2python.enums import ReservedWordEnum, ReservedWordGroupEnum, SxErrorType
from sx2python.words.symbol import BracketKind, DotKind, OperatorGroup, SeparatorKind
from sx2python.position import Position


class Text:
    """holds the text to analyze and provide basic functions to read it"""

    def __init__(self, lines: list[str]):
        self._lines = lines
        self._position = Position(0, 0)
        self._open_brackets = 0

    @property
    def position(self):
        return self._position

    @position.setter
    def position(self, value):
        self._position = value

    @property
    def line(self):
        return self._lines[self._position.y]

    def line_at(self, row: int) -> str:
        return self._lines[row] if 0 <= row < len(self._lines) else ""

    def next_char_position(self):
        y = self.position.y
        x = self.position.x

        while 0 <= y < len(self._lines):
            offset = self._next_char_position_at_line(x, y)

            if offset != -1:
                self.position = Position(x + offset, y)
                return self.position

            y += 1
            x = 0

        return None

    def _next_char_position_at_line(self, x: int, y: int) -> int:
        tail = self._lines[y][x:]
        offset = next(
            (i for i, char in enumerate(tail) if not char.isspace()),
            -1
        )
        return offset

    def next_char_position_in_expression(self) -> Position | None:
        """Move cursor to the next non-whitespace character inside an expression."""
        x = self._position.x

        for y, line in enumerate(self._lines[self._position.y:], start=self._position.y):
            tail = line[x:].lstrip()

            if not tail:
                self._ensure_expression_can_continue(y)
                x = 0
                continue

            if tail == "\\":
                x = 0
                continue

            offset = self._next_char_position_at_line(x, y)
            if offset != -1:
                self.position = Position(x + offset, y)
                return self.position

        return None

    def _ensure_expression_can_continue(self, line_index: int) -> None:
        if self._open_brackets == 0:
            raise SxError(
                SxErrorType.EXPECTED_TOKEN,
                self._lines[line_index],
                self._position,
            )


    def _is_valid_position(self, x: int, y: int) -> bool:
        if y < 0 or y >= len(self._lines):
            return False
        return not (x < 0 or x >= len(self._lines[y]))

    def next_char_in_expression(self):
        return self._next_char(self.next_char_position_in_expression)

    def next_char(self) -> str:
        return self._next_char(self.next_char_position)

    def _next_char(self, lambda_next_char: Callable[[], Position]) -> str:
        """Move position to the next character, read that character, and return a position"""
        actual = self._position
        lambda_next_char()
        self.ensure_not_eof()

        x, y = self._position.x, self._position.y
        p = self._lines[y][x]  # take a look and
        self._position = actual  # move position back
        return p

    # reads a word from the text without moving the position
    def look_ahead(self) -> str:
        line = self.line
        x = self.position.x
        end_x = Text._find_end_of_word(line, x)
        return line[x:end_x] if x < end_x else ""

    @staticmethod
    def _find_end_of_word(line: str, x: int) -> int:
        return next((i for i, ch in enumerate(line[x:], start=x) if not ch.isalnum()), len(line))

    def increase_open_brackets(self):
        self._open_brackets += 1

    def decrease_open_brackets(self):
        self._open_brackets -= 1

    def take_end_of_line(self) -> str:
        self.ensure_not_eof()
        x, y = self.position.x, self.position.y
        return self._lines[y][x:]

    def is_end_of_file(self) -> bool:
        position = self.position
        try:
            return self.next_char_position() is None
        finally:
            self.position = position

    def ensure_not_eof(self):
        if self.is_end_of_file():
            raise SxError.create_no_msg(SxErrorType.END_OF_FILE, self.position)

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
