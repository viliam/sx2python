import pytest

from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.lexer import Lexer
from sx2python.parsers.statements.assignment_parser import AssignmentParser, TargetParser


# @pytest.mark.parametrize(
#     ["lines", "content"],
#     [
#         pytest.param(["x = 42"], "x=42"),
#         pytest.param(["count += 1"], "count+=1"),
#         # pytest.param(["name: str = \"Ada\""], "name:str=\"Ada\""),
#     ],
# )
# def test_assignment_parser(lines, content):
#     tokens = Lexer().tokenize(lines)
#     assign = AssignmentParser().read(tokens)
#
#     assert content == assign.content



@pytest.mark.parametrize(
    ["lines", "content"],
    [
        # pytest.param(["x="], "x", id="NameTarget"),
        # pytest.param(["obj.attr="], "obj.attr", id="NameTarget"),
        # pytest.param(["obj.a.b="], "obj.a.b", id="NameTarget"),
        # pytest.param(["arr[0]="], "arr[0]", id="NameTarget"),
        # # pytest.param(["arr[-1]"], "arr[-1]", id="NameTarget"),
        # pytest.param(["matrix[i][j]="], "matrix[i][j]", id="NameTarget"),
        # pytest.param(["grid[1:5:2]="], "grid[1:5:2]", id="NameTarget"),
        # pytest.param(["obj.items[i].value="], "obj.items[i].value", id="NameTarget"),
        # pytest.param(["items[i].attr[j]="], "items[i].attr[j]", id="NameTarget"),

        # pytest.param(["a().nieco="],"a().nieco"),
        # pytest.param(["a()[0]="],"a()[0]"),
        # pytest.param(["a().b[0].c="],"a().b[0].c"),
        pytest.param(["f(1, x=2).items[0]="],"f(1,x=2).items[0]"),
        pytest.param(["[a().nieco, b()[0]]="],"[a().nieco,b()[0]]"),

        # pytest.param(["(x,)="],"(x,)", id="TupleTarget"),
        # pytest.param(["(a, b)="],"(a,b)", id="TupleTarget"),
        # pytest.param(["(a, b, c)="],"(a,b,c)", id="TupleTarget"),
        # pytest.param(["(obj.attr, arr[0])="],"(obj.attr,arr[0])", id="TupleTarget"),
        # pytest.param(["((a, b), c)="],"((a,b),c)", id="TupleTarget"),
        # pytest.param(["(a, [b, c.d])="],"(a,[b,c.d])", id="TupleTarget"),
        #
        # pytest.param(["a,="], "a,", id="BareTarget"),
        # pytest.param(["a, b="], "a,b", id="BareTarget"),
        # pytest.param(["obj.attr, arr[i]="], "obj.attr,arr[i]", id="BareTarget"),
        # pytest.param(["a, b,="], "a,b,", id="BareTarget"),
        #
        # pytest.param(["[x]="],"[x,]", id="ListTarget"),
        # pytest.param(["[a, b]="],"[a,b]", id="ListTarget"),
        # pytest.param(["[obj.attr, arr[0].x]="],"[obj.attr,arr[0].x]", id="ListTarget"),
        # pytest.param(["[a, (b, c)]="],"[a,(b,c)]", id="ListTarget"),
        #
        # # StarredTarget (vždy prefix pred targetom, len v sekvencii)
        # pytest.param(["*a,="],"*a,", id="StarredTarget"),
        # pytest.param(["*a, b="],"*a,b", id="StarredTarget"),
        # pytest.param(["a, *rest, b="],"a,*rest,b", id="StarredTarget"),
        # pytest.param(["[*head, tail]="],"[*head,tail]", id="StarredTarget"),
        # pytest.param(["(*obj.items, last)="],"(*obj.items,last)", id="StarredTarget"),
        # pytest.param(["a, *arr[0].items="],"a,*arr[0].items", id="StarredTarget"),
        # pytest.param(["[a, *b.nieco[d].c]="],"[a,*b.nieco[d].c]", id="StarredTarget"),
        # pytest.param(["(*a, (b, *c.d))="],"(*a,(b,*c.d))", id="StarredTarget"),
    ],
)
def test_assignment_target_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    assign = TargetParser().read(tokens)

    assert content == assign.content



@pytest.mark.parametrize(
    ["lines", "expected_error_type"],
    [
        # pytest.param(["x* ="],SxErrorType.UNEXPECTED_PREFIX),
        # pytest.param(["a.daco* ="],SxErrorType.UNEXPECTED_PREFIX),
        # pytest.param(["[b, a().nieco*]="],SxErrorType.UNEXPECTED_PREFIX),
        # pytest.param(["*a, **b="],SxErrorType.UNEXPECTED_PREFIX),
        # # pytest.param(["[*a, b, *c]="],SxErrorType.UNEXPECTED_PREFIX),   # viac vnorenych * odchyti sematicka analyza
        # pytest.param(["fn()="],SxErrorType.NOT_VALID_TARGET),
        pytest.param(["a().nieco="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["[b, *a().nieco]="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["1="],SxErrorType.UNEXPECTED_PREFIX),
        # pytest.param(['"str"='],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["None="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["a + b="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["-x="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["a if cond else b="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["(a)="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["(a, b="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["a b="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["[a, b="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["a,,b="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["[, a]="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["arr[]="],SxErrorType.UNEXPECTED_PREFIX),
        pytest.param(["obj.=[['"],SxErrorType.UNEXPECTED_PREFIX),
    ],
)
def test_target_parser_negative(lines, expected_error_type):
    tokens = Lexer().tokenize(lines)
    with pytest.raises(SxError) as context:
        TargetParser().read(tokens)

    assert context.value.typ == expected_error_type, str(context.value)