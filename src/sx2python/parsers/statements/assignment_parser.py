from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.parsers.expression_parsers import ExpressionParser, VariableParser, CommandPostfixParser, \
    SubscriptPostfixParser, MemberAccessPostfixParser
from sx2python.parsers.parser import SxParser
from sx2python.parsers.word_parser import WordParser
from sx2python.token_stream import TokenStream, ensure_not_end_of_file
from sx2python.words.expressions import Command, Subscript, MemberAccess, Variable
from sx2python.words.statements.assignment import Assignment, NameTarget, TargetABC, SequenceTarget, SequenceKind, \
    SubscriptTarget, AttributeTarget, StarredTarget
from sx2python.words.symbols import Symbol, SymbolKind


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
        position = tokens.position
        #skontroluj zatvorky [] alebo ()
        target = (
            SequenceTargetParser().read(tokens)
            if tokens.is_prefix_bracket_open() or tokens.is_prefix_square_bracket_open()
            else TargetSimpleParser().read(tokens)
        )

        #nacitaj attribut  (moze byt named, slide alebo member access)
        read_seq =  False

        if tokens.is_prefix_comma() :
            read_seq = True
            tokens.consume_symbol(SymbolKind.COMMA)

        if tokens.is_prefix_assignment() or tokens.is_prefix_bracket_closed() or tokens.is_prefix_square_bracket_closed():
            return (
                SequenceTarget(position, (target,), SequenceKind.BARE)
                if read_seq
                else target
            )

        return SequenceTarget(position, (target, TargetParser().read(tokens)), SequenceKind.BARE)

class TargetSimpleParser(SxParser[TargetABC]):
    def read(self, tokens: TokenStream) -> TargetABC:
        #nacitaj attribut  (moze byt named, slide alebo member access)

        #nacitaj meno
        token = tokens.peek_in_expression()
        ensure_not_end_of_file(token)

        is_star = False
        if tokens.is_prefix_star():
            is_star = True
            tokens.consume_symbol(SymbolKind.TIMES)

        if not tokens.is_prefix_variable():
            raise SxError.at(token, SxErrorType.UNEXPECTED_PREFIX)

        expr = VariableParser().read(tokens)

        while True:
            if tokens.is_prefix_command_postfix():
                expr = Command(expr.position, expr, CommandPostfixParser().read(tokens))
            elif tokens.is_prefix_array_postfix():
                expr = Subscript(expr.position, expr, SubscriptPostfixParser().read(tokens))
            elif tokens.is_prefix_member_access_postfix():
                expr = MemberAccess(expr.position, expr, MemberAccessPostfixParser().read(tokens))
            else:
                break

        target = self._wrap_target(expr)
        if is_star:
            target = StarredTarget(target.position, target)

        return target

    @staticmethod
    def _wrap_target(expr):
        if isinstance(expr, Subscript):
            return SubscriptTarget(expr.position, expr)
        elif isinstance(expr, MemberAccess):
            return AttributeTarget(expr.position, expr)
        elif isinstance(expr, Variable):
            return NameTarget(expr.position, expr.word)

        raise SxError.at_position(expr.position, SxErrorType.NOT_VALID_TARGET)


class SequenceTargetParser(SxParser[SequenceTarget]):
    def read(self, tokens: TokenStream) -> SequenceTarget:
        if tokens.is_prefix_square_bracket_open():
            return self.read_list(tokens)
        if tokens.is_prefix_bracket_open():
            return self.read_tuple(tokens)

        token = tokens.peek_non_expression()
        ensure_not_end_of_file(token)
        raise SxError.at(token, SxErrorType.UNEXPECTED_PREFIX)

    def read_list(self, tokens: TokenStream) -> SequenceTarget:
        return self._read_sequence_in_bracket(
            tokens,
            SequenceKind.LIST,
            SymbolKind.SQUARE_OPEN,
            SymbolKind.SQUARE_CLOSE,
        )

    def read_tuple(self, tokens: TokenStream) -> SequenceTarget:
        return self._read_sequence_in_bracket(
            tokens,
            SequenceKind.TUPLE,
            SymbolKind.ROUND_OPEN,
            SymbolKind.ROUND_CLOSE,
        )

    def _read_sequence_in_bracket(
        self,
        tokens: TokenStream,
        sequence_kind: SequenceKind,
        open_symbol: SymbolKind,
        close_symbol: SymbolKind,
    ) -> SequenceTarget:
        position = tokens.peek_non_expression().position
        tokens.increase_open_brackets()

        self._consume_symbol(tokens, open_symbol)

        target = TargetParser().read(tokens)

        self._consume_symbol(tokens, close_symbol)

        tokens.decrease_open_brackets()

        if isinstance(target, SequenceTarget) and target.kind == SequenceKind.BARE:
            return SequenceTarget(position, target.elements, sequence_kind)
        else :
            return SequenceTarget(position, (target,), sequence_kind)


    @staticmethod
    def _is_prefix_symbol(tokens: TokenStream, symbol_kind: SymbolKind) -> bool:
        token = tokens.peek_in_expression()
        return isinstance(token, Symbol) and token.symbol_kind == symbol_kind

    @staticmethod
    def _consume_symbol(tokens: TokenStream, symbol_kind: SymbolKind) -> None:
        token = tokens.peek_in_expression()
        ensure_not_end_of_file(token)
        if not isinstance(token, Symbol) or token.symbol_kind != symbol_kind:
            raise SxError.at(token, SxErrorType.EXPECTED_SYMBOL, f"Expected symbol '{symbol_kind}'")
        tokens.consume_in_expression()
