"""Tests for the config selection in var.py."""

import importlib
import sys
import types

import pytest

import conftest  # noqa: F401  (puts the repository root on sys.path)


def import_var(monkeypatch, env_value):
    for name in ("var", "heroku_config"):
        sys.modules.pop(name, None)
    if env_value is None:
        monkeypatch.delenv("ENV", raising=False)
    else:
        monkeypatch.setenv("ENV", env_value)
    return importlib.import_module("var")


def test_env_selects_the_heroku_config(monkeypatch):
    var = import_var(monkeypatch, "ANY_NON_EMPTY_VALUE")
    heroku_config = importlib.import_module("heroku_config")

    assert var.ENV is True
    assert var.Var is heroku_config.Var


def test_empty_env_falls_back_to_the_local_config(monkeypatch):
    local_config = types.ModuleType("local_config")
    local_config.Development = type("Development", (), {"APP_ID": 42})
    monkeypatch.setitem(sys.modules, "local_config", local_config)

    var = import_var(monkeypatch, "")

    assert var.ENV is False
    assert var.Var is local_config.Development


def test_local_config_is_required_when_env_is_unset(monkeypatch):
    monkeypatch.setitem(sys.modules, "local_config", None)

    with pytest.raises(ImportError):
        import_var(monkeypatch, None)
