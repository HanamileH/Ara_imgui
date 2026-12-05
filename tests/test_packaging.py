"""Packaging contract tests for the platform-specific wheel.

The tests that inspect a real wheel run only when ``ARA_IMGUI_WHEEL`` points to
one (CI does this after building). The configuration tests always run.
"""

from __future__ import annotations

import importlib.util
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import pytest

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python 3.10
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_LICENSES = {
    "Ara_imgui_LICENSE.txt",
    "DearImGui_LICENSE.txt",
    "GLFW_LICENSE.md",
    "cimgui_LICENSE.txt",
}


def _project_config() -> dict[str, Any]:
    with (ROOT / "pyproject.toml").open("rb") as file:
        return tomllib.load(file)


@lru_cache(maxsize=1)
def _build_wheel_module() -> Any:
    path = ROOT / "tools" / "build_wheel.py"
    spec = importlib.util.spec_from_file_location("ara_imgui_build_wheel", path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("suffix", [".dll", ".so", ".dylib"])
def test_pyproject_ships_the_native_library(suffix: str) -> None:
    package_data = _project_config()["tool"]["setuptools"]["package-data"]["ara_imgui"]
    assert f"_native/*{suffix}" in package_data


def test_pyproject_ships_the_license_texts() -> None:
    config = _project_config()
    assert config["project"]["license-files"] == ["LICENSES/*"]
    for name in REQUIRED_LICENSES:
        assert (ROOT / "LICENSES" / name).is_file(), name


def test_build_system_supports_pep639_license_files() -> None:
    requires = _project_config()["build-system"]["requires"]
    assert any(requirement.startswith("setuptools>=") for requirement in requires)


@pytest.mark.parametrize(
    ("platform_tag", "library_name"),
    [
        ("win_amd64", "ara_imgui.dll"),
        ("win_arm64", "ara_imgui.dll"),
        ("macosx_11_0_universal2", "ara_imgui.dylib"),
        ("manylinux_2_17_x86_64", "ara_imgui.so"),
        ("manylinux_2_17_aarch64", "ara_imgui.so"),
    ],
)
def test_native_library_name_for_platform(
    platform_tag: str, library_name: str
) -> None:
    module = _build_wheel_module()
    assert module.native_library_name(platform_tag) == library_name


def test_build_copy_keeps_only_the_target_platform_library(
    tmp_path: Path,
) -> None:
    module = _build_wheel_module()
    native_dir = tmp_path / "_native"
    native_dir.mkdir()
    for name in ("ara_imgui.dll", "ara_imgui.so", "ara_imgui.dylib"):
        (native_dir / name).write_bytes(b"stub")

    module._remove_foreign_native_libraries(native_dir, "manylinux_2_17_x86_64")

    assert [path.name for path in native_dir.iterdir()] == ["ara_imgui.so"]


def test_native_library_matches_the_host_wheel_tag() -> None:
    module = _build_wheel_module()
    platform_tag = module.detect_platform()
    path = module.native_library_path(platform_tag)
    if not path.is_file():
        pytest.skip(f"native library is not built: {path}")
    module.verify_native_library(path, platform_tag)


def test_built_wheel_contract() -> None:
    wheel = os.environ.get("ARA_IMGUI_WHEEL")
    if not wheel:
        pytest.skip("set ARA_IMGUI_WHEEL to a built wheel to run this check")
    module = _build_wheel_module()
    info = module.inspect_wheel(Path(wheel))
    assert info["native"].startswith("ara_imgui/_native/ara_imgui.")
    assert info["licenses"]
