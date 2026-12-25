"""How many pytest workers a run gets (tests/conftest.py)."""

from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.mark.parametrize(
    "args, cores, workers",
    [
        (["tests"], 1, 1),
        (["tests"], 4, 2),
        (["tests"], 16, 4),
        (["tests/test_web.py"], 16, 0),
        (["tests/test_web.py::test_a", "tests/test_sync.py"], 16, 0),
        (["tests/test_web.py", "tests"], 16, 4),
    ],
)
def test_named_files_get_no_workers_and_other_runs_half_the_cores(
    request, monkeypatch, args, cores, workers
):
    monkeypatch.setattr("os.cpu_count", lambda: cores)
    conftest = Path(__file__).with_name("conftest.py")
    [hook] = [
        plugin.pytest_xdist_auto_num_workers
        for plugin in request.config.pluginmanager.get_plugins()
        if getattr(plugin, "__file__", None) == str(conftest)
    ]

    assert hook(SimpleNamespace(args=args)) == workers
