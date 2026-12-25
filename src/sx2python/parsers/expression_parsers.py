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
from sx2python.token_stream import TokenStream, ensure_not_end_of_file
from sx2python.words.expressions import (
    Subscript,
    SubscriptPostfix,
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

    def read(self, tokens: TokenStream) -> Integer:
        int_word = WordExpressionParser().read(tokens)
        a_int = int_word.content
        if not a_int.isdigit():
            raise SxError.at(int_word, SxErrorType.EXPECTED_INT)

        return Integer(int_word.position, int(a_int))


class VariableParser(SxParser[Variable]):

    def read(self, tokens: TokenStream) -> Variable:
        name = WordExpressionParser().read(tokens)
        return Variable(name.position, name)


class ParametersParser(SxParser[Parameters]):

    def read(self, tokens: TokenStream) -> Parameters:
        params = []
        first_param_pos = tokens.position

        while not tokens.is_prefix_bracket_closed():
            params.append(ExpressionParser().read(tokens))
            if tokens.is_prefix_comma():
                CommaParser().read(tokens)

        return Parameters(first_param_pos, tuple(params))

class SimpleExpressionParser(SxParser[ExpressionABC]):

    def read(self, tokens: TokenStream) -> ExpressionABC:
        token = tokens.peek_in_expression()
        ensure_not_end_of_file(token)

        if tokens.is_prefix_int():
            return IntegerParser().read(tokens)
        if tokens.is_prefix_variable():
            return VariableParser().read(tokens)

        raise SxError.at(token, SxErrorType.UNEXPECTED_PREFIX)

class CommandPostfixParser(SxParser[CommandPostfix]):

    def read(self, tokens: TokenStream) -> CommandPostfix:
        position = tokens.position
        BracketParser().read(tokens)
        tokens.increase_open_brackets()

        parameters = ParametersParser().read(tokens)

        BracketParser().read(tokens)
        tokens.decrease_open_brackets()

        return CommandPostfix(position, parameters)


class MemberAccessPostfixParser(SxParser[MemberAccessPostfix]):

    def read(self, tokens: TokenStream) -> MemberAccessPostfix:
        position = tokens.position
        DotParser().read(tokens)
        name = WordExpressionParser().read(tokens)
        return MemberAccessPostfix(position, name)


class ArrayPostfixParser(SxParser[SubscriptPostfix]):

    def read(self, tokens: TokenStream) -> SubscriptPostfix:
        position = tokens.position
        SquareBracketParser().read(tokens)
        tokens.increase_open_brackets()

        elements = []
        while not tokens.is_prefix_square_bracket_closed():
            elements.append(ExpressionParser().read(tokens))
            if tokens.is_prefix_comma():
                CommaParser().read(tokens)

        SquareBracketParser().read(tokens)
        tokens.decrease_open_brackets()

        return SubscriptPostfix(position, elements)


class ExpressionParser(SxParser[ExpressionABC]):

    def read(self, tokens: TokenStream) -> ExpressionABC:
        token = tokens.peek_non_expression()
        ensure_not_end_of_file(token)

        if tokens.is_prefix_bracket_open():
            expr = BracketExpressionParser().read(tokens)
        elif tokens.is_prefix_square_bracket_open():
            expr = ArrayPostfixParser().read(tokens)
        else:
            expr = SimpleExpressionParser().read(tokens)

        if tokens.is_end_of_file():
            return expr

        while True:
            if tokens.is_prefix_command_postfix():
                expr = Command(expr.position, expr, CommandPostfixParser().read(tokens))
            elif tokens.is_prefix_array_postfix():
                expr = Subscript(expr.position, expr, ArrayPostfixParser().read(tokens))
            elif tokens.is_prefix_member_access_postfix():
                expr = MemberAccess(expr.position, expr, MemberAccessPostfixParser().read(tokens))
            else:
                break

        if tokens.is_end_of_file():
            return expr

        token = tokens.peek_in_expression()
        ensure_not_end_of_file(token)

        if tokens.is_prefix_operator():
            operator = OperatorExpressionParser().read(tokens)
            return Expression(expr.position, expr, operator, ExpressionParser().read(tokens))

        if not tokens.is_prefix_expression_delimiter():
            raise SxError.at(token, SxErrorType.INVALID_END_OF_EXPRESSION)

        return expr


class BracketExpressionParser(SxParser[ExpressionABC]):

    def read(self, tokens: TokenStream) -> ExpressionABC:
        BracketParser().read(tokens)
        tokens.increase_open_brackets()

        ex = ExpressionParser().read(tokens)

        BracketParser().read(tokens)
        tokens.decrease_open_brackets()
        return BracketExpression(ex.position, ex)
