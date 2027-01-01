import pytest

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.expression_parsers import ExpressionParser, TupleOrExpressionParser


@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(["23"], "23", "Integer[ 23 ]", id="simple"),
        pytest.param(["ahoj"], "ahoj", 'Variable[ Word[ "ahoj" ] ]', id="simple"),
        pytest.param(["android"], "android", 'Variable[ Word[ "android" ] ]', id="simple"),
    ],
)
def test_expression_simple_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug


@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(["23+3"], "23+3", "Expression[ Integer[ 23 ], Symbol[ + ], Integer[ 3 ] ]", id="binary"),
        pytest.param(["23+a"], "23+a", 'Expression[ Integer[ 23 ], Symbol[ + ], Variable[ Word[ "a" ] ] ]', id="binary"),
        pytest.param(["23*a"], "23*a", 'Expression[ Integer[ 23 ], Symbol[ * ], Variable[ Word[ "a" ] ] ]', id="binary"),
        pytest.param(["23/a"], "23/a", 'Expression[ Integer[ 23 ], Symbol[ / ], Variable[ Word[ "a" ] ] ]', id="binary"),
        pytest.param(["23**a"], "23**a", 'Expression[ Integer[ 23 ], Symbol[ ** ], Variable[ Word[ "a" ] ] ]', id="binary"),
        pytest.param(
            ["(23+a)"],
            "(23+a)",
            'BracketExpression[ Expression[ Integer[ 23 ], Symbol[ + ], Variable[ Word[ "a" ] ] ] ]',
            id="binary",
        ),
        pytest.param(["2>3"], "2>3", "Expression[ Integer[ 2 ], Symbol[ > ], Integer[ 3 ] ]", id="binary"),
        pytest.param(["2<3"], "2<3", "Expression[ Integer[ 2 ], Symbol[ < ], Integer[ 3 ] ]", id="binary"),
        pytest.param(
            ["2>=df"], "2>=df", 'Expression[ Integer[ 2 ], Symbol[ >= ], Variable[ Word[ "df" ] ] ]', id="binary"
        ),
        pytest.param(
            ["2<=df"], "2<=df", 'Expression[ Integer[ 2 ], Symbol[ <= ], Variable[ Word[ "df" ] ] ]', id="binary"
        ),
     ],
)
def test_expression_binary_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug

@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(
            ["(23+a)-4"],
            "(23+a)-4",
            'Expression[ '
                'BracketExpression[ '
                    'Expression[ Integer[ 23 ], Symbol[ + ], Variable[ Word[ "a" ] ] ] '
                '], '
                'Symbol[ - ], '
                'Integer[ 4 ] '
            ']',
            id="complex",
        ),
        pytest.param(
            ["(3+a)-(4)"],
            "(3+a)-(4)",
            'Expression[ '
                'BracketExpression[ '
                    'Expression[ Integer[ 3 ], Symbol[ + ], Variable[ Word[ "a" ] ] ] '
                '], '
                'Symbol[ - ], '
                'BracketExpression[ Integer[ 4 ] ] '
            ']',
            id="complex",
        ),
        pytest.param(
            ["3+(a-(4))"],
            "3+(a-(4))",
            'Expression[ '
                'Integer[ 3 ], '
                'Symbol[ + ], '
                'BracketExpression[ '
                    'Expression[ '
                        'Variable[ Word[ "a" ] ], '
                        'Symbol[ - ], '
                        'BracketExpression[ Integer[ 4 ] ] '
                    '] '
                '] '
            ']',
            id="complex",
        ),
        pytest.param(
            ["((3+a)-(4))"],
            "((3+a)-(4))",
            'BracketExpression[ '
                'Expression[ '
                    'BracketExpression[ '
                        'Expression[ Integer[ 3 ], Symbol[ + ], Variable[ Word[ "a" ] ] ] '
                    '], '
                    'Symbol[ - ], '
                    'BracketExpression[ Integer[ 4 ] ] '
                '] '
            ']',
            id="complex",
        ),
        pytest.param(
            ["(3<a) and (4 == 4)"],
            "(3<a)and(4==4)",
            'Expression[ '
                'BracketExpression[ Expression[ Integer[ 3 ], Symbol[ < ], Variable[ Word[ "a" ] ] ] ], '
                'Symbol[ and ], '
                'BracketExpression[ Expression[ Integer[ 4 ], Symbol[ == ], Integer[ 4 ] ] ] '
            ']',
            id="complex",
        ),
        pytest.param(
            ["3+1<a or 4>=ahoj"],
            "3+1<aor4>=ahoj",
            'Expression[ '
                'Integer[ 3 ], '
                'Symbol[ + ], '
                'Expression[ '
                    'Integer[ 1 ], '
                    'Symbol[ < ], '
                    'Expression[ '
                        'Variable[ Word[ "a" ] ], '
                        'Symbol[ or ], '
                        'Expression[ Integer[ 4 ], Symbol[ >= ], Variable[ Word[ "ahoj" ] ] ] '
                    '] '
                '] '
            ']',
            id="complex",
        ),
    ],
)
def test_expression_complex_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug


