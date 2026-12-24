from dataclasses import dataclass

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.position import Position
from sx2python.token_stream_prefix import TokenStreamPrefixMixin
from sx2python.words.symbol import Symbol
from sx2python.words.word import WordABC


@dataclass(frozen=True, init=False)
class LineBreak(Symbol):
    def __init__(self, position: Position):
        super().__init__(position, "\n")


@dataclass(frozen=True, init=False)
class Continuation(Symbol):
    def __init__(self, position: Position):
        super().__init__(position, "\\")


@dataclass(frozen=True, init=False)
class InvalidToken(Symbol):
    def __init__(self, position: Position, content: str):
        super().__init__(position, content)


@dataclass(frozen=True, init=False)
class EndOfInput(Symbol):
    def __init__(self, position: Position):
        super().__init__(position, "")


class TokenStream(TokenStreamPrefixMixin):
    def __init__(self, tokens: list[WordABC]):
        if not tokens or not isinstance(tokens[-1], EndOfInput):
            raise ValueError("Token stream must end with an EndOfInput token")

        self._tokens = tokens
        self._index = 0
        self._position = Position(0, 0)
        self._open_brackets = 0

    @property
    def position(self) -> Position:
        return self._position

    @property
    def tokens(self) -> tuple[WordABC, ...]:
        return tuple(self._tokens)

    def peek(self) -> WordABC:
        return self._tokens[self._index]

    def consume(self) -> WordABC:
        token = self.peek()
        ensure_not_end_of_file(token)

        self._index += 1
        if isinstance(token, LineBreak):
            self._position = Position(0, token.position.y + 1)
        else:
            self._position = Position(token.position.x + len(token.content), token.position.y)
        return token

    def peek_non_expression(self) -> WordABC:
        return self._tokens[self._next_non_expression_token_index()]

    def consume_non_expression(self) -> WordABC:
        token_index = self._next_non_expression_token_index()
        while self._index < token_index:
            self.consume()
        return self.consume()

    def peek_in_expression(self) -> WordABC:
        return self._tokens[self._next_expression_token_index()]

    def consume_in_expression(self) -> WordABC:
        token_index = self._next_expression_token_index()
        while self._index < token_index:
            self.consume()
        return self.consume()

    def increase_open_brackets(self) -> None:
        self._open_brackets += 1

    def decrease_open_brackets(self) -> None:
        self._open_brackets -= 1

    def is_end_of_file(self) -> bool:
        return isinstance(self.peek_non_expression(), EndOfInput)

    def _next_non_expression_token_index(self) -> int:
        index = self._index
        while isinstance(self._tokens[index], LineBreak):
            index += 1
        return index

    def _next_expression_token_index(self) -> int:
        index = self._index
        while True:
            token = self._tokens[index]
            if isinstance(token, Continuation):
                index += 1
                if isinstance(self._tokens[index], LineBreak):
                    index += 1
                continue

            if isinstance(token, LineBreak):
                if self._open_brackets == 0:
                    raise SxError.at(
                        token,
                        SxErrorType.EXPECTED_TOKEN,
                    )
                index += 1
                continue

            return index


def ensure_not_end_of_file(token) :
    if isinstance(token, EndOfInput):
        raise SxError.at(token, SxErrorType.END_OF_FILE)
