from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.parsers.parser import SxParser
from sx2python.parsers.symbols_parsers import (
    BracketParser,
    CommaParser,
    DotParser,
    OperatorExpressionParser,
    SquareBracketParser,
)
from sx2python.parsers.word_parser import WordExpressionParser
from sx2python.text import Text
from sx2python.words.expressions import (
    Array,
    ArrayPostfix,
    BracketExpression,
    Command,
    CommandPostfix,
    Expression,
    ExpressionABC,
    Integer,
    MemberAccess,
    MemberAccessPostfix,
    Parameters,
    Variable,
)


class IntegerParser(SxParser[Integer]):
    _instance = None

    def read(self, text: "Text") -> Integer:
        int_word = WordExpressionParser.i().read(text)
        a_int = int_word.content
        if not a_int.isdigit():
            raise SxError.create(SxErrorType.EXPECTED_INT, text.position, text.line)

        return Integer(int(a_int), int_word)


class VariableParser(SxParser[Variable]):
    _instance = None

    def read(self, text: "Text") -> Variable:
        name = WordExpressionParser.i().read(text)
        return Variable(name)


class ParametersParser(SxParser[Parameters]):
    _instance = None

    def read(self, text: "Text") -> Parameters:
        params = []
        first_param_pos = text.position

        while not text.is_prefix_bracket_closed():
            params.append(ExpressionParser.i().read(text))
            if text.is_prefix_comma():
                CommaParser.i().read(text)

        return Parameters(first_param_pos, params)

class SimpleExpressionParser(SxParser[ExpressionABC]):
    _instance = None

    def read(self, text: "Text") -> ExpressionABC:
        if text.is_prefix_int():
            return IntegerParser.i().read(text)
        if text.is_prefix_variable():
            return VariableParser.i().read(text)
        raise SxError.create(SxErrorType.UNEXPECTED_PREFIX, text.position, text.line)

class CommandPostfixParser(SxParser[CommandPostfix]):
    _instance = None

    def read(self, text: "Text") -> CommandPostfix:
        bracket_open = BracketParser.i().read(text)
        text.increase_open_brackets()

        parameters = ParametersParser.i().read(text)

        bracket_closed = BracketParser.i().read(text)
        text.decrease_open_brackets()

        return CommandPostfix(bracket_open, parameters, bracket_closed)


class MemberAccessPostfixParser(SxParser[MemberAccessPostfix]):
    _instance = None

    def read(self, text: "Text") -> MemberAccessPostfix:
        dot = DotParser.i().read(text)
        name = WordExpressionParser.i().read(text)
        return MemberAccessPostfix(dot, name)


class ArrayPostfixParser(SxParser[ArrayPostfix]):
    _instance = None

    def read(self, text: "Text") -> ArrayPostfix:
        bracket_open = SquareBracketParser.i().read(text)
        text.increase_open_brackets()

        elements = []
        while not text.is_prefix_square_bracket_closed():
            elements.append(ExpressionParser.i().read(text))
            if text.is_prefix_comma():
                CommaParser.i().read(text)

        bracket_close = SquareBracketParser.i().read(text)
        text.decrease_open_brackets()

        return ArrayPostfix(bracket_open, elements, bracket_close)


class ExpressionParser(SxParser[ExpressionABC]):
    _instance = None

    def read(self, text: "Text") -> ExpressionABC:
        if text.is_prefix_bracket_open():
            expr = BracketExpressionParser.i().read(text)
        elif text.is_prefix_square_bracket_open():
            expr = ArrayPostfixParser.i().read(text)
        else:
            expr = SimpleExpressionParser.i().read(text)

        if text.is_end_of_file():
            return expr

        while not text.is_end_of_file() and (
            text.is_prefix_command_postfix() or text.is_prefix_array_postfix() or text.is_prefix_member_access_postfix()
        ):
            if text.is_prefix_command_postfix():
                expr = Command(expr, CommandPostfixParser.i().read(text))
            elif text.is_prefix_member_access_postfix():
                expr = MemberAccess(expr, MemberAccessPostfixParser.i().read(text))
            else:
                expr = Array(expr, ArrayPostfixParser.i().read(text))

        if text.is_end_of_file():
            return expr

        if text.is_prefix_operator():
            op = OperatorExpressionParser.i().read(text)
            return Expression(expr, op, ExpressionParser.i().read(text))

        if (
            not text.is_end_of_file()
            and not text.is_prefix_operator()
            and not text.is_prefix_comma()
            and not text.is_prefix_bracket_closed()
            and not text.is_prefix_square_bracket_closed()
            and not text.is_prefix_member_access_postfix()
        ):
            raise SxError.create(SxErrorType.INVALID_END_OF_EXPRESSION, text.position, text.line)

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
