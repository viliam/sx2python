import pytest

from sx2python.lexer import Lexer
from sx2python.parsers.statements.assignment_parser import AssignmentParser


@pytest.mark.parametrize(
    ["lines", "content"],
    [
        pytest.param(["x = 42"], "x=42"),
        pytest.param(["count += 1"], "count+=1"),
        # pytest.param(["name: str = \"Ada\""], "name:str=\"Ada\""),
    ],
)
def test_assignment_parser(lines, content):
    tokens = Lexer().tokenize(lines)
    assign = AssignmentParser().read(tokens)

    assert content == assign.content