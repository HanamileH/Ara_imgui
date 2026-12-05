"""Tests for the native windowed runner (GLFW + OpenGL3).

The runner opens a real (but usually hidden) GLFW window. The tests are skipped
with a clear reason on machines without a usable OpenGL display; set
``ARA_IMGUI_REQUIRE_WINDOW=1`` to turn that skip into a failure in CI.
"""

from __future__ import annotations

import math
import os

import pytest

from ara_imgui import _binding, _raw, _runner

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


def _run(**kwargs):
    """Run the windowed backend, skipping when this host has no GL display."""
    try:
        return _runner.run(**kwargs)
    except _runner.RunnerError as error:
        message = str(error)
        unavailable = any(
            marker in message
            for marker in (
                "glfwInit",
                "glfwCreateWindow",
                "OpenGL",
                "GLX",
                "WGL",
            )
        )
        if not unavailable:
            raise
        if os.environ.get("ARA_IMGUI_REQUIRE_WINDOW") == "1":
            raise
        pytest.skip(f"windowed backend unavailable on this host: {message}")


@pytest.fixture(scope="module")
def window_ready():
    _run(title="runner probe", width=64, height=64, visible=False, max_frames=1)


def test_runner_keeps_the_default_pixel_font_pixel_aligned(window_ready):
    """The built-in ProggyClean font must not be scaled off its 13 px grid."""
    samples = []

    def render():
        style = _raw.get_style()
        samples.append(
            (
                style.font_size_base,
                style.font_scale_dpi,
                _binding.function("igGetFontSize")(),
            )
        )

    _run(
        title="runner default font",
        width=320,
        height=200,
        visible=False,
        render=render,
        max_frames=1,
    )

    assert samples
    base, dpi_scale, rendered_size = samples[0]
    assert base == pytest.approx(13.0)
    # The rasterized height is a whole number of physical pixels; a fractional
    # size such as 13 * 1.25 = 16.25 resamples the pixel font and blurs it.
    assert rendered_size == pytest.approx(math.floor(rendered_size + 0.5))
    assert rendered_size == pytest.approx(math.floor(base * dpi_scale + 0.5))


def test_runner_calls_update_then_render_per_frame(window_ready):
    events = []

    _run(
        title="runner callbacks",
        width=320,
        height=200,
        visible=False,
        update=lambda: events.append("update"),
        render=lambda: events.append("render"),
        max_frames=2,
    )

    assert events == ["update", "render", "update", "render"]


def test_runner_calls_terminate_after_the_loop(window_ready):
    events = []

    _run(
        title="runner terminate",
        width=320,
        height=200,
        visible=False,
        render=lambda: None,
        terminate=lambda: events.append("terminate"),
        max_frames=1,
    )

    assert events == ["terminate"]


def test_runner_submits_frames_and_initializes_backends(window_ready):
    captured = {"frames": [], "backend_flags": []}

    def render():
        captured["frames"].append(_raw.get_frame_count())
        captured["backend_flags"].append(int(_raw.get_io().backend_flags))
        _raw.text("windowed backend")

    _run(
        title="runner draw data",
        width=320,
        height=200,
        visible=False,
        render=render,
        max_frames=3,
    )

    assert captured["frames"] == [1, 2, 3]
    assert all(
        flags & int(_raw.BackendFlags_.renderer_has_textures)
        for flags in captured["backend_flags"]
    )


def test_runner_enables_docking_and_disables_multi_viewport(window_ready):
    flags = []

    def render():
        flags.append(int(_raw.get_io().config_flags))

    _run(
        title="runner docking",
        width=320,
        height=200,
        visible=False,
        render=render,
        max_frames=1,
    )

    assert flags
    assert flags[0] & int(_raw.ConfigFlags_.docking_enable)
    assert not flags[0] & int(_raw.ConfigFlags_.viewports_enable)


def test_runner_propagates_python_exceptions(window_ready):
    events = []

    def render():
        events.append("render")
        raise ValueError("boom from render")

    with pytest.raises(ValueError, match="boom from render"):
        _run(
            title="runner exception",
            width=320,
            height=200,
            visible=False,
            render=render,
            terminate=lambda: events.append("terminate"),
            max_frames=10,
        )

    assert events == ["render", "terminate"]


def test_runner_reports_a_missing_font(window_ready):
    with pytest.raises(_runner.RunnerError, match="font"):
        _run(
            title="runner font",
            width=320,
            height=200,
            visible=False,
            font_path="definitely-missing-font.ttf",
            max_frames=1,
        )
