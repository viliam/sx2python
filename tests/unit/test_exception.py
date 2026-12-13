from sx2python.common import SxError
from sx2python.enums import SxErrorType
from sx2python.position import Position


def test_valid_message_creation():
    position = Position(4, 0)
    line = "Example line"
    result = SxError._make_message(SxErrorType.UNEXPECTED_PREFIX, position, line)
    expected = "UNEXPECTED_PREFIX  : Example line    \n char = p"
    assert expected == result


def test_position_and_source_line_can_be_added_after_creation():
    position = Position(4, 0)
    error = SxError.at_position(position, SxErrorType.UNEXPECTED_PREFIX)

    assert error.position == position
    assert error.source_line is None

    error.set_source_line("Example line")

    assert error.source_line == "Example line"
    assert "Example line" in str(error)


def test_adding_source_line_preserves_custom_message():
    position = Position(4, 0)
    message = SxError._make_message(SxErrorType.UNEXPECTED_PREFIX, position, "")
    error = SxError.at_position(
        position,
        SxErrorType.UNEXPECTED_PREFIX,
        message=message,
    )

    error.set_source_line("Example line")

    assert error.source_line == "Example line"
    assert error.args[0] == message
