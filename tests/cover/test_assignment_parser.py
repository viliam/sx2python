import pytest

from sx2python.common import SxError
from sx2python.enums import ExpType, SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.expression_parsers import ExpressionParser

@pytest.mark.parametrize(
    ["lines", "expected_error_type"],
    [
        pytest.param(["(23+a-4"], SxErrorType.END_OF_FILE, id="named"),
        pytest.param(["(3+3a)-(4)"], SxErrorType.EXPECTED_INT, id="named"),
    ],
)
def test_expression_parser_negative(lines, expected_error_type):
    tokens = Lexer().tokenize(lines)
    with pytest.raises(SxError) as context:
        ExpressionParser().read(tokens)

    assert expected_error_type == context.value.typ, str(context.value)