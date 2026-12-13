from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.parsers.parser import SxParser
from sx2python.token_stream import EndOfInput, TokenStream
from sx2python.words.word import Word, WordABC


class WordParser(SxParser[Word]):
    def _peek_token(self, tokens: TokenStream) -> WordABC:
        return tokens.peek_non_expression()

    def _consume_token(self, tokens: TokenStream) -> WordABC:
        return tokens.consume_non_expression()

    def read(self, tokens: TokenStream) -> Word:
        token = self._peek_token(tokens)
        if not isinstance(token, Word):
            position = tokens.position if isinstance(token, EndOfInput) else token.position
            raise SxError.at_position(position, SxErrorType.EXPECTED_TOKEN)

        return self._consume_token(tokens)


class WordExpressionParser(WordParser):
    def _peek_token(self, tokens: TokenStream) -> WordABC:
        return tokens.peek_in_expression()

    def _consume_token(self, tokens: TokenStream) -> WordABC:
        return tokens.consume_in_expression()
