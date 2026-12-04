"""Headless tests for the input widgets implemented in ``_raw``.

Covers text buffers (UTF-8, empty, long), multiline/hint variants, integer and
floating-point inputs, callback plumbing and the value semantics of
``ImguiProxy`` over the native backend.
"""

from __future__ import annotations

import ctypes
import os

import pytest

from ara_imgui import _binding, _imgui, _raw
from ara_imgui._generated import structs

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
    _raw.set_next_window_size((500, 400))
    visible, _ = _raw.begin("inputs")
    try:
        body(visible)
    finally:
        _raw.end()
    _raw.render()


def test_input_text_roundtrip_and_types(context):
    def body(visible):
        assert visible is True
        changed, value = _raw.input_text("Name", "Michail")
        assert changed is False
        assert value == "Michail"
        assert isinstance(value, str)

    _render_window(body)


def test_input_text_accepts_utf8_and_empty_string(context):
    def body(visible):
        assert _raw.input_text("Cyrillic", "Привет, мир")[1] == "Привет, мир"
        assert _raw.input_text("Empty", "")[1] == ""

    _render_window(body)


def test_input_text_preserves_long_strings(context):
    long_text = "x" * 1500

    def body(visible):
        assert _raw.input_text("Long", long_text)[1] == long_text

    _render_window(body)


def test_input_text_flags_are_passed(context):
    read_only = _raw.InputTextFlags_.read_only

    def body(visible):
        changed, value = _raw.input_text("Read only", "fixed", flags=read_only)
        assert changed is False
        assert value == "fixed"

    _render_window(body)


def test_input_text_multiline_roundtrip(context):
    def body(visible):
        changed, value = _raw.input_text_multiline(
            "Description",
            "line 1\nline 2",
            size=(240, 80),
        )
        assert changed is False
        assert value == "line 1\nline 2"

    _render_window(body)


def test_input_text_with_hint_roundtrip(context):
    def body(visible):
        changed, value = _raw.input_text_with_hint("Search", "type here", "query")
        assert changed is False
        assert value == "query"

    _render_window(body)


def test_input_text_callback_is_invoked(context):
    events = []

    def callback(data):
        events.append((int(data.event_flag), int(data.buf_text_len)))

    for frame in range(3):
        _start_frame()
        _raw.begin("callback window")
        try:
            if frame == 1:
                _binding.function("igSetKeyboardFocusHere")(0)
            changed, value = _raw.input_text(
                "Name",
                "abc",
                flags=_raw.InputTextFlags_.callback_always,
                callback=callback,
            )
            assert changed is False
            assert value == "abc"
        finally:
            _raw.end()
        _raw.render()

    assert events
    assert all(event == int(_raw.InputTextFlags_.callback_always) for event, _ in events)


def test_text_callback_resizes_the_buffer():
    buffer = ctypes.create_string_buffer(b"abc", 4)
    state = {"buffer": buffer, "error": None}
    data = structs.ImGuiInputTextCallbackData()
    data.EventFlag = _raw._CALLBACK_RESIZE
    data.Buf = ctypes.cast(buffer, ctypes.c_void_p)
    data.BufSize = 4
    data.BufTextLen = 3

    callback = _raw._make_text_callback(state, None)
    assert callback(ctypes.pointer(data)) == 0

    assert state["buffer"] is not buffer
    assert len(state["buffer"]) > 4
    assert state["buffer"].value == b"abc"
    assert data.BufSize == len(state["buffer"])


def test_input_int_roundtrip(context):
    def body(visible):
        changed, value = _raw.input_int("Age", 42)
        assert changed is False
        assert value == 42
        assert isinstance(value, int)

    _render_window(body)


def test_input_int_vectors_return_lists(context):
    def body(visible):
        assert _raw.input_int2("Position", [1, 2]) == (False, [1, 2])
        assert _raw.input_int3("Size", (3, 4, 5)) == (False, [3, 4, 5])
        assert _raw.input_int4("Rect", [6, 7, 8, 9]) == (False, [6, 7, 8, 9])

    _render_window(body)


def test_input_float_roundtrip(context):
    def body(visible):
        changed, value = _raw.input_float("Threshold", 0.5)
        assert changed is False
        assert value == pytest.approx(0.5)
        assert isinstance(value, float)

        changed, double_value = _raw.input_double("Precise", 1.25)
        assert changed is False
        assert double_value == pytest.approx(1.25)

    _render_window(body)


def test_input_float_vectors_return_lists(context):
    def body(visible):
        changed, values = _raw.input_float2("Offset", [0.25, 0.75])
        assert changed is False
        assert values == pytest.approx([0.25, 0.75])

        changed, values = _raw.input_float3("Scale", (1.0, 2.0, 3.0))
        assert changed is False
        assert values == pytest.approx([1.0, 2.0, 3.0])

        changed, values = _raw.input_float4("Color", [0.1, 0.2, 0.3, 1.0])
        assert changed is False
        assert values == pytest.approx([0.1, 0.2, 0.3, 1.0])

        changed, values = _raw.input_float2("Vec", _raw.ImVec2(1.5, 2.5))
        assert changed is False
        assert values == pytest.approx([1.5, 2.5])

    _render_window(body)


def test_imgui_proxy_value_semantics_for_inputs(context):
    proxy = _imgui.ImguiProxy(_raw)

    _start_frame()
    _raw.set_next_window_size((500, 400))
    visible, _ = proxy.begin("proxy inputs")
    try:
        assert visible is True
        assert proxy.input_text("Name", "Анна") == "Анна"
        assert proxy.input_text("Name") == "Анна"
        assert proxy.input_text_with_hint("Search", "hint", "") == ""
        assert proxy.input_text_multiline("Notes", "a\nb", size=(200, 80)) == "a\nb"
        assert proxy.input_int("Age", 18) == 18
        assert proxy.input_int2("Position", [1, 2]) == [1, 2]
        assert proxy.input_float("Value", 0.5) == pytest.approx(0.5)
        assert proxy.input_float2("Offset", [0.1, 0.2]) == pytest.approx(
            [0.1, 0.2]
        )
        assert proxy.input_double("Precise", 2.5) == pytest.approx(2.5)
    finally:
        proxy.end()
    proxy.render()
