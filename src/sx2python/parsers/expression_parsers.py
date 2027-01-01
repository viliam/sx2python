from pygments.lexers.sql import lookahead

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.parsers.parser import SxParser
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
    Variable, SubscriptABC, SliceSubscript, IndexSubscript, TupleExpression,
)
from sx2python.words.symbols import SymbolKind, SymbolGroup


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
                tokens.consume_symbol( SymbolKind.COMMA)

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
        tokens.consume_symbol( SymbolKind.ROUND_OPEN)
        tokens.increase_open_brackets()

        parameters = ParametersParser().read(tokens)

        tokens.consume_symbol( SymbolKind.ROUND_CLOSE)
        tokens.decrease_open_brackets()

        return CommandPostfix(position, parameters)


class MemberAccessPostfixParser(SxParser[MemberAccessPostfix]):

    def read(self, tokens: TokenStream) -> MemberAccessPostfix:
        position = tokens.position
        tokens.consume_symbol( SymbolKind.DOT)
        name = WordExpressionParser().read(tokens)
        return MemberAccessPostfix(position, name)

class SubscriptParser(SxParser[SubscriptABC]):

# items = [10, 20, 30, 40, 50, 60]
#
# items[1:4]       # [20, 30, 40]       -> SubscriptExpr(items, SliceExpr(1, 4, None))
# items[:3]        # [10, 20, 30]       -> SubscriptExpr(items, SliceExpr(None, 3, None))
# items[3:]        # [40, 50, 60]       -> SubscriptExpr(items, SliceExpr(3, None, None))
# items[:]         # [10, 20, ..., 60]  -> SubscriptExpr(items, SliceExpr(None, None, None))
# items[::2]       # [10, 30, 50]       -> SubscriptExpr(items, SliceExpr(None, None, 2))
# items[1:5:2]     # [20, 40]           -> SubscriptExpr(items, SliceExpr(1, 5, 2))
# items[::-1]      # [60, 50, ..., 10]  -> SubscriptExpr(items, SliceExpr(None, None, -1))

    def read(self, tokens: TokenStream) -> SubscriptABC:
        position = tokens.position

        if tokens.is_prefix_colon() :
            tokens.consume_symbol( SymbolKind.COLON)
            if tokens.is_prefix_square_bracket_closed() or tokens.is_prefix_comma() :
                return SliceSubscript(position, None, None, None)
            if tokens.is_prefix_colon() :
                tokens.consume_symbol( SymbolKind.COLON)
                return SliceSubscript(position, None, None, ExpressionParser().read(tokens))

            return SliceSubscript(position, None, ExpressionParser().read(tokens), None)

        exp = ExpressionParser().read(tokens)
        if tokens.is_prefix_colon() :
            tokens.consume_symbol( SymbolKind.COLON)
            if tokens.is_prefix_square_bracket_closed() or tokens.is_prefix_comma() :
                return SliceSubscript(position, exp, None, None)

            exp2 = ExpressionParser().read(tokens)
            if not tokens.is_prefix_colon() :
                return SliceSubscript(position, exp, exp2, None)

            tokens.consume_symbol( SymbolKind.COLON)
            return SliceSubscript(position, exp, exp2, ExpressionParser().read(tokens))

        return IndexSubscript(position, exp)


class SubscriptPostfixParser(SxParser[SubscriptPostfix]):

    def read(self, tokens: TokenStream) -> SubscriptPostfix:
        position = tokens.position
        tokens.consume_symbol( SymbolKind.SQUARE_OPEN)

        tokens.increase_open_brackets()

        elements = []
        while not tokens.is_prefix_square_bracket_closed():
            elements.append(SubscriptParser().read(tokens))
            if tokens.is_prefix_comma():
                tokens.consume_symbol( SymbolKind.COMMA)

        tokens.consume_symbol( SymbolKind.SQUARE_CLOSE)
        tokens.decrease_open_brackets()

        return SubscriptPostfix(position, tuple(elements))


class ExpressionParser(SxParser[ExpressionABC | TupleExpression]):

    def read(self, tokens: TokenStream) -> ExpressionABC | TupleExpression:
        token = tokens.peek_non_expression()
        ensure_not_end_of_file(token)

        if tokens.is_prefix_bracket_open():
            expr = BracketExpressionParser().read(tokens)
        # elif tokens.is_prefix_square_bracket_open():
        #     expr = SubscriptPostfixParser().read(tokens)
        else:
            expr = SimpleExpressionParser().read(tokens)

        if tokens.is_end_of_file():
            return expr

        while True:
            if tokens.is_prefix_command_postfix():
                expr = Command(expr.position, expr, CommandPostfixParser().read(tokens))
            elif tokens.is_prefix_array_postfix():
                expr = Subscript(expr.position, expr, SubscriptPostfixParser().read(tokens))
            elif tokens.is_prefix_member_access_postfix():
                expr = MemberAccess(expr.position, expr, MemberAccessPostfixParser().read(tokens))
            else:
                break

        if tokens.is_end_of_file():
            return expr

        token = tokens.peek_in_expression()
        ensure_not_end_of_file(token)

        if tokens.is_prefix_operator():
            operator = tokens.consume_symbol_by_group(SymbolGroup.OPERATOR)
            return Expression(expr.position, expr, operator, ExpressionParser().read(tokens))

        if not tokens.is_prefix_expression_delimiter():
            raise SxError.at(token, SxErrorType.INVALID_END_OF_EXPRESSION)

        return expr


class BracketExpressionParser(SxParser[ExpressionABC]):

    def read(self, tokens: TokenStream) -> ExpressionABC:
        tokens.consume_symbol( SymbolKind.ROUND_OPEN)

        if tokens.is_prefix_bracket_closed():
            return TupleExpression(tokens.position, ())
        tokens.increase_open_brackets()

        ex = TupleOrExpressionParser().read(tokens)

        tokens.consume_symbol( SymbolKind.ROUND_CLOSE)
        tokens.decrease_open_brackets()
        return ex if isinstance(ex, TupleExpression) else BracketExpression(ex.position, ex)


def _read_sequence(tokens: TokenStream) -> tuple[tuple[ExpressionABC, ...], bool]:
    token = tokens.peek_in_expression()
    ensure_not_end_of_file(token)

    elements = []

    ended_with_comma = True
    while not (tokens.is_end_of_file() or tokens.is_prefix_sequence_delimiter()):
        elements.append(ExpressionParser().read(tokens))

        if not tokens.is_prefix_comma() :
            ended_with_comma = False
            break

        tokens.consume_symbol( SymbolKind.COMMA)

    return tuple(elements), ended_with_comma


class TupleOrExpressionParser(SxParser[ExpressionABC | TupleExpression]):

    def read(self, tokens: TokenStream) -> ExpressionABC | TupleExpression:
        position = tokens.position
        elements, ended_with_comma = _read_sequence(tokens)

        if len(elements) == 1 and not ended_with_comma:
            return elements[0]

        return TupleExpression(position, tuple(elements))