import pytest

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.expression_parsers import ExpressionParser, TupleOrExpressionParser


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["23"], "23", id="simple"),
        pytest.param(["ahoj"], "ahoj", id="simple"),
        pytest.param(["android"], "android", id="simple"),
    ],
)
def test_expression_simple_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["23+3"], "23+3", id="binary"),
        pytest.param(["23+a"], "23+a", id="binary"),
        pytest.param(["23*a"], "23*a", id="binary"),
        pytest.param(["23/a"], "23/a", id="binary"),
        pytest.param(["23**a"], "23**a", id="binary"),
        pytest.param(["(23+a)"], "(23+a)", id="binary"),
        pytest.param(["2>3"], "2>3", id="binary"),
        pytest.param(["2<3"], "2<3", id="binary"),
        pytest.param(["2>=df"], "2>=df", id="binary"),
        pytest.param(["2<=df"], "2<=df", id="binary"),
     ],
)
def test_expression_binary_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content

@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["(23+a)-4"], "(23+a)-4", id="complex"),
        pytest.param(["(3+a)-(4)"], "(3+a)-(4)", id="complex"),
        pytest.param(["3+(a-(4))"], "3+(a-(4))", id="complex"),
        pytest.param(["((3+a)-(4))"], "((3+a)-(4))", id="complex"),
        pytest.param(["(3<a) and (4 == 4)"], "(3<a)and(4==4)", id="complex"),
        pytest.param(["3+1<a or 4>=ahoj"], "3+1<aor4>=ahoj", id="complex"),
    ],
)
def test_expression_complex_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["23+3+\\", "4"], "23+3+4", id="multi_line"),
        pytest.param(["(23+3+", "4)"], "(23+3+4)", id="multi_line"),
    ],
)
def test_expression_multiline_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["func(1, 2)"], "func(1,2)", id="command"),
        pytest.param(["lolo(a+1,b,c)"], "lolo(a+1,b,c)", id="command"),
        pytest.param(["func(1)(2)"], "func(1)(2)", id="command"),
        pytest.param(["arr[0](1)"], "arr[0](1)", id="command"),
    ],
)
def test_expression_command_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["arr[0]"], "arr[0]", id="subscript"),
        pytest.param(["arr[i+1]"], "arr[i+1]", id="subscript"),
        pytest.param(["arr[0][1]"], "arr[0][1]", id="subscript"),
        pytest.param(["func(1, 2)[0]"], "func(1,2)[0]", id="subscript"),
        pytest.param(["arr[0]+1"], "arr[0]+1", id="subscript"),
        # pytest.param(["a[-1]"], "a[-1]", id="subscript"),
        pytest.param(["a[i + 1]"], "a[i+1]", id="subscript"),
        pytest.param(["a[i * 2 : j - 1]"], "a[i*2:j-1]", id="subscript"),
        pytest.param(["a[:3]"], "a[:3]", id="subscript"),
        pytest.param(["a[3:]"], "a[3:]", id="subscript"),
        pytest.param(["a[:]"], "a[:]", id="subscript"),
        pytest.param(["a[::2]"], "a[::2]", id="subscript"),
        pytest.param(["a[1:5:2]"], "a[1:5:2]", id="subscript"),
        # pytest.param(["a[::-1]"], "a[::-1]", id="subscript"),
        pytest.param(["a[slice_var]"], "a[slice_var]", id="subscript"),
        # pytest.param(['"abcdef"[1:4:2]'], '"abcdef"[1:4:2]', id="subscript"),
        pytest.param(["m[r][c]"], "m[r][c]", id="subscript"),
        pytest.param(["m[1:3][0]"], "m[1:3][0]", id="subscript"),
        # pytest.param(["m[:2][::-1]"], "m[:2][::-1]", id="subscript"),
        pytest.param(["m[r, c]"], "m[r,c]", id="subscript"),
        pytest.param(["m[1:3, 0]"], "m[1:3,0]", id="subscript"),
        pytest.param(["m[0, 1:4]"], "m[0,1:4]", id="subscript"),
        pytest.param(["m[:, 0]"], "m[:,0]", id="subscript"),
        pytest.param(["m[1:, :2]"], "m[1:,:2]", id="subscript"),
        pytest.param(["m[:, :]"], "m[:,:]", id="subscript"),
        # pytest.param(["m[::2, ::-1]"], "m[::2,::-1]", id="subscript"),
        pytest.param(["m[i + 1 : j, k * 2]"], "m[i+1:j,k*2]", id="subscript"),
    ],
)
def test_expression_subscript_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content



@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["obj.name"], "obj.name", id="access_member"),
        pytest.param(["a.b.c"], "a.b.c", id="access_member"),
        pytest.param(["a.b.c.d"], "a.b.c.d", id="access_member"),
        pytest.param(["obj.method(1)"], "obj.method(1)", id="access_member"),
        pytest.param(["obj.method(1, 2)"], "obj.method(1,2)", id="access_member"),
        pytest.param(["obj.arr[0]"], "obj.arr[0]", id="access_member"),
        pytest.param(["arr[0].name"], "arr[0].name", id="access_member"),
        pytest.param(["func(1).name"], "func(1).name", id="access_member"),
        pytest.param(["obj.a.b(1).c[0].d"], "obj.a.b(1).c[0].d", id="access_member"),
        pytest.param(["obj.value+1"], "obj.value+1", id="access_member"),
        pytest.param(["obj.value+other.value"], "obj.value+other.value", id="access_member"),
        pytest.param(["obj.x>obj.y"], "obj.x>obj.y", id="access_member"),
        pytest.param(["(obj.name)"], "(obj.name)", id="access_member"),
        pytest.param(["obj.a and obj.b"], "obj.aandobj.b", id="access_member"),
    ],
)
def test_expression_access_member_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["()"], "()"),
        pytest.param(["(1,)"], "(1,)"),
        pytest.param(["1, 2, 3"], "(1,2,3)"),
        pytest.param(["(3 + 4, 5) - 5"], "(3+4,5)-5"),
        pytest.param(["(1, 2) + (3, 4)"], "(1,2)+(3,4)"),
        pytest.param(["(a, b) * 3"], "(a,b)*3"),
        # pytest.param(["("a", "b") * 3"], ""),
        pytest.param(["(1, 2) < (1, 3)"], "(1,2)<(1,3)"),
        # pytest.param(["x in ("GET", "POST", "PUT")"], ""),
        # pytest.param(["(*a,0,*b)"], ""),
        # pytest.param(["(a, b) if flag else (c, d)"], ""),
    ],
)
def test_expression_tuple_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    result = TupleOrExpressionParser().read(tokens)
    # result = ExpressionParser().read(tokens)
    assert content == result.content


@pytest.mark.parametrize(
    ["lines", "expected_error_type"],
    [
        pytest.param(["(23+a-4"], SxErrorType.END_OF_FILE, id="complex"),
        pytest.param(["(3+3a)-(4)"], SxErrorType.EXPECTED_INT, id="complex"),
        pytest.param([")3+(a-(4))"], SxErrorType.UNEXPECTED_PREFIX, id="complex"),
        pytest.param(["((3+>a)-(4))"], SxErrorType.UNEXPECTED_PREFIX, id="complex"),
        pytest.param(["(3<a) ad (4 == 4)"], SxErrorType.INVALID_END_OF_EXPRESSION, id="complex"),
        pytest.param(["3+1<a( or 4>=ahoj"], SxErrorType.UNEXPECTED_PREFIX, id="complex"),
        pytest.param(["23+3+", "4"], SxErrorType.EXPECTED_TOKEN, id="multi_line"),
        pytest.param(["arr[0"], SxErrorType.END_OF_FILE, id="subscript"),
        # pytest.param(["[1, 2"], SxErrorType.END_OF_FILE, id="subscript"),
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

    assert context.value.typ == expected_error_type, str(context.value)
