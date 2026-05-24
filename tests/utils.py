from typing import Any, Callable
from unittest import TestCase

from sx2python.common import SxError
from sx2python.text import Text


def do_the_test(test_case : TestCase, cases: list[tuple[list[str], Any]],
                fn: Callable[[Text], Any]):
    for lines, expected in cases:
        with test_case.subTest(lines):
            text = Text(lines)
            result = fn(text)
            test_case.assertEqual(expected, result.exp_type)

def do_the_test_negative(test_case: TestCase, cases: list[tuple[list[str], SxError]],
                         fn: Callable[[Text], Any]):
    for lines, expected in cases:
        with test_case.subTest(lines):
            text = Text(lines)
            with test_case.assertRaises(SxError) as context:
                fn(text)

            test_case.assertEqual(expected, context.exception.typ)