"""Release automation contract tests.

The workflow cannot be executed on every platform from a development machine,
so these tests keep the matrix, the wheel tags and the clean-install gate from
silently drifting away from the supported platform list.
"""

from __future__ import annotations

import importlib.util
from functools import lru_cache
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"
CMAKE = ROOT / "native" / "CMakeLists.txt"


@lru_cache(maxsize=1)
def _build_native_module() -> Any:
    path = ROOT / "tools" / "build_native.py"
    spec = importlib.util.spec_from_file_location("ara_imgui_build_native", path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_platform_cmake_args_are_macos_only() -> None:
    module = _build_native_module()
    assert module.platform_cmake_args(
        osx_architectures="x86_64;arm64",
        osx_deployment_target="11.0",
        host_platform="darwin",
    ) == [
        "-DCMAKE_OSX_ARCHITECTURES=x86_64;arm64",
        "-DCMAKE_OSX_DEPLOYMENT_TARGET=11.0",
    ]
    with pytest.raises(SystemExit, match="macOS"):
        module.platform_cmake_args(
            osx_architectures="x86_64;arm64",
            osx_deployment_target=None,
            host_platform="win32",
        )
    with pytest.raises(SystemExit, match="macOS"):
        module.platform_cmake_args(
            osx_architectures=None,
            osx_deployment_target="11.0",
            host_platform="linux",
        )


def test_platform_cmake_args_are_empty_by_default() -> None:
    module = _build_native_module()
    assert (
        module.platform_cmake_args(
            osx_architectures=None,
            osx_deployment_target=None,
            host_platform="linux",
        )
        == []
    )


def test_release_workflow_covers_supported_platforms() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    for platform in (
        "win_amd64",
        "macosx_11_0_universal2",
        "manylinux_2_17_x86_64",
        "manylinux_2_17_aarch64",
    ):
        assert platform in text
    assert "quay.io/pypa/manylinux2014_x86_64" in text
    assert "quay.io/pypa/manylinux2014_aarch64" in text
    assert "pull_request" in text
    assert "macos-15" in text
    assert "tools/check_wheel_install.py" in text
    assert "pypa/gh-action-pypi-publish" in text


def test_release_workflow_builds_native_libraries_before_wheels() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "tools/fetch_vendor.py" in text
    assert "tools/build_native.py" in text
    assert "tools/build_wheel.py" in text
    assert "--osx-architectures" in text
    assert "auditwheel show" in text


def test_cmake_pins_release_linkage() -> None:
    text = CMAKE.read_text(encoding="utf-8")
    assert "-static-libstdc++" in text
    assert "-static-libgcc" in text
    assert "GLFW_BUILD_WAYLAND OFF" in text
    assert "CMAKE_OSX_DEPLOYMENT_TARGET" in text
    assert '"11.0"' in text
    assert "_GNU_SOURCE" in text
    assert "GL_SILENCE_DEPRECATION" in text
    assert "OpenGL_GL_PREFERENCE LEGACY" in text
