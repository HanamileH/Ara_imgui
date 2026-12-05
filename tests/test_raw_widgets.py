"""Headless tests for the first widget layer implemented in ``_raw``.

This slice covers the window loop (``begin``/``end``), text, buttons,
checkboxes, separators and the next-window/layout helpers. All tests use a real
Dear ImGui context without a window; the draw data is built but never
submitted.
"""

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
    _raw.set_next_window_size((400, 300))
    visible, _ = _raw.begin("test window")
    try:
        body(visible)
    finally:
        _raw.end()
    _raw.render()


def test_begin_returns_visibility_and_p_open(context):
    _start_frame()
    _raw.set_next_window_size((400, 300))
    visible, p_open = _raw.begin("window")
    try:
        assert visible is True
        assert p_open is None
    finally:
        _raw.end()
    _raw.render()


def test_begin_supports_p_open(context):
    _start_frame()
    visible, p_open = _raw.begin("closable", True)
    try:
        assert visible is True
        assert p_open is True
    finally:
        _raw.end()
    _raw.render()


def test_set_next_window_size_is_applied(context):
    _start_frame()
    _raw.set_next_window_pos((10, 10))
    _raw.set_next_window_size((300, 200))
    visible, _ = _raw.begin("sized")
    try:
        assert visible is True
        size = _raw.get_window_size()
        assert size.x == pytest.approx(300.0)
        assert size.y == pytest.approx(200.0)
    finally:
        _raw.end()
    _raw.render()


def test_text_separator_and_same_line_produce_draw_data(context):
    def body(visible):
        assert visible is True
        _raw.text("hello")
        _raw.same_line()
        _raw.text("world")
        _raw.separator()

    _render_window(body)

    draw_data = _raw.get_draw_data()
    assert draw_data is not None
    assert draw_data.cmd_lists.size > 0
    assert draw_data.total_vtx_count > 0


def test_text_accepts_utf8_and_non_string_values(context):
    _render_window(
        lambda visible: (
            _raw.text("Привет, мир"),
            _raw.text(123),
        )
    )

    draw_data = _raw.get_draw_data()
    assert draw_data is not None
    assert draw_data.total_vtx_count > 0


def test_buttons_return_bool(context):
    def body(visible):
        assert isinstance(visible, bool)
        assert _raw.button("Click") is False
        assert _raw.button("Wide", (120, 30)) is False
        assert _raw.small_button("Small") is False
        assert _raw.invisible_button("hit", (40, 40)) is False

    _render_window(body)


def test_checkbox_returns_changed_and_value(context):
    def body(visible):
        changed, value = _raw.checkbox("Enabled", True)
        assert changed is False
        assert value is True

        changed, value = _raw.checkbox("Disabled", False)
        assert changed is False
        assert value is False

    _render_window(body)


def test_checkbox_flags_returns_changed_and_mask(context):
    def body(visible):
        changed, flags = _raw.checkbox_flags("Option A", 1, 1)
        assert changed is False
        assert flags == 1

    _render_window(body)


def test_layout_helpers_accept_imvec2_and_tuples(context):
    _start_frame()
    _raw.set_next_window_pos(_raw.ImVec2(1, 2), 0, _raw.ImVec2(0, 0))
    _raw.set_next_window_pos((3, 4))
    _raw.set_next_window_size(_raw.ImVec2(200, 100))
    _raw.set_next_window_size((210, 110))

    visible, _ = _raw.begin("layout")
    try:
        assert visible is True
        size = _raw.get_window_size()
        assert (size.x, size.y) == pytest.approx((210.0, 110.0))
    finally:
        _raw.end()
    _raw.render()


def test_imgui_proxy_value_semantics_work_over_raw(context):
    proxy = _imgui.ImguiProxy(_raw)

    _start_frame()
    _raw.set_next_window_size((400, 300))
    visible, _ = proxy.begin("proxy window")
    try:
        assert visible is True
        assert proxy.checkbox("Flag", True) is True
        assert proxy.checkbox_flags("Bit", 1, 1) == 1
        assert proxy.button("Button") is False
        assert proxy.text("text") is None
        proxy.separator()
        proxy.same_line()
    finally:
        proxy.end()
    proxy.render()
