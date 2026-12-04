"""Headless tests for sliders and drag widgets in ``_raw``."""

from __future__ import annotations

import os

import pytest

from ara_imgui import _binding, _imgui, _raw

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


@pytest.fixture()
def context():
    handle = _raw.create_context()
    try:
        yield handle
    finally:
        _raw.destroy_context(handle)


def _start_frame() -> None:
    io = _raw.get_io()
    io.display_size = (640, 480)
    io.delta_time = 1 / 60
    _raw.new_frame()


def _render_window(body) -> None:
    _start_frame()
    _raw.set_next_window_pos((20, 20))
    _raw.set_next_window_size((560, 460))
    visible, _ = _raw.begin("sliders")
    try:
        body(visible)
    finally:
        _raw.end()
    _raw.render()


def test_slider_int_scalar(context):
    def body(visible):
        assert visible is True
        assert _raw.slider_int("Volume", 50, 0, 100) == (False, 50)
        assert _raw.slider_int("Volume2", 5, 0, 10, format="%03d") == (False, 5)

    _render_window(body)


def test_slider_int_vectors(context):
    def body(visible):
        assert _raw.slider_int2("Size", [320, 240], 0, 1000) == (
            False,
            [320, 240],
        )
        assert _raw.slider_int3("Triple", (1, 2, 3), 0, 10) == (
            False,
            [1, 2, 3],
        )
        assert _raw.slider_int4("Quad", [4, 5, 6, 7], 0, 10) == (
            False,
            [4, 5, 6, 7],
        )

    _render_window(body)


def test_v_slider_int(context):
    def body(visible):
        assert _raw.v_slider_int("Vertical", (20, 100), 50, 0, 100) == (
            False,
            50,
        )

    _render_window(body)


def test_slider_float_scalar(context):
    def body(visible):
        changed, value = _raw.slider_float("Threshold", 0.5, 0.0, 1.0)
        assert changed is False
        assert value == pytest.approx(0.5)

        changed, value = _raw.slider_float(
            "Formatted", 0.25, 0.0, 1.0, format="%.2f"
        )
        assert changed is False
        assert value == pytest.approx(0.25)

    _render_window(body)


def test_slider_float_vectors_and_imvec2(context):
    def body(visible):
        changed, values = _raw.slider_float2(
            "Offset", [0.25, 0.75], 0.0, 1.0
        )
        assert changed is False
        assert values == pytest.approx([0.25, 0.75])

        changed, values = _raw.slider_float3(
            "Scale", (0.1, 0.2, 0.3), 0.0, 1.0
        )
        assert changed is False
        assert values == pytest.approx([0.1, 0.2, 0.3])

        changed, values = _raw.slider_float4(
            "Color", [0.1, 0.2, 0.3, 1.0], 0.0, 1.0
        )
        assert changed is False
        assert values == pytest.approx([0.1, 0.2, 0.3, 1.0])

        changed, values = _raw.slider_float2(
            "Vec", _raw.ImVec2(0.4, 0.6), 0.0, 1.0
        )
        assert changed is False
        assert values == pytest.approx([0.4, 0.6])

    _render_window(body)


def test_slider_angle(context):
    def body(visible):
        changed, radians = _raw.slider_angle("Angle", 0.5)
        assert changed is False
        assert radians == pytest.approx(0.5)

        changed, radians = _raw.slider_angle(
            "Limited", 0.0, v_degrees_min=-90.0, v_degrees_max=90.0
        )
        assert changed is False
        assert radians == pytest.approx(0.0)

    _render_window(body)


def test_v_slider_float(context):
    def body(visible):
        changed, value = _raw.v_slider_float(
            "Vertical", (20, 100), 0.5, 0.0, 1.0
        )
        assert changed is False
        assert value == pytest.approx(0.5)

    _render_window(body)


def test_drag_int_scalar_and_vectors(context):
    def body(visible):
        assert _raw.drag_int("Count", 5, v_min=0, v_max=100) == (False, 5)
        assert _raw.drag_int2("Pair", [1, 2], v_min=0, v_max=100) == (
            False,
            [1, 2],
        )
        assert _raw.drag_int3("Triple", (3, 4, 5), v_min=0, v_max=100) == (
            False,
            [3, 4, 5],
        )
        assert _raw.drag_int4("Quad", [6, 7, 8, 9], v_min=0, v_max=100) == (
            False,
            [6, 7, 8, 9],
        )

    _render_window(body)


def test_drag_int_range(context):
    def body(visible):
        changed, values = _raw.drag_int_range2(
            "Range",
            10,
            20,
            v_min=0,
            v_max=100,
            format_max="%d",
        )
        assert changed is False
        assert values == (10, 20)

    _render_window(body)


def test_drag_float_scalar_and_vectors(context):
    def body(visible):
        changed, value = _raw.drag_float("Speed", 1.5, v_min=0.0, v_max=10.0)
        assert changed is False
        assert value == pytest.approx(1.5)

        changed, values = _raw.drag_float2(
            "Offset", [0.25, 0.75], v_min=0.0, v_max=1.0
        )
        assert changed is False
        assert values == pytest.approx([0.25, 0.75])

        changed, values = _raw.drag_float3(
            "Scale", (1.0, 2.0, 3.0), v_min=0.0, v_max=10.0
        )
        assert changed is False
        assert values == pytest.approx([1.0, 2.0, 3.0])

        changed, values = _raw.drag_float4(
            "Color", [0.1, 0.2, 0.3, 1.0], v_min=0.0, v_max=1.0
        )
        assert changed is False
        assert values == pytest.approx([0.1, 0.2, 0.3, 1.0])

    _render_window(body)


def test_drag_float_range(context):
    def body(visible):
        changed, values = _raw.drag_float_range2(
            "Exposure",
            0.2,
            0.8,
            v_min=0.0,
            v_max=1.0,
            format_max="%.1f",
        )
        assert changed is False
        assert values == pytest.approx((0.2, 0.8))

    _render_window(body)


def test_imgui_proxy_value_semantics_for_sliders(context):
    proxy = _imgui.ImguiProxy(_raw)

    _start_frame()
    _raw.set_next_window_size((560, 460))
    visible, _ = proxy.begin("proxy sliders")
    try:
        assert visible is True
        assert proxy.slider_int("Volume", 50, 0, 100) == 50
        assert proxy.slider_float("Threshold", 0.5, 0.0, 1.0) == pytest.approx(
            0.5
        )
        assert proxy.slider_float2(
            "Offset", [0.2, 0.8], 0.0, 1.0
        ) == pytest.approx([0.2, 0.8])
        assert proxy.v_slider_int("Vertical int", (20, 100), 50, 0, 100) == 50
        assert proxy.v_slider_float(
            "Vertical float", (20, 100), 0.5, 0.0, 1.0
        ) == pytest.approx(0.5)
        assert proxy.slider_angle("Angle", 0.5) == pytest.approx(0.5)
        assert proxy.drag_int("Count", 5, v_min=0, v_max=100) == 5
        assert proxy.drag_float("Speed", 1.5, v_min=0.0, v_max=10.0) == pytest.approx(
            1.5
        )
        assert proxy.drag_int_range2(
            "Int range", 10, 20, v_min=0, v_max=100
        ) == (10, 20)
        assert proxy.drag_float_range2(
            "Float range", 0.2, 0.8, v_min=0.0, v_max=1.0
        ) == pytest.approx((0.2, 0.8))
    finally:
        proxy.end()
    proxy.render()
