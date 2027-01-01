from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.position import Position
from sx2python.token_stream_prefix import TokenStreamPrefixMixin
from sx2python.words.symbols import Symbol, SymbolGroup, SymbolKind
from sx2python.words.word import WordABC


@dataclass(frozen=True)
class LineBreak(WordABC):
    content: str = "\n"

    @property
    def content_debug(self) -> str:
        return f"LineBreak[ {self.content!r} ]"


@dataclass(frozen=True)
class Continuation(WordABC):
    content: str = "\\"

    @property
    def content_debug(self) -> str:
        return f"Continuation[ {self.content!r} ]"


@dataclass(frozen=True)
class InvalidToken(WordABC):
    content: str = ""

    @property
    def content_debug(self) -> str:
        return f"InvalidToken[ {self.content!r} ]"


@dataclass(frozen=True)
class EndOfInput(WordABC):
    content: str = ""

    @property
    def content_debug(self) -> str:
        return f"EndOfInput[ {self.content!r} ]"


class TokenStream(TokenStreamPrefixMixin):
    def __init__(self, tokens: list[WordABC]):
        if not tokens or not isinstance(tokens[-1], EndOfInput):
            raise ValueError("Token stream must end with an EndOfInput token")

        self._tokens = tokens
        self._index = 0
        self._position = Position(0, 0)
        self._open_brackets = 0

    @contextmanager
    def lookahead(self) -> Iterator["TokenStream"]:
        saved_index = self._index
        try:
            yield self
        finally:
            self._index = saved_index

    @property
    def position(self) -> Position:
        return self._position

    @property
    def tokens(self) -> tuple[WordABC, ...]:
        return tuple(self._tokens)

    def end_of_line(self) -> str:
        return "".join( t.content for t in self._tokens[self._index:])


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

    def consume_symbol(self, symbol_kind: SymbolKind) -> Symbol:
        token = self.peek()
        ensure_not_end_of_file(token)
        if not isinstance(token, Symbol) or token.symbol_kind != symbol_kind :
            raise SxError.at(token, SxErrorType.EXPECTED_SYMBOL, f"Expected symbol '{symbol_kind}'")
        self._index += 1
        return Symbol(token.position, symbol_kind)

    def consume_symbol_by_group(self, symbol_group: SymbolGroup) -> Symbol:
        token = self.peek()
        ensure_not_end_of_file(token)

        if not SymbolKind.is_known_token(symbol_group, token.content)  :
            raise SxError.at(token, SxErrorType.EXPECTED_SYMBOL, f"Expected symbol '{symbol_group}'")

        self._index += 1
        return Symbol(token.position, SymbolKind.get_symbol(token.content))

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
