from collections.abc import Sequence

from sx2python.position import Position
from sx2python.token_stream import Continuation, EndOfInput, InvalidToken, LineBreak, TokenStream
from sx2python.words.symbol import (
    BracketKind,
    CloseBracket,
    Dot,
    DotKind,
    OpenBracket,
    Operator,
    OperatorKind,
    Separator,
    SeparatorKind,
    Symbol,
)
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

    # - **19:** Prijíma zoznam riadkov `lines` a vracia `TokenStream`.
# - **20:** Vytvorí kópiu vstupných riadkov.
# - **21:** Pripraví prázdny zoznam tokenov.
# - **23:** Postupne prechádza riadky aj s ich indexom `row`.
# - **24:** Odstráni koncové znaky nového riadka.
# - **25:** Rozdelí riadok na tokeny a pridá ich do zoznamu.
# - **26–27:** Medzi riadky vloží token `LineBreak` s pozíciou na konci riadka.
# - **29–31:** Pri neprázdnom vstupe určí pozíciu konca za posledným riadkom.
# - **32–33:** Pri prázdnom vstupe nastaví pozíciu konca na `(0, 0)`.
# - **34:** Pridá token konca vstupu `EndOfInput`.
# - **35:** Vráti tokenový prúd spolu s pôvodnými riadkami.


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
            if char.isalnum():
                end = index + 1
                while end < len(line) and line[end].isalnum():
                    end += 1
                tokens.append(Word(position, line[index:end]))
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


# - **45:** Prijíma riadok `line` a jeho číslo `row`; vracia zoznam tokenov.
# - **46:** Vytvorí prázdny zoznam tokenov.
# - **47:** Nastaví index prvého znaku na `0`.
# - **49:** Opakuje spracovanie, kým nedosiahne koniec riadka.
# - **50:** Načíta aktuálny znak.
# - **51–53:** Ak je znak biely znak, preskočí ho a pokračuje ďalším znakom.
# - **55:** Vytvorí pozíciu aktuálneho znaku.
# - **56:** Ak je znak písmeno alebo číslica, začína slovo.
# - **57:** Nastaví predbežný koniec slova za aktuálny znak.
# - **58–59:** Posúva koniec, kým nasledujú písmená alebo číslice.
# - **60:** Vytvorí token `Word` z nájdeného úseku a pridá ho do zoznamu.
# - **61–62:** Posunie index za slovo a pokračuje v cykle.
# - **64:** Ak je znak `\` posledným znakom riadka:
# - **65:** Pridá token pokračovania `Continuation`.
# - **66:** Ukončí cyklus.
# - **68:** Pokúsi sa na aktuálnej pozícii rozpoznať symbol.
# - **69–71:** Ak symbol nerozpozná, pridá `InvalidToken` a posunie sa o jeden znak.
# - **72–74:** Inak pridá rozpoznaný symbol a posunie sa o jeho dĺžku.
# - **76:** Vráti zoznam tokenov.

    @staticmethod
    def _symbol_at(line: str, index: int, position: Position) -> Symbol | None:
        for kind in sorted(OperatorKind, key=lambda operator: len(operator.token), reverse=True):
            if kind in (OperatorKind.AND, OperatorKind.OR):
                continue
            if line.startswith(kind.token, index):
                return Operator(position, kind)

        for kind in sorted(BracketKind, key=lambda bracket: len(bracket.token), reverse=True):
            if line.startswith(kind.token, index):
                if kind in (BracketKind.ROUND_OPEN, BracketKind.CURLY_OPEN, BracketKind.SQUARE_OPEN):
                    return OpenBracket(position, kind)
                return CloseBracket(position, kind)

        for kind in SeparatorKind:
            if line.startswith(kind.token, index):
                return Separator(position, kind)

        for kind in DotKind:
            if line.startswith(kind.token, index):
                return Dot(position, kind)

        return None

# - **78–79:** Statická metóda prijíma riadok, index znaku a jeho pozíciu. Vracia symbol alebo `None`.
# - **80:** Prechádza operátory od najdlhšieho po najkratší.
# - **81–82:** Preskočí slovné operátory `and` a `or`; lexer ich spracúva ako slová.
# - **83–84:** Ak sa na danom indexe začína operátor, vráti `Operator`.
# - **86–87:** Podobne hľadá zodpovedajúcu zátvorku.
# - **88–90:** Vráti `OpenBracket` alebo `CloseBracket` podľa jej druhu.
# - **92–94:** Hľadá oddeľovač a pri zhode vráti `Separator`.
# - **96–98:** Hľadá bodku a pri zhode vráti `Dot`.
# - **100:** Ak nič nerozpoznala, vráti `None`.