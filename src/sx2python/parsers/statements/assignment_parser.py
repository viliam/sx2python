from sx2python.parsers.expression_parsers import ExpressionParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.symbols_parsers import AssignmentParser
from sx2python.parsers.word_parser import WordParser
from sx2python.token_stream import TokenStream
from sx2python.words.statements.assignment import Assignment, NameTarget


class AssignParser(SxParser[Assignment]):
    def read(self, tokens: TokenStream) -> Assignment:
        # TODO nacitaj slovo ako NameTarget + '=" + expression
        word = WordParser().read(tokens)
        op_assign = AssignmentParser().read(tokens)
        expression = ExpressionParser().read(tokens)
        return Assignment(NameTarget(word), op_assign, expression)


# TODO, vytvor TargetParser, +

class TargetParser(SxParser[Target]):
    def read(self, tokens: TokenStream) -> Target:
        #skontroluj zatvorky [] alebo ()

        #nacitaj attribut  (moze byt named, slide alebo member access)

        # pokracuje ciarkou alebo konci zatvorka ?

        word = WordParser().read(tokens)
        return NameTarget(word)