@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(
            ["23+3+\\", "4"],
            "23+3+4",
            "Expression[ Integer[ 23 ], Symbol[ + ], Expression[ Integer[ 3 ], Symbol[ + ], Integer[ 4 ] ] ]",
            id="multi_line",
        ),
        pytest.param(
            ["(23+3+", "4)"],
            "(23+3+4)",
            'BracketExpression[ '
                'Expression[ '
                    'Integer[ 23 ], '
                    'Symbol[ + ], '
                    'Expression[ Integer[ 3 ], Symbol[ + ], Integer[ 4 ] ] '
                '] '
            ']',
            id="multi_line",
        ),
    ],
)
def test_expression_multiline_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug


@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(
            ["func(1, 2)"], "func(1,2)",
            'Command[ Variable[ Word[ "func" ] ], CommandPostfix[ Parameters[ Integer[ 1 ],Integer[ 2 ] ] ] ]',
            id="command",
        ),
        pytest.param(
            ["lolo(a+1,b,c)"], "lolo(a+1,b,c)",
            'Command[ '
                'Variable[ Word[ "lolo" ] ], '
                'CommandPostfix[ '
                    'Parameters[ '
                        'Expression[ Variable[ Word[ "a" ] ], Symbol[ + ], Integer[ 1 ] ],'
                        'Variable[ Word[ "b" ] ],'
                        'Variable[ Word[ "c" ] ] '
                    '] '
                '] '
            ']',
            id="command",
        ),
        pytest.param(
            ["func(1)(2)"], "func(1)(2)",
            'Command[ '
                'Command[ Variable[ Word[ "func" ] ], CommandPostfix[ Parameters[ Integer[ 1 ] ] ] ], '
                'CommandPostfix[ Parameters[ Integer[ 2 ] ] ] '
            ']',
            id="command",
        ),
        pytest.param(
            ["arr[0](1)"], "arr[0](1)",
            'Command[ '
                'Subscript[ Variable[ Word[ "arr" ] ], SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] ], '
                'CommandPostfix[ Parameters[ Integer[ 1 ] ] ] '
            ']',
            id="command",
        ),
    ],
)
def test_expression_command_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug


