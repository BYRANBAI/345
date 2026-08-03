"""Tests for the inline help pagination in userbot/plugins/_inlinebot.py."""

from math import ceil

import pytest

from conftest import load_functions


class FakeButton:
    """Stand in for telethon.tl.custom.Button."""

    def __init__(self, text, data):
        self.text = text
        self.data = data

    @classmethod
    def inline(cls, text, data=None):
        return cls(text, data)

    def __repr__(self):
        return f"FakeButton({self.text!r}, {self.data!r})"


class FakeCustom:
    Button = FakeButton


paginate_help = load_functions(
    "userbot/plugins/_inlinebot.py",
    ["paginate_help"],
    {"custom": FakeCustom, "ceil": ceil},
)["paginate_help"]


def plugin_names(count, prefix="plugin"):
    return [f"{prefix}{i:02d}" for i in range(count)]


def test_plugins_are_paired_two_per_row():
    pairs = paginate_help(0, ["b", "a", "d", "c"], "helpme")

    assert [[button.text for button in row] for row in pairs] == [
        ["ℹ️ a", "ℹ️ b"],
        ["ℹ️ c", "ℹ️ d"],
    ]


def test_button_data_encodes_the_plugin_name():
    (row,) = paginate_help(0, ["alive", "afk"], "helpme")

    assert [button.data for button in row] == ["us_plugin_afk", "us_plugin_alive"]


def test_private_plugins_are_hidden():
    pairs = paginate_help(0, ["_inlinebot", "_helper", "alive"], "helpme")

    assert [button.text for row in pairs for button in row] == ["ℹ️ alive"]


def test_odd_number_of_plugins_leaves_a_single_button_row():
    pairs = paginate_help(0, ["a", "b", "c"], "helpme")

    assert [len(row) for row in pairs] == [2, 1]


def test_no_navigation_row_when_everything_fits_on_one_page():
    pairs = paginate_help(0, plugin_names(10), "helpme")

    assert len(pairs) == 5
    assert all(button.data.startswith("us_plugin_") for row in pairs for button in row)


def test_navigation_row_is_appended_when_paginating():
    pairs = paginate_help(0, plugin_names(24), "helpme")

    assert len(pairs) == 6
    previous, next_ = pairs[-1]
    assert (previous.text, previous.data) == ("Previous", "helpme_prev(0)")
    assert (next_.text, next_.data) == ("Next", "helpme_next(0)")


def test_second_page_shows_the_following_plugins():
    names = plugin_names(24)

    first_page = paginate_help(0, names, "helpme")
    second_page = paginate_help(1, names, "helpme")

    assert [b.text for row in first_page[:-1] for b in row] == [
        f"ℹ️ {n}" for n in names[:10]
    ]
    assert [b.text for row in second_page[:-1] for b in row] == [
        f"ℹ️ {n}" for n in names[10:20]
    ]
    assert second_page[-1][0].data == "helpme_prev(1)"


def test_page_number_wraps_around():
    names = plugin_names(24)

    assert [
        [b.text for b in row] for row in paginate_help(3, names, "helpme")
    ] == [[b.text for b in row] for row in paginate_help(0, names, "helpme")]


def test_negative_page_number_wraps_to_the_last_page():
    names = plugin_names(24)

    assert [
        [b.text for b in row] for row in paginate_help(-1, names, "helpme")
    ] == [[b.text for b in row] for row in paginate_help(2, names, "helpme")]


def test_empty_plugin_list_raises_zero_division():
    with pytest.raises(ZeroDivisionError):
        paginate_help(0, [], "helpme")
