"""Tests for the environment parsing in heroku_config.py."""

import importlib
import sys

import pytest

import conftest  # noqa: F401  (puts the repository root on sys.path)


def reload_config(monkeypatch, env, clear=True):
    if clear:
        for key in list(sys.modules):
            if key == "heroku_config":
                del sys.modules[key]
        monkeypatch.delenv("AUTH_TOKEN_DATA", raising=False)
        monkeypatch.delenv("PRIVATE_GROUP_ID", raising=False)
        monkeypatch.delenv("SUDO_USERS", raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    return importlib.import_module("heroku_config")


def test_defaults_are_applied_when_nothing_is_configured(monkeypatch):
    config = reload_config(monkeypatch, {})

    assert config.Var.APP_ID == 6
    assert config.Var.API_HASH == "eb06d4abfb49dc3eeb1aeb98ae0f581e"
    assert config.Var.STRING_SESSION is None
    assert config.Var.PLUGIN_CHANNEL == -100
    assert config.Var.GDRIVE_FOLDER_ID == "root"
    assert config.Var.MAX_FLOOD_IN_P_M_s == 3
    assert config.Var.SUDO_USERS == {967883138}
    assert config.Var.LOGGER is True


def test_numeric_variables_are_coerced_to_int(monkeypatch):
    config = reload_config(
        monkeypatch,
        {"APP_ID": "12345", "PLUGIN_CHANNEL": "-1001234567890", "MAX_FLOOD_IN_P_M_s": "7"},
    )

    assert config.Var.APP_ID == 12345
    assert config.Var.PLUGIN_CHANNEL == -1001234567890
    assert config.Var.MAX_FLOOD_IN_P_M_s == 7


def test_sudo_users_is_a_whitespace_separated_int_set(monkeypatch):
    config = reload_config(monkeypatch, {"SUDO_USERS": "1 2  3 3"})

    assert config.Var.SUDO_USERS == {1, 2, 3}


def test_no_songs_is_truthy_for_any_non_empty_value(monkeypatch):
    assert reload_config(monkeypatch, {"NO_SONGS": "False"}).Var.NO_SONGS is True
    assert reload_config(monkeypatch, {"NO_SONGS": ""}).Var.NO_SONGS is False


def test_private_group_id_is_parsed_as_int(monkeypatch):
    config = reload_config(monkeypatch, {"PRIVATE_GROUP_ID": "-1009876543210"})

    assert config.Var.PRIVATE_GROUP_ID == -1009876543210


def test_non_numeric_private_group_id_is_rejected(monkeypatch):
    with pytest.raises(ValueError, match="Invalid Private Group ID"):
        reload_config(monkeypatch, {"PRIVATE_GROUP_ID": "not-an-id"})


def test_auth_token_data_is_written_into_the_download_directory(monkeypatch, tmp_path):
    download_dir = tmp_path / "downloads"

    config = reload_config(
        monkeypatch,
        {
            "AUTH_TOKEN_DATA": "the-token",
            "TEMP_DOWNLOAD_DIRECTORY": str(download_dir) + "/",
        },
    )

    assert config.Var.TEMP_DOWNLOAD_DIRECTORY == str(download_dir) + "/"
    assert (download_dir / "auth_token.txt").read_text() == "the-token"


def test_development_inherits_from_var(monkeypatch):
    config = reload_config(monkeypatch, {"APP_ID": "999"})

    assert issubclass(config.Development, config.Var)
    assert config.Development.APP_ID == 999
    assert config.Development.LOGGER is True