@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(
            ["arr[0]"], "arr[0]",
            'Subscript[ Variable[ Word[ "arr" ] ], SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] ]',
            id="subscript",
        ),
        pytest.param(
            ["arr[i+1]"], "arr[i+1]",
            'Subscript[ '
                'Variable[ Word[ "arr" ] ], '
                'SubscriptPostfix[ '
                    'IndexSubscript[ '
                        'Expression[ Variable[ Word[ "i" ] ], Symbol[ + ], Integer[ 1 ] ] '
                    '] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["arr[0][1]"], "arr[0][1]",
            'Subscript[ '
                'Subscript[ Variable[ Word[ "arr" ] ], SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] ], '
                'SubscriptPostfix[ IndexSubscript[ Integer[ 1 ] ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["func(1, 2)[0]"], "func(1,2)[0]",
            'Subscript[ '
                'Command[ '
                    'Variable[ Word[ "func" ] ], '
                    'CommandPostfix[ Parameters[ Integer[ 1 ],Integer[ 2 ] ] ] '
                '], '
                'SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["arr[0]+1"], "arr[0]+1",
            'Expression[ '
                'Subscript[ Variable[ Word[ "arr" ] ], SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] ], '
                'Symbol[ + ], '
                'Integer[ 1 ] '
            ']',
            id="subscript",
        ),
        # pytest.param(["a[-1]"], "a[-1]", id="subscript"),
        pytest.param(
            ["a[i + 1]"], "a[i+1]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ '
                    'IndexSubscript[ Expression[ Variable[ Word[ "i" ] ], Symbol[ + ], Integer[ 1 ] ] ] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["a[i * 2 : j - 1]"], "a[i*2:j-1]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ '
                    'SliceSubscript[ '
                        'start=Expression[ Variable[ Word[ "i" ] ], Symbol[ * ], Integer[ 2 ] ], '
                        'stop=Expression[ Variable[ Word[ "j" ] ], Symbol[ - ], Integer[ 1 ] ], '
                        'step=None '
                    '] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["a[:3]"], "a[:3]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ SliceSubscript[ start=None, stop=Integer[ 3 ], step=None ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["a[3:]"], "a[3:]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ SliceSubscript[ start=Integer[ 3 ], stop=None, step=None ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["a[:]"], "a[:]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ SliceSubscript[ start=None, stop=None, step=None ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["a[::2]"], "a[::2]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ SliceSubscript[ start=None, stop=None, step=Integer[ 2 ] ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["a[1:5:2]"], "a[1:5:2]",
            'Subscript[ '
                'Variable[ Word[ "a" ] ], '
                'SubscriptPostfix[ SliceSubscript[ start=Integer[ 1 ], stop=Integer[ 5 ], step=Integer[ 2 ] ] ] '
            ']',
            id="subscript",
        ),
        # pytest.param(["a[::-1]"], "a[::-1]", id="subscript"),
        pytest.param(
            ["a[slice_var]"], "a[slice_var]",
            'Subscript[ Variable[ Word[ "a" ] ], SubscriptPostfix[ IndexSubscript[ Variable[ Word[ "slice_var" ] ] ] ] ]',
            id="subscript",
        ),
        # pytest.param(['"abcdef"[1:4:2]'], '"abcdef"[1:4:2]', id="subscript"),
        pytest.param(
            ["m[r][c]"], "m[r][c]",
            'Subscript[ '
                'Subscript[ Variable[ Word[ "m" ] ], SubscriptPostfix[ IndexSubscript[ Variable[ Word[ "r" ] ] ] ] ], '
                'SubscriptPostfix[ IndexSubscript[ Variable[ Word[ "c" ] ] ] ] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["m[1:3][0]"], "m[1:3][0]",
            'Subscript[ '
                'Subscript[ '
                    'Variable[ Word[ "m" ] ], '
                    'SubscriptPostfix[ SliceSubscript[ start=Integer[ 1 ], stop=Integer[ 3 ], step=None ] ] '
                '], '
                'SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] '
            ']',
            id="subscript",
        ),
        # pytest.param(["m[:2][::-1]"], "m[:2][::-1]", id="subscript"),
        pytest.param(
            ["m[r, c]"], "m[r,c]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'IndexSubscript[ Variable[ Word[ "r" ] ] ],'
                    'IndexSubscript[ Variable[ Word[ "c" ] ] ] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["m[1:3, 0]"], "m[1:3,0]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'SliceSubscript[ start=Integer[ 1 ], stop=Integer[ 3 ], step=None ],'
                    'IndexSubscript[ Integer[ 0 ] ] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["m[0, 1:4]"], "m[0,1:4]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'IndexSubscript[ Integer[ 0 ] ],'
                    'SliceSubscript[ start=Integer[ 1 ], stop=Integer[ 4 ], step=None ] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["m[:, 0]"], "m[:,0]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'SliceSubscript[ start=None, stop=None, step=None ],'
                    'IndexSubscript[ Integer[ 0 ] ] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["m[1:, :2]"], "m[1:,:2]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'SliceSubscript[ start=Integer[ 1 ], stop=None, step=None ],'
                    'SliceSubscript[ start=None, stop=Integer[ 2 ], step=None ] '
                '] '
            ']',
            id="subscript",
        ),
        pytest.param(
            ["m[:, :]"], "m[:,:]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'SliceSubscript[ start=None, stop=None, step=None ],'
                    'SliceSubscript[ start=None, stop=None, step=None ] '
                '] '
            ']',
            id="subscript",
        ),
        # pytest.param(["m[::2, ::-1]"], "m[::2,::-1]", id="subscript"),
        pytest.param(
            ["m[i + 1 : j, k * 2]"], "m[i+1:j,k*2]",
            'Subscript[ '
                'Variable[ Word[ "m" ] ], '
                'SubscriptPostfix[ '
                    'SliceSubscript[ '
                        'start=Expression[ Variable[ Word[ "i" ] ], Symbol[ + ], Integer[ 1 ] ], '
                        'stop=Variable[ Word[ "j" ] ], '
                        'step=None '
                    '],'
                    'IndexSubscript[ Expression[ Variable[ Word[ "k" ] ], Symbol[ * ], Integer[ 2 ] ] ] '
                '] '
            ']',
            id="subscript",
        ),
    ],
)
def test_expression_subscript_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug



