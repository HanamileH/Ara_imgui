"""Smoke tests for the package itself."""

from pathlib import Path

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def test_import():
    import ara_imgui

    assert ara_imgui.App is not None


def test_package_has_no_runtime_dependencies():
    project = PYPROJECT.read_text(encoding="utf-8").split(
        "[project.optional-dependencies]"
    )[0]

    assert "dependencies = []" in project
    assert "imgui_bundle" not in project


def test_package_requires_python_310():
    project = PYPROJECT.read_text(encoding="utf-8").split(
        "[project.optional-dependencies]"
    )[0]

    assert 'requires-python = ">=3.10"' in project
