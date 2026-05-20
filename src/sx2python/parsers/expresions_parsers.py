from src.sx2python.common import SxError
from src.sx2python.enums import SxErrorType
from src.sx2python.parsers.parser import SxParser
from src.sx2python.parsers.symbols_parsers import BracketParser, OperatorExpressionParser, CommaParser
from src.sx2python.parsers.word_paser import WordExpressionParser
from src.sx2python.text import Text
from src.sx2python.words.expresions import Integer, Variable, ExpressionABC, BracketExpression, Expression, Command, Parameters


class IntegerParser(SxParser[Integer]):

    _instance = None

    def read(self, text: "Text") -> Integer:
        int_word = WordExpressionParser.i().read(text)
        a_int = int_word.content
        if not a_int.isdigit():
            raise SxError.create(SxErrorType.EXPECTED_INT, text.position, text.line)

        return Integer(a_int, int_word)


class VariableParser(SxParser[Variable]):

    _instance = None

    def read(self, text: "Text") -> Variable:
        name =  WordExpressionParser.i().read(text)
        return Variable(name)


class ParametersParser(SxParser[Parameters]):

    _instance = None

    def read(self, text: "Text") -> Parameters:
        params = []
        first_param_pos = text.position

        while not text.is_prefix_bracket_closed():
            params.append(ExpressionParser.i().read(text))
            if text.is_prefix_comma():
                CommaParser().i().read(text)
        
        return Parameters(first_param_pos, params)


class CommandParser(SxParser[Command]):

    _instance = None

    def read(self, text: "Text") -> Command:
        name = VariableParser.i().read(text)
        bracket_open = BracketParser.i().read(text)
        text.increase_open_brackets()

        parameters = ParametersParser.i().read(text)

        bracket_closed = BracketParser.i().read(text)
        text.decrease_open_brackets()

        return Command(name, bracket_open, parameters, bracket_closed)


# class DataTypeParser(ReservedWordAbstractParser[DataType]):
#
#     @property
#     def reserved_word(self) -> ReservedWordGroupEnum:
#         return ReservedWordGroupEnum.DATA_TYPE
#
#     @property
#     def sx_error_type(self) -> SxErrorType:
#         return SxErrorType.EXPECTED_DATA_TYPE
#


class SimpleExpressionParser(SxParser[ExpressionABC]):

    _instance = None

    def read(self, text: "Text") -> ExpressionABC:
        if text.is_prefix_int():
            return IntegerParser.i().read(text)
        if text.is_prefix_variable():
            name_word = text.look_ahead()
            # check if ( is after word
            temp_pos = text.position
            text.position = text.position.add_x(len(name_word))
            
            is_command = False
            try:
                if not text.is_end_of_file():
                    is_command = text.is_prefix_bracket_open()
            except SxError:
                pass
            
            text.position = temp_pos

            if is_command:
                return CommandParser.i().read(text)
            return VariableParser.i().read(text)
        # if (tC.isPrefixCommand() ) return Readers.command().read(tC);  TODO: it's statement
        raise SxError.create(SxErrorType.UNEXPECTED_PREFIX, text.position, text.line)


class ExpressionParser(SxParser[ExpressionABC]):

    _instance = None

    def read(self, text: "Text") -> ExpressionABC:
        expr = (
            BracketExpressionParser.i().read(text)
            if text.is_prefix_bracket_open()
            else SimpleExpressionParser.i().read(text)
        )
        if text.is_end_of_file():
            return expr

        if text.is_prefix_operator():
            op = OperatorExpressionParser.i().read(text)
            return Expression(expr, op, ExpressionParser.i().read(text))

        if (not text.is_end_of_file() and
            not text.is_prefix_operator() and
            not text.is_prefix_comma() and
            not text.is_prefix_bracket_closed() ):
            raise SxError.create(SxErrorType.UNCORRECTED_END_OF_EXPRESSION, text.position, text.line)

        return expr

class BracketExpressionParser(SxParser[ExpressionABC]):

    _instance = None

    def read(self, text: "Text") -> ExpressionABC:
        z1 = BracketParser.i().read(text)
        text.increase_open_brackets()

        ex = ExpressionParser.i().read(text)

        z2 = BracketParser.i().read(text)
        text.decrease_open_brackets()
        return BracketExpression(z1, ex, z2)
