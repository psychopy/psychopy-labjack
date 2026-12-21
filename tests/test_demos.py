"""Regression tests for psychopy-labjack Coder demo registration."""

import ast
import importlib
import importlib.metadata
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest


REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_FILE = REPO_ROOT / "psychopy_labjack" / "demos" / "coder" / "testSoundLatency.py"


def test_demo_file_exists_and_valid_syntax():
    assert DEMO_FILE.is_file(), f"Expected demo file at {DEMO_FILE}"
    source = DEMO_FILE.read_text(encoding="utf-8")
    ast.parse(source, filename=str(DEMO_FILE))


def test_pyproject_declares_coder_demos_entry_point():
    tomllib = pytest.importorskip("tomllib")
    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    entry_points = pyproject.get("project", {}).get("entry-points", {})
    coder_demos = entry_points.get("psychopy.demos.coder", {})
    assert coder_demos.get("LabjackDemos") == "psychopy_labjack.demos.coder:LabjackDemos"


def test_demo_unavailable_when_plugin_not_loaded(monkeypatch):
    coder_demos = pytest.importorskip("psychopy.demos.coder")
    monkeypatch.setattr(coder_demos.PluginDemos, "demos", {})
    demos = coder_demos.listDemos()
    assert "LabJack" not in demos


def test_demo_registered_when_plugin_loaded(monkeypatch):
    coder_demos = pytest.importorskip("psychopy.demos.coder")
    monkeypatch.setattr(coder_demos.PluginDemos, "demos", {})

    mod_name = "psychopy_labjack.demos.coder"
    if mod_name in sys.modules:
        mod = importlib.reload(sys.modules[mod_name])
    else:
        mod = importlib.import_module(mod_name)

    assert issubclass(mod.LabjackDemos, coder_demos.PluginDemos)
    assert mod.LabjackDemos.label == "LabJack"
    assert mod.LabjackDemos.demos == {"testSoundLatency": str(DEMO_FILE.resolve())}

    demos = coder_demos.listDemos()
    assert "LabJack" in demos
    assert demos["LabJack"]["testSoundLatency"] == str(DEMO_FILE.resolve())


def test_installed_entry_point_loads_demo_class(monkeypatch):
    coder_demos = pytest.importorskip("psychopy.demos.coder")

    eps = [
        ep
        for ep in importlib.metadata.entry_points(group="psychopy.demos.coder")
        if ep.name == "LabjackDemos"
    ]
    if not eps:
        pytest.skip("psychopy-labjack is not installed in the active environment")

    monkeypatch.setattr(coder_demos.PluginDemos, "demos", {})
    sys.modules.pop("psychopy_labjack.demos.coder", None)

    loaded_cls = eps[0].load()
    assert issubclass(loaded_cls, coder_demos.PluginDemos)

    demos = coder_demos.listDemos()
    assert "LabJack" in demos
    assert Path(demos["LabJack"]["testSoundLatency"]).name == "testSoundLatency.py"


def test_wheel_contains_package_demos_and_assets(tmp_path):
    pytest.importorskip("setuptools")
    pytest.importorskip("pip")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--no-deps",
            "--no-build-isolation",
            "-w",
            str(tmp_path),
            str(REPO_ROOT),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"pip wheel failed:\n{result.stdout}\n{result.stderr}"

    wheels = list(tmp_path.glob("*.whl"))
    assert len(wheels) == 1, f"Expected 1 wheel, found {wheels}"

    with zipfile.ZipFile(wheels[0]) as zf:
        names = set(zf.namelist())

    expected_members = {
        "psychopy_labjack/__init__.py",
        "psychopy_labjack/labjacks.py",
        "psychopy_labjack/components/__init__.py",
        "psychopy_labjack/components/labjack/__init__.py",
        "psychopy_labjack/components/labjack/LabjackComponent.svg",
        "psychopy_labjack/components/labjack/classic/parallel.png",
        "psychopy_labjack/components/labjack/dark/parallel.png",
        "psychopy_labjack/components/labjack/light/parallel.png",
        "psychopy_labjack/demos/__init__.py",
        "psychopy_labjack/demos/coder/__init__.py",
        "psychopy_labjack/demos/coder/testSoundLatency.py",
    }
    missing = expected_members - names
    assert not missing, f"Missing expected files from wheel: {sorted(missing)}"
    assert any(n.endswith("dist-info/entry_points.txt") for n in names)


def test_full_plugin_load_when_dependencies_available(monkeypatch):
    coder_demos = pytest.importorskip("psychopy.demos.coder")
    plugins = pytest.importorskip("psychopy.plugins")
    pytest.importorskip("psychopy.hardware")
    pytest.importorskip("labjack")

    eps = [
        ep
        for ep in importlib.metadata.entry_points(group="psychopy.demos.coder")
        if ep.name == "LabjackDemos"
    ]
    if not eps:
        pytest.skip("psychopy-labjack is not installed in the active environment")

    monkeypatch.setattr(coder_demos.PluginDemos, "demos", {})
    monkeypatch.delattr(coder_demos, "LabjackDemos", raising=False)
    plugins.scanPlugins()

    sys.modules.pop("psychopy_labjack.demos.coder", None)
    assert plugins.loadPlugin("psychopy-labjack") is True

    demos = coder_demos.listDemos()
    assert "LabJack" in demos
    assert Path(demos["LabJack"]["testSoundLatency"]).name == "testSoundLatency.py"


def test_wheel_contains_package_demos_and_assets(tmp_path):
    pytest.importorskip("setuptools")
    pytest.importorskip("pip")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--no-deps",
            "--no-build-isolation",
            "-w",
            str(tmp_path),
            str(REPO_ROOT),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"pip wheel failed:\n{result.stdout}\n{result.stderr}"

    wheels = list(tmp_path.glob("*.whl"))
    assert len(wheels) == 1, f"Expected 1 wheel, found {wheels}"

    with zipfile.ZipFile(wheels[0]) as zf:
        names = set(zf.namelist())

    expected_members = {
        "psychopy_labjack/__init__.py",
        "psychopy_labjack/labjacks.py",
        "psychopy_labjack/components/__init__.py",
        "psychopy_labjack/components/labjack/__init__.py",
        "psychopy_labjack/components/labjack/LabjackComponent.svg",
        "psychopy_labjack/components/labjack/classic/parallel.png",
        "psychopy_labjack/components/labjack/dark/parallel.png",
        "psychopy_labjack/components/labjack/light/parallel.png",
        "psychopy_labjack/demos/__init__.py",
        "psychopy_labjack/demos/coder/__init__.py",
        "psychopy_labjack/demos/coder/testSoundLatency.py",
    }
    missing = expected_members - names
    assert not missing, f"Missing expected files from wheel: {sorted(missing)}"
    assert any(n.endswith("dist-info/entry_points.txt") for n in names)
