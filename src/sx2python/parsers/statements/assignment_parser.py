from sx2python.parsers.expression_parsers import ExpressionParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.symbols_parsers import AssignmentParser
from sx2python.parsers.word_parser import WordParser
from sx2python.token_stream import TokenStream
from sx2python.words.statements.assign_statement import Assign, NameTarget


class AssignParser(SxParser[Assign]):
    def read(self, tokens: TokenStream) -> Assign:
        # TODO nacitaj slovo ako NameTarget + '=" + expression
        word = WordParser().read(tokens)
        op_assign = AssignmentParser().read(tokens)
        expression = ExpressionParser().read(tokens)
        return Assign(NameTarget(word), op_assign, expression)


# TODO, vytvor TargetParser, +