@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(
            ["obj.name"], "obj.name",
            'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "name" ] ] ]',
            id="access_member",
        ),
        pytest.param(
            ["a.b.c"], "a.b.c",
            'MemberAccess[ '
                'MemberAccess[ Variable[ Word[ "a" ] ], MemberAccessPostfix[ Word[ "b" ] ] ], '
                'MemberAccessPostfix[ Word[ "c" ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["a.b.c.d"], "a.b.c.d",
            'MemberAccess[ '
                'MemberAccess[ '
                    'MemberAccess[ Variable[ Word[ "a" ] ], MemberAccessPostfix[ Word[ "b" ] ] ], '
                    'MemberAccessPostfix[ Word[ "c" ] ] '
                '], '
                'MemberAccessPostfix[ Word[ "d" ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.method(1)"], "obj.method(1)",
            'Command[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "method" ] ] ], '
                'CommandPostfix[ Parameters[ Integer[ 1 ] ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.method(1, 2)"], "obj.method(1,2)",
            'Command[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "method" ] ] ], '
                'CommandPostfix[ Parameters[ Integer[ 1 ],Integer[ 2 ] ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.arr[0]"], "obj.arr[0]",
            'Subscript[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "arr" ] ] ], '
                'SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["arr[0].name"], "arr[0].name",
            'MemberAccess[ '
                'Subscript[ Variable[ Word[ "arr" ] ], SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] ], '
                'MemberAccessPostfix[ Word[ "name" ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["func(1).name"], "func(1).name",
            'MemberAccess[ '
                'Command[ Variable[ Word[ "func" ] ], CommandPostfix[ Parameters[ Integer[ 1 ] ] ] ], '
                'MemberAccessPostfix[ Word[ "name" ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.a.b(1).c[0].d"], "obj.a.b(1).c[0].d",
            'MemberAccess[ '
                'Subscript[ '
                    'MemberAccess[ '
                        'Command[ '
                            'MemberAccess[ '
                                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "a" ] ] ], '
                                'MemberAccessPostfix[ Word[ "b" ] ] '
                            '], '
                            'CommandPostfix[ Parameters[ Integer[ 1 ] ] ] '
                        '], '
                        'MemberAccessPostfix[ Word[ "c" ] ] '
                    '], '
                    'SubscriptPostfix[ IndexSubscript[ Integer[ 0 ] ] ] '
                '], '
                'MemberAccessPostfix[ Word[ "d" ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.value+1"], "obj.value+1",
            'Expression[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "value" ] ] ], '
                'Symbol[ + ], '
                'Integer[ 1 ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.value+other.value"], "obj.value+other.value",
            'Expression[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "value" ] ] ], '
                'Symbol[ + ], '
                'MemberAccess[ Variable[ Word[ "other" ] ], MemberAccessPostfix[ Word[ "value" ] ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["obj.x>obj.y"], "obj.x>obj.y",
            'Expression[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "x" ] ] ], '
                'Symbol[ > ], '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "y" ] ] ] '
            ']',
            id="access_member",
        ),
        pytest.param(
            ["(obj.name)"], "(obj.name)",
            'BracketExpression[ MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "name" ] ] ] ]',
            id="access_member",
        ),
        pytest.param(
            ["obj.a and obj.b"], "obj.aandobj.b",
            'Expression[ '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "a" ] ] ], '
                'Symbol[ and ], '
                'MemberAccess[ Variable[ Word[ "obj" ] ], MemberAccessPostfix[ Word[ "b" ] ] ] '
            ']',
            id="access_member",
        ),
    ],
)
def test_expression_access_member_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug


@pytest.mark.parametrize(
    ["lines", "content", "content_debug"],
    [
        pytest.param(["()"], "()", "TupleExpression[  ]"),
        pytest.param(["(1,)"], "(1,)", "TupleExpression[ Integer[ 1 ] ]"),
        pytest.param(["1, 2, 3"], "(1,2,3)", "TupleExpression[ Integer[ 1 ],Integer[ 2 ],Integer[ 3 ] ]"),
        pytest.param(
            ["(3 + 4, 5) - 5"], "(3+4,5)-5",
            'Expression[ '
                'TupleExpression[ '
                    'Expression[ Integer[ 3 ], Symbol[ + ], Integer[ 4 ] ],'
                    'Integer[ 5 ] '
                '], '
                'Symbol[ - ], '
                'Integer[ 5 ] '
            ']',
        ),
        pytest.param(
            ["(1, 2) + (3, 4)"], "(1,2)+(3,4)",
            'Expression[ '
                'TupleExpression[ Integer[ 1 ],Integer[ 2 ] ], '
                'Symbol[ + ], '
                'TupleExpression[ Integer[ 3 ],Integer[ 4 ] ] '
            ']',
        ),
        pytest.param(
            ["(a, b) * 3"], "(a,b)*3",
            'Expression[ TupleExpression[ Variable[ Word[ "a" ] ],Variable[ Word[ "b" ] ] ], Symbol[ * ], Integer[ 3 ] ]',
        ),
        # pytest.param(["("a", "b") * 3"], ""),
        pytest.param(
            ["(1, 2) < (1, 3)"], "(1,2)<(1,3)",
            'Expression[ '
                'TupleExpression[ Integer[ 1 ],Integer[ 2 ] ], '
                'Symbol[ < ], '
                'TupleExpression[ Integer[ 1 ],Integer[ 3 ] ] '
            ']',
        ),
        # pytest.param(["x in ("GET", "POST", "PUT")"], ""),
        # pytest.param(["(*a,0,*b)"], ""),
        # pytest.param(["(a, b) if flag else (c, d)"], ""),
    ],
)
def test_expression_tuple_parser(lines, content, content_debug):
    tokens = Lexer().tokenize(lines)
    result = TupleOrExpressionParser().read(tokens)
    # result = ExpressionParser().read(tokens)
    assert content == result.content
    assert content_debug == result.content_debug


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
