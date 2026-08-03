"""Tests for the formatting helpers in userbot/utils.py."""

import pytest

from conftest import load_functions

HELPERS = load_functions("userbot/utils.py", ["humanbytes", "time_formatter"])
humanbytes = HELPERS["humanbytes"]
time_formatter = HELPERS["time_formatter"]


@pytest.mark.parametrize("falsy", [0, None, ""])
def test_humanbytes_returns_empty_string_for_falsy_sizes(falsy):
    assert humanbytes(falsy) == ""


@pytest.mark.parametrize(
    "size, expected",
    [
        (1, "1 B"),
        (1024, "1024 B"),
        (1025, "1.0 KiB"),
        (2048, "2.0 KiB"),
        (1024 ** 2 * 3, "3.0 MiB"),
        (1024 ** 3 * 4, "4.0 GiB"),
        (1024 ** 4 * 5, "5.0 TiB"),
        (1536, "1.5 KiB"),
    ],
)
def test_humanbytes_scales_to_the_largest_fitting_unit(size, expected):
    assert humanbytes(size) == expected


def test_humanbytes_rounds_to_two_decimals():
    assert humanbytes(1024 * 1024 + 700 * 1024) == "1.68 MiB"


def test_time_formatter_drops_zero_components():
    assert time_formatter(0) == ""
    assert time_formatter(1000) == "1 second(s)"
    assert time_formatter(60_000) == "1 minute(s)"


def test_time_formatter_includes_every_non_zero_component():
    milliseconds = (
        2 * 24 * 60 * 60 * 1000  # days
        + 3 * 60 * 60 * 1000  # hours
        + 4 * 60 * 1000  # minutes
        + 5 * 1000  # seconds
        + 6
    )
    assert time_formatter(milliseconds) == (
        "2 day(s), 3 hour(s), 4 minute(s), 5 second(s), 6 millisecond(s)"
    )


def test_time_formatter_accepts_float_input():
    assert time_formatter(1500.9) == "1 second(s), 500 millisecond(s)"
