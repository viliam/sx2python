from sx2python.parsers.expression_parsers import ExpressionParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.word_parser import WordParser
from sx2python.token_stream import TokenStream
from sx2python.words.statements.assignment import Assignment, NameTarget, TargetABC
from sx2python.words.symbols import SymbolKind


class AssignmentParser(SxParser[Assignment]):
    def read(self, tokens: TokenStream) -> Assignment:
        # TODO nacitaj slovo ako NameTarget + '=" + expression
        augmented_assign = False
        with tokens.lookahead() as la:
            target = TargetParser().read(tokens)
            augmented_assign = tokens.is_prefix_operator()

        tokens.consume_symbol(SymbolKind.ASSIGN)
        expression = ExpressionParser().read(tokens)
        # return Assignment(word.position, NameTarget(word), op_assign, expression)
        pass

# TODO, vytvor TargetParser, +

class TargetParser(SxParser[TargetABC]):
    def read(self, tokens: TokenStream) -> TargetABC:
        #skontroluj zatvorky [] alebo ()

        #nacitaj attribut  (moze byt named, slide alebo member access)

        # pokracuje ciarkou alebo konci zatvorka ?

        word = WordParser().read(tokens)
        return NameTarget(word)