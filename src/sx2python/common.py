from sx2python.enums import SxErrorType
from sx2python.position import Position


class SxError(Exception):
    def __init__(self, typ: SxErrorType, message: str, position: Position):
        super().__init__(message)
        self._typ = typ
        self._position = position

    @property
    def typ(self) -> SxErrorType:
        return self._typ

    @staticmethod
    def at(text: "Text", typ: SxErrorType, message: str | None = None) -> "SxError":
        """Create an error at the current position in the texts."""
        return SxError.at_position(text.position, typ, text.line, message)

    @staticmethod
    def at_position(position: Position, typ: SxErrorType, line: str = "", message: str | None = None) -> "SxError":
        """Creates an error at a specific position with an optional line context."""
        if message is None:
            message = SxError._make_message(typ, position, line)
        return SxError(typ, message, position)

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


