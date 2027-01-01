from collections.abc import Sequence

from sx2python.position import Position
from sx2python.token_stream import Continuation, EndOfInput, InvalidToken, LineBreak, TokenStream
from sx2python.words.symbols import Symbol, SymbolKind
from sx2python.words.word import Word


class Lexer:
    def tokenize(self, lines: Sequence[str]) -> TokenStream:
        tokens = []

        for row, source_line in enumerate(lines):
            line = Lexer._without_line_ending(source_line)
            tokens.extend(self._tokenize_line(line, row))
            if row < len(lines) - 1: #not eof
                tokens.append(LineBreak(Position(len(line), row)))

        end_position = self._end_position(lines)
        tokens.append(EndOfInput(end_position))
        return TokenStream(tokens)

    @staticmethod
    def _end_position(source_lines: Sequence[str]) -> Position:
        if source_lines:
            last_line = Lexer._without_line_ending(source_lines[-1])
            return Position(len(last_line), len(source_lines) - 1)

        return Position(0, 0)

    @staticmethod
    def _without_line_ending(line: str) -> str:
        if line.endswith("\r\n"):
            return line[:-2]
        if line.endswith(("\r", "\n")):
            return line[:-1]
        return line

    def _tokenize_line(self, line: str, row: int) -> list[Word | Symbol]:
        tokens: list[Word | Symbol] = []
        index = 0

        while index < len(line):
            char = line[index]
            if char.isspace():
                index += 1
                continue

            position = Position(index, row)
            if char.isalnum() or char == "_":
                end = index + 1
                while end < len(line) and (line[end].isalnum() or line[end] == "_"):
                    end += 1

                the_word  = line[index:end]
                if SymbolKind.is_know(the_word) :
                    symbol = SymbolKind.get_symbol(the_word)
                    tokens.append(Symbol(position, symbol))
                else :
                    tokens.append(Word(position, the_word))

                index = end
                continue

            if char == "\\" and line[index:] == "\\":
                tokens.append(Continuation(position))
                break

            symbol = self._symbol_at(line, index, position)
            if symbol is None:
                tokens.append(InvalidToken(position, char))
                index += 1
            else:
                tokens.append(symbol)
                index += len(symbol.content)

        return tokens

    @staticmethod
    def _symbol_at(line: str, index: int, position: Position) -> Symbol | None:
        for kind in sorted(SymbolKind, key=lambda symbol_kind: len(symbol_kind.token), reverse=True):
            if line.startswith(kind.token, index):
                return Symbol(position, kind)

        return None