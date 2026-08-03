"""Tests for pure helpers living inside userbot/plugins."""

import os

import pytest

from conftest import load_functions

convert_from_bytes = load_functions(
    "userbot/plugins/speedtest.py", ["convert_from_bytes"]
)["convert_from_bytes"]

YTDL = load_functions("userbot/plugins/ytdl.py", ["humanbytes", "time_formatter"])

get_lst_of_files = load_functions(
    "userbot/plugins/zip_unzip.py", ["get_lst_of_files"], {"os": os}
)["get_lst_of_files"]


@pytest.mark.parametrize(
    "size, expected",
    [
        (0, "0 "),
        (1024, "1024 "),
        (2048, "2.0 kilobytes"),
        (1024 ** 2 * 2, "2.0 megabytes"),
        (1024 ** 3 * 2, "2.0 gigabytes"),
        (1024 ** 4 * 2, "2.0 terabytes"),
    ],
)
def test_convert_from_bytes(size, expected):
    assert convert_from_bytes(size) == expected


def test_convert_from_bytes_rounds_to_two_decimals():
    assert convert_from_bytes(1024 * 1.2345678) == "1.23 kilobytes"


def test_ytdl_humanbytes_matches_utils_behaviour():
    assert YTDL["humanbytes"](0) == ""
    assert YTDL["humanbytes"](2048) == "2.0 KiB"


def test_ytdl_time_formatter():
    assert YTDL["time_formatter"](3_600_000) == "1 hour(s)"
    assert YTDL["time_formatter"](0) == ""


def test_get_lst_of_files_lists_files_in_a_flat_directory(tmp_path):
    (tmp_path / "a.txt").write_text("a")
    (tmp_path / "b.txt").write_text("b")

    found = get_lst_of_files(str(tmp_path), [])

    assert sorted(found) == sorted(
        [str(tmp_path / "a.txt"), str(tmp_path / "b.txt")]
    )


def test_get_lst_of_files_returns_empty_list_for_empty_directory(tmp_path):
    assert get_lst_of_files(str(tmp_path), []) == []


def test_get_lst_of_files_appends_to_the_given_accumulator(tmp_path):
    (tmp_path / "a.txt").write_text("a")

    accumulator = ["seed"]
    found = get_lst_of_files(str(tmp_path), accumulator)

    assert found is accumulator
    assert found == ["seed", str(tmp_path / "a.txt")]


def test_get_lst_of_files_recurses_into_a_subdirectory(tmp_path):
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "inner.txt").write_text("inner")

    assert get_lst_of_files(str(tmp_path), []) == [str(nested / "inner.txt")]
