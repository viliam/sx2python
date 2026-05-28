from unittest import TestCase

from src.sx2python.common import SxError
from src.sx2python.enums import SxErrorType
from src.sx2python.position import Position
from src.sx2python.text import Text


class TestText(TestCase):

# ----------------------------------------------  next_char_position
    def test_next_char_position_simple_text(self):
        text = Text(["Hello", "World"])
        result = text.next_char_position()
        self.assertIsNotNone(result)
        self.assertEqual(result.x, 0)
        self.assertEqual(result.y, 0)

    def test_next_char_position_empty_text(self):
        text = Text([])
        result = text.next_char_position()
        self.assertIsNone(result)

    def test_next_char_position_whitespace_text(self):
        text = Text(["   ", "  ", "Hello"])
        result = text.next_char_position()
        self.assertIsNotNone(result)
        self.assertEqual(result.x, 0)
        self.assertEqual(result.y, 2)

# ----------------------------------------------  is_valid_position
    def test_is_valid_position_incorrect(self):
        positions = [
            ((0, -1), "y_negative"),
            ((-1, 0), "x_negative"),
            ((0, 2),  "y_out_of"),
            ((2, 0),  "x_out_of")
        ]
        for (x, y), test_name in positions:
            with self.subTest(test_name):
                self.assertFalse(Text(["la"])._is_valid_position(x, y))

    def test_is_valid_position(self):
        self.assertTrue(Text(["la"])._is_valid_position(0, 0))
        self.assertTrue(Text(["la", "lo"])._is_valid_position(1, 1))


# ----------------------------------------------  next_char
    def test_next_char_simple_text(self):
        text = Text(["    Hello", "World"])
        result = text.next_char()
        self.assertIsNotNone(result)
        self.assertEqual(result, "H")
        self.assertEqual(text.position.x, 0)
        self.assertEqual(text.position.y, 0)

    def test_next_char_empty_text(self):
        text = Text([])
        with self.assertRaises(SxError) as context:
            text.next_char()

        self.assertEqual(SxErrorType.END_OF_FILE, context.exception._typ)

    # ----------------------------------------------  _look_ahead
    def test_look_ahead_finds_word(self):
        text = Text(["TestWord example"])
        result = text.look_ahead()
        self.assertEqual("TestWord", result)

    def test_look_ahead_empty_string(self):
        text = Text([""])
        result = text.look_ahead()
        self.assertEqual("", result)

    def test_look_ahead_start_index_beyond_length(self):
        text = Text(["ShortWord"])
        text.position = Position(len("ShortWord"), 0)
        result = text.look_ahead()
        self.assertEqual("", result)

    def test_look_ahead_non_word_character(self):
        text = Text(["Test1@Word"])
        text.position= Position(5,0)
        result = text.look_ahead()
        self.assertEqual("", result)

    # ----------------------------------------------  _find_end_of_word
    def test_find_end_of_word_correct_index(self):
        line = "OpenAI Language Model"
        result = Text._find_end_of_word(line, 7)
        self.assertEqual(15, result)

    def test_find_end_of_word_no_word_characters(self):
        line = "!@#$%^&*"
        result = Text._find_end_of_word(line, 0)
        self.assertEqual(0, result)

    def test_find_end_of_word_index_out_of_bounds(self):
        line = "TextExample"
        result = Text._find_end_of_word(line, len(line))
        self.assertEqual(len(line), result)

    # ---------------------------------------------- is_prefix_variable

    prefix_variable_positive = [
        ("myVar + 1", "simple_name"),
        ("   myVar", "with_leading_spaces"),
        ("foo(x)", "followed_by_command_postfix"),
    ]

    prefix_variable_negative = [
        ("int x", "reserved_word"),
        ("123abc", "starts_with_digit"),
        ("+ abc", "starts_with_operator"),
    ]

    def test_is_prefix_variable_positive(self):
        for test_text, msg in self.prefix_variable_positive:
            text = Text([test_text])
            self.assertTrue(text.is_prefix_variable(), msg)

    def test_is_prefix_variable_negative(self):
        for test_text, msg in self.prefix_variable_negative:
            text = Text([test_text])
            self.assertFalse(text.is_prefix_variable(), msg)

    def test_is_prefix_variable_preserves_position(self):
        text = Text(["myVar + 1"])
        pos_before = text.position
        text.is_prefix_variable()
        self.assertEqual(pos_before, text.position)

    # ---------------------------------------------- is_prefix_command
    def test_is_prefix_command_simple_call(self):
        text = Text(["foo(x)"])
        self.assertTrue(text.is_prefix_command())

    def test_is_prefix_command_no_bracket(self):
        text = Text(["myVar + 1"])
        self.assertFalse(text.is_prefix_command())

    def test_is_prefix_command_reserved_word_with_bracket(self):
        text = Text(["int(x)"])
        self.assertFalse(text.is_prefix_command())

    def test_is_prefix_command_starts_with_digit(self):
        text = Text(["123(x)"])
        self.assertFalse(text.is_prefix_command())

    def test_is_prefix_command_starts_with_operator(self):
        text = Text(["+(x)"])
        self.assertFalse(text.is_prefix_command())

    def test_is_prefix_command_with_leading_spaces(self):
        text = Text(["   foo(x)"])
        self.assertTrue(text.is_prefix_command())

    def test_is_prefix_command_preserves_position(self):
        text = Text(["foo(x)"])
        pos_before = text.position
        text.is_prefix_command()
        self.assertEqual(pos_before, text.position)

    # ---------------------------------------------- is_prefix_command_postfix
    def test_is_prefix_command_postfix_simple_call(self):
        text = Text(["(x)"])
        self.assertTrue(text.is_prefix_command_postfix())

    def test_is_prefix_command_postfix_no_bracket(self):
        text = Text(["myVar + 1"])
        self.assertFalse(text.is_prefix_command_postfix())
