import unittest

from sx2python.common import SxError
from sx2python.enums import ExpType, SxErrorType
from sx2python.parsers.expression_parsers import ExpressionParser
from sx2python.text import Text


class TestExpressionsParsers(unittest.TestCase):
    def test_read_simple_positive(self):
        self._do_the_test([(["23"], ExpType.INT), (["ahoj"], ExpType.UNKNOWN)])

    def test_read_simple_negative(self):
        self._do_the_test_negative(
            [
                (["23dd"], SxErrorType.EXPECTED_INT),
                (["ahoj+"], SxErrorType.END_OF_FILE),
            ]
        )

    def test_read_binary_positive(self):
        self._do_the_test(
            [
                (["23+3"], ExpType.INT),
                (["23+a"], ExpType.INT),
                (["23*a"], ExpType.INT),
                (["23/a"], ExpType.INT),
                (["23**a"], ExpType.INT),
                (["(23+a)"], ExpType.INT),
                (["2>3"], ExpType.COMPARISON),
                (["2<3"], ExpType.COMPARISON),
                (["2>=df"], ExpType.COMPARISON),
                (["2<=df"], ExpType.COMPARISON),
            ]
        )

    def test_read_complex_positive(self):
        self._do_the_test(
            [
                (["(23+a)-4"], ExpType.INT),
                (["(3+a)-(4)"], ExpType.INT),
                (["3+(a-(4))"], ExpType.INT),
                (["((3+a)-(4))"], ExpType.INT),
                (["(3<a) and (4 == 4)"], ExpType.BOOL),
                (["3+1<a or 4>=ahoj"], ExpType.BOOL),
            ]
        )

    def test_read_complex_negative(self):
        self._do_the_test_negative(
            [
                (["(23+a-4"], SxErrorType.END_OF_FILE),
                (["(3+3a)-(4)"], SxErrorType.EXPECTED_INT),
                ([")3+(a-(4))"], SxErrorType.UNEXPECTED_PREFIX),
                (["((3+>a)-(4))"], SxErrorType.UNEXPECTED_PREFIX),
                (["(3<a) ad (4 == 4)"], SxErrorType.EXPECTED_OPERATOR),
                (["3+1<a( or 4>=ahoj"], SxErrorType.UNEXPECTED_PREFIX),
            ]
        )

    def test_read_multi_line(self):
        self._do_the_test([(["23+3+\\", "4"], ExpType.INT), (["(23+3+", "4)"], ExpType.INT)])

    def test_read_multi_line_negative(self):
        self._do_the_test_negative([(["23+3+", "4"], SxErrorType.EXPECTED_TOKEN)])

    def test_read_commands(self):
        self._do_the_test(
            [
                (["func(1, 2)"], ExpType.UNKNOWN),
                (["lolo(a+1,b,c)"], ExpType.UNKNOWN),
                (["func(1)(2)"], ExpType.UNKNOWN),
                (["arr[0](1)"], ExpType.UNKNOWN),
            ]
        )

    def test_read_arrays(self):
        self._do_the_test(
            [
                (["[1, 2]"], ExpType.UNKNOWN),
                (["[]"], ExpType.UNKNOWN),
                (["arr[0]"], ExpType.UNKNOWN),
                (["arr[i+1]"], ExpType.UNKNOWN),
                (["arr[0][1]"], ExpType.UNKNOWN),
                (["func(1, 2)[0]"], ExpType.UNKNOWN),
                (["arr[0]+1"], ExpType.INT),
                (["[1, 2][0]"], ExpType.UNKNOWN),
            ]
        )

    def test_read_arrays_negative(self):
        self._do_the_test_negative(
            [
                (["arr[0"], SxErrorType.END_OF_FILE),
                (["[1, 2"], SxErrorType.END_OF_FILE),
                (["arr[0 1]"], SxErrorType.INVALID_END_OF_EXPRESSION),
            ]
        )

    def test_read_member_access_positive(self):
        self._do_the_test(
            [
                (["obj.name"], ExpType.UNKNOWN),
                (["a.b.c"], ExpType.UNKNOWN),
                (["a.b.c.d"], ExpType.UNKNOWN),
                (["obj.method(1)"], ExpType.UNKNOWN),
                (["obj.method(1, 2)"], ExpType.UNKNOWN),
                (["obj.arr[0]"], ExpType.UNKNOWN),
                (["arr[0].name"], ExpType.UNKNOWN),
                (["func(1).name"], ExpType.UNKNOWN),
                (["obj.a.b(1).c[0].d"], ExpType.UNKNOWN),
                (["obj.value+1"], ExpType.INT),
                (["obj.value+other.value"], ExpType.INT),
                (["obj.x>obj.y"], ExpType.COMPARISON),
                (["(obj.name)"], ExpType.UNKNOWN),
                (["obj.a and obj.b"], ExpType.BOOL),
            ]
        )

    def test_read_member_access_negative_eof(self):
        self._do_the_test_negative(
            [
                (["obj."], SxErrorType.EXPECTED_TOKEN),
            ]
        )

    def test_read_member_access_negative_incomplete_chain(self):
        self._do_the_test_negative(
            [
                (["obj.name."], SxErrorType.EXPECTED_TOKEN),
            ]
        )

    def test_read_member_access_negative_symbol(self):
        self._do_the_test_negative(
            [
                (["obj.+name"], SxErrorType.EXPECTED_TOKEN),
            ]
        )

    def _do_the_test(self, cases):
        for lines, expected_type in cases:
            with self.subTest(lines):
                text = Text(lines)
                try:
                    result = ExpressionParser.i().read(text)
                    self.assertEqual(expected_type, result.exp_type)
                except SxError as e:
                    self.fail(f"Unexpected exception: {e}\nText: {text.line}")

    def _do_the_test_negative(self, cases):
        for lines, expected_type in cases:
            with self.subTest(lines):
                text = Text(lines)
                try:
                    with self.assertRaises(SxError) as context:
                        ExpressionParser.i().read(text)

                    ex = context.exception
                    self.assertEqual(expected_type, ex.typ, str(ex))
                except SxError as e:
                    self.fail(f"Unexpected exception: {e}\nText: {text.line}")
