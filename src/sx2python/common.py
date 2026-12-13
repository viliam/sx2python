
from sx2python.enums import SxErrorType
from sx2python.position import Position
from sx2python.words.word import WordABC


class SxError(Exception):
    def __init__(self, typ: SxErrorType, message: str, position: Position):
        super().__init__(message)
        self._typ = typ
        self._position = position
        self._source_line: str | None = None
        self._custom_message = True

    @property
    def typ(self) -> SxErrorType:
        return self._typ

    @property
    def position(self) -> Position:
        return self._position

    @property
    def source_line(self) -> str | None:
        return self._source_line

    def set_source_line(self, source_line: str | None) -> None:
        self._source_line = source_line
        if not self._custom_message:
            self.args = (self._make_message(self._typ, self._position, source_line or ""),)

    @staticmethod
    def at(token: WordABC, typ: SxErrorType, message: str | None = None) -> "SxError":
        """Create an error at the current position in the texts."""
        return SxError.at_position(token.position, typ,message = message)

    @staticmethod
    def at_position(
        position: Position,
        typ: SxErrorType,
        line: str | None = None,
        message: str | None = None,
    ) -> "SxError":
        """Creates an error at a specific position with an optional line context."""
        custom_message = message is not None
        if message is None:
            message = SxError._make_message(typ, position, line or "")
        error = SxError(typ, message, position)
        error._source_line = line
        error._custom_message = custom_message
        return error

    @staticmethod
    def _make_message(typ: SxErrorType, position: Position, line: str) -> str:
        if not line:
            return f"{typ.name} na pozícii {position}"

        col = position.x
        a_char = line[col] if len(line) > col else " "

        return f"{typ.name}  : {line}    \n char = {a_char}"

    def __str__(self) -> str:
        base = super().__str__()
        if self._position is not None:
            return f"{base}  \n row = {self._position.y} ,   column = {self._position.x}"
        return base


