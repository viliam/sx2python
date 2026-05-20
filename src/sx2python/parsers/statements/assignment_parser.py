from sx2python.parsers.expresions_parsers import ExpressionParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.symbols_parsers import AssigmentParser
from sx2python.parsers.word_paser import WordParser
from sx2python.text import Text
from sx2python.words.statements.assign_statement import Assign, NameTarget


class AssignParser(SxParser[Assign]):

    def read(self, text: "Text") -> Assign:
        # TODO nacitaj slovo ako NameTarget + '=" + expression
        word = WordParser.i().read(text).content
        opAssign = AssigmentParser.i().read(text)
        expression = ExpressionParser.i().read(text)
        return Assign( NameTarget(word), opAssign, expression)

# TODO, vytvor TargetParser, +

