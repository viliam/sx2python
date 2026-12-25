from sx2python.lexer import Lexer
from sx2python.parsers.statements.assignment_parser import AssignParser


def test_reads_existing_assignment_prefix_and_expression():
    tokens = Lexer().tokenize(["total=1+2"])

    result = AssignParser().read(tokens)

    assert result.content == "total = 1+2"
    assert tokens.is_end_of_file()
