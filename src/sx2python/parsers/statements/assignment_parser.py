from sx2python.parsers.expression_parsers import ExpressionParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.symbols_parsers import AssignmentParser
from sx2python.parsers.word_parser import WordParser
from sx2python.text import Text
from sx2python.words.statements.assign_statement import Assign, NameTarget


class AssignParser(SxParser[Assign]):
    def read(self, text: "Text") -> Assign:
        # TODO nacitaj slovo ako NameTarget + '=" + expression
        word = WordParser.i().read(text)
        op_assign = AssignmentParser.i().read(text)
        expression = ExpressionParser.i().read(text)
        return Assign(NameTarget(word), op_assign, expression)


# TODO, vytvor TargetParser, +
