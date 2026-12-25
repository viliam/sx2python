import pytest

from sx2python.common import SxError
from sx2python.enums import ExpType, SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.expression_parsers import ExpressionParser


@pytest.mark.parametrize(
    ["lines", "expected_type"],
    [
        pytest.param(["23"], ExpType.INT, id="simple"),
        pytest.param(["ahoj"], ExpType.UNKNOWN, id="simple"),
        pytest.param(["android"], ExpType.UNKNOWN, id="simple"),
        pytest.param(["23+3"], ExpType.INT, id="binary"),
        pytest.param(["23+a"], ExpType.INT, id="binary"),
        pytest.param(["23*a"], ExpType.INT, id="binary"),
        pytest.param(["23/a"], ExpType.INT, id="binary"),
        pytest.param(["23**a"], ExpType.INT, id="binary"),
        pytest.param(["(23+a)"], ExpType.INT, id="binary"),
        pytest.param(["2>3"], ExpType.COMPARISON, id="binary"),
        pytest.param(["2<3"], ExpType.COMPARISON, id="binary"),
        pytest.param(["2>=df"], ExpType.COMPARISON, id="binary"),
        pytest.param(["2<=df"], ExpType.COMPARISON, id="binary"),
        pytest.param(["(23+a)-4"], ExpType.INT, id="complex"),
        pytest.param(["(3+a)-(4)"], ExpType.INT, id="complex"),
        pytest.param(["3+(a-(4))"], ExpType.INT, id="complex"),
        pytest.param(["((3+a)-(4))"], ExpType.INT, id="complex"),
        pytest.param(["(3<a) and (4 == 4)"], ExpType.BOOL, id="complex"),
        pytest.param(["3+1<a or 4>=ahoj"], ExpType.BOOL, id="complex"),
        pytest.param(["23+3+\\", "4"], ExpType.INT, id="multi_line"),
        pytest.param(["(23+3+", "4)"], ExpType.INT, id="multi_line"),
        pytest.param(["func(1, 2)"], ExpType.UNKNOWN, id="command"),
        pytest.param(["lolo(a+1,b,c)"], ExpType.UNKNOWN, id="command"),
        pytest.param(["func(1)(2)"], ExpType.UNKNOWN, id="command"),
        pytest.param(["arr[0](1)"], ExpType.UNKNOWN, id="command"),
        # pytest.param(["[1, 2]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["[]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["arr[0]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["arr[i+1]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["arr[0][1]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["func(1, 2)[0]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["arr[0]+1"], ExpType.INT, id="subscript"),
        # pytest.param(["[1, 2][0]"], ExpType.UNKNOWN, id="subscript"),
        # pytest.param(["a[-1]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[i + 1]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[i * 2 : j - 1]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[:3]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[3:]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[:]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[::2]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[1:5:2]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[::-1]"], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["a[slice_var]"], ExpType.UNKNOWN, id = "subscript"),
        # # pytest.param(['"abcdef"[1:4:2]'], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[r][c]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[1:3][0]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[:2][::-1]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[r, c]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[1:3, 0]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[0, 1:4]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[:, 0]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[1:, :2]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[:, :]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[::2, ::-1]", ], ExpType.UNKNOWN, id = "subscript"),
        # pytest.param(["m[i + 1 : j, k * 2]", ], ExpType.UNKNOWN, id = "subscript"),

        pytest.param(["obj.name"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["a.b.c"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["a.b.c.d"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["obj.method(1)"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["obj.method(1, 2)"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["obj.arr[0]"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["arr[0].name"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["func(1).name"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["obj.a.b(1).c[0].d"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["obj.value+1"], ExpType.INT, id="access_member"),
        pytest.param(["obj.value+other.value"], ExpType.INT, id="access_member"),
        pytest.param(["obj.x>obj.y"], ExpType.COMPARISON, id="access_member"),
        pytest.param(["(obj.name)"], ExpType.UNKNOWN, id="access_member"),
        pytest.param(["obj.a and obj.b"], ExpType.BOOL, id="access_member"),
    ],
)
def stest_expression_parser(lines, expected_type):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert expected_type == result.exp_type


@pytest.mark.parametrize(
    ["lines", "expected_error_type"],
    [
        pytest.param(["(23+a-4"], SxErrorType.END_OF_FILE, id="complex"),
        pytest.param(["(3+3a)-(4)"], SxErrorType.EXPECTED_INT, id="complex"),
        pytest.param([")3+(a-(4))"], SxErrorType.UNEXPECTED_PREFIX, id="complex"),
        pytest.param(["((3+>a)-(4))"], SxErrorType.UNEXPECTED_PREFIX, id="complex"),
        pytest.param(["(3<a) ad (4 == 4)"], SxErrorType.EXPECTED_OPERATOR, id="complex"),
        pytest.param(["3+1<a( or 4>=ahoj"], SxErrorType.UNEXPECTED_PREFIX, id="complex"),
        pytest.param(["23+3+", "4"], SxErrorType.EXPECTED_TOKEN, id="multi_line"),
        pytest.param(["arr[0"], SxErrorType.END_OF_FILE, id="subscript"),
        pytest.param(["[1, 2"], SxErrorType.END_OF_FILE, id="subscript"),
        pytest.param(["arr[0 1]"], SxErrorType.INVALID_END_OF_EXPRESSION, id="subscript"),
        pytest.param(["obj."], SxErrorType.EXPECTED_TOKEN, id="member_access"),
        pytest.param(["obj.name."], SxErrorType.EXPECTED_TOKEN, id="member_access"),
        pytest.param(["obj.+name"], SxErrorType.EXPECTED_TOKEN, id="member_access"),
    ],
)
def test_expression_parser_negative(lines, expected_error_type):
    tokens = Lexer().tokenize(lines)
    with pytest.raises(SxError) as context:
        ExpressionParser().read(tokens)

    assert expected_error_type == context.value.typ, str(context.value)
