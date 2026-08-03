"""Test helpers.

Most modules in this project execute Telegram side effects at import time
(they reference the injected ``borg``/``bot`` globals and register event
handlers), so they cannot be imported directly in a test process.  The helper
below extracts the top level functions of a module from its source with ``ast``
and executes only those definitions against an explicit globals dict, which
lets the pure logic be unit tested without a Telegram client.
"""

import ast
import pathlib
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def load_functions(relative_path, names, extra_globals=None):
    """Return {name: function} for the top level functions ``names``.

    ``relative_path`` is resolved against the repository root.  ``extra_globals``
    is injected into the namespace the definitions are executed in, which is how
    module level dependencies (imports, the ``borg`` client) get stubbed.
    """
    source_path = REPO_ROOT / relative_path
    module = ast.parse(source_path.read_text(), filename=str(source_path))
    wanted = set(names)
    selected = [
        node
        for node in module.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name in wanted
    ]
    missing = wanted - {node.name for node in selected}
    if missing:
        raise AssertionError(f"{relative_path} has no top level {sorted(missing)}")

    namespace = dict(extra_globals or {})
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(source_path), "exec"), namespace)
    return {name: namespace[name] for name in wanted}


@pytest.fixture(scope="session")
def repo_root():
    return REPO_ROOT
