from sx2python.parsers.expression_parsers import ExpressionParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.symbols_parsers import AssignmentParser
from sx2python.parsers.word_parser import WordParser
from sx2python.token_stream import TokenStream
from sx2python.words.statements.assignment import Assignment, NameTarget, TargetABC


class AssignParser(SxParser[Assignment]):
    def read(self, tokens: TokenStream) -> Assignment:
        # TODO nacitaj slovo ako NameTarget + '=" + expression
        word = WordParser().read(tokens)
        op_assign = AssignmentParser().read(tokens)
        expression = ExpressionParser().read(tokens)
        return Assignment(word.position, NameTarget(word), op_assign, expression)


# TODO, vytvor TargetParser, +

class TargetParser(SxParser[TargetABC]):
    def read(self, tokens: TokenStream) -> TargetABC:
        #skontroluj zatvorky [] alebo ()

        #nacitaj attribut  (moze byt named, slide alebo member access)

        # pokracuje ciarkou alebo konci zatvorka ?

        word = WordParser().read(tokens)
        return NameTarget(word)