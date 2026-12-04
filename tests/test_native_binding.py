"""Smoke tests for the native library loaded through ctypes.

They are skipped when the library has not been built yet, unless
``ARA_IMGUI_REQUIRE_NATIVE=1`` is set (CI and the final acceptance run must set
it, so a missing library fails instead of silently skipping the native layer).
"""

from __future__ import annotations

import os

import pytest

from ara_imgui import _binding

if not _binding.is_available():
    if os.environ.get("ARA_IMGUI_REQUIRE_NATIVE") == "1":
        raise RuntimeError(
            "native library is required but missing: "
            f"{_binding.library_path()}. Run 'python tools/build_native.py'."
        )
    pytest.skip(
        f"native library not built ({_binding.library_path()}); "
        "run 'python tools/build_native.py'",
        allow_module_level=True,
    )


#: Dear ImGui version pinned by vendor/VERSIONS.json.
EXPECTED_VERSION = "1.92.9"


@pytest.fixture()
def context():
    ctx = _binding.create_context()
    assert ctx
    try:
        yield ctx
    finally:
        _binding.destroy_context(ctx)
        assert _binding.last_error() == ""


def test_library_path_points_into_package():
    path = _binding.library_path()
    assert path.is_file()
    assert path.parent.name == "_native"


def test_reports_pinned_imgui_version():
    assert _binding.version() == EXPECTED_VERSION


def test_version_matches_imgui_bundle_when_installed():
    imgui_bundle = pytest.importorskip("imgui_bundle")
    assert imgui_bundle.imgui.get_version() == EXPECTED_VERSION


def test_create_context_returns_handle(context):
    assert context != 0
    assert _binding.last_error() == ""


def test_headless_frame_renders_empty_draw_data(context):
    _binding.new_frame_headless(800.0, 600.0)
    _binding.render()

    # No window was submitted, so the frame has no draw lists.
    assert _binding.draw_list_count() == 0
    assert _binding.last_error() == ""


def test_headless_frame_rejects_invalid_display_size(context):
    with pytest.raises(_binding.NativeError):
        _binding.new_frame_headless(0.0, 600.0)

    # The error was consumed by the exception; state must stay usable.
    assert _binding.last_error() == ""
    _binding.new_frame_headless(800.0, 600.0)
    _binding.render()
    assert _binding.draw_list_count() == 0


def test_render_without_context_reports_error():
    with pytest.raises(_binding.NativeError):
        _binding.render()

    assert _binding.last_error() == ""
