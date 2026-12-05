"""Headless tests for the remaining widget layer in ``_raw``.

Covers color editors/pickers, combo and list boxes, radio/selectable/menu
items, trees and collapsing headers, child windows, menus, tabs, tables and
the legacy columns API. All tests drive a real Dear ImGui context without a
window; draw data is built but never submitted.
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
    io.display_size = (800, 600)
    io.delta_time = 1 / 60
    _raw.new_frame()


def _render_window(body, flags: int = 0) -> None:
    _start_frame()
    _raw.set_next_window_pos((20, 20))
    _raw.set_next_window_size((700, 560))
    visible, _ = _raw.begin("containers", flags=flags)
    try:
        body(visible)
    finally:
        _raw.end()
    _raw.render()


def test_color_edit_and_picker_roundtrip(context):
    def body(visible):
        assert visible is True

        for widget in (
            _raw.color_edit3,
            _raw.color_picker3,
        ):
            changed, values = widget("RGB", (0.1, 0.2, 0.3))
            assert changed is False
            assert values == pytest.approx([0.1, 0.2, 0.3])

        for widget in (
            _raw.color_edit4,
            _raw.color_picker4,
        ):
            changed, values = widget("RGBA", [0.1, 0.2, 0.3, 0.4])
            assert changed is False
            assert values == pytest.approx([0.1, 0.2, 0.3, 0.4])

    _render_window(body)


def test_color_picker4_accepts_a_reference_color(context):
    def body(visible):
        changed, values = _raw.color_picker4(
            "Picker",
            [0.5, 0.5, 0.5, 1.0],
            ref_col=[1.0, 0.0, 0.0, 1.0],
        )
        assert changed is False
        assert values == pytest.approx([0.5, 0.5, 0.5, 1.0])

    _render_window(body)


def test_color_edit_accepts_imvec4(context):
    def body(visible):
        changed, values = _raw.color_edit3(
            "Vec", _raw.ImVec4(1.0, 0.5, 0.0, 1.0)
        )
        assert changed is False
        assert values == pytest.approx([1.0, 0.5, 0.0])

        changed, values = _raw.color_edit4(
            "Vec4", _raw.ImVec4(1.0, 0.5, 0.0, 0.25)
        )
        assert changed is False
        assert values == pytest.approx([1.0, 0.5, 0.0, 0.25])

    _render_window(body)


def test_color_and_arrow_buttons(context):
    def body(visible):
        assert _raw.color_button("swatch", [1.0, 0.5, 0.0, 1.0]) is False
        assert _raw.arrow_button("left", 0) is False

    _render_window(body)


def test_combo_with_sequence_and_zero_separated_items(context):
    def body(visible):
        changed, current = _raw.combo("Options", 1, ["One", "Two", "Three"])
        assert changed is False
        assert current == 1

        changed, current = _raw.combo(
            "Cyrillic", 0, ["Первый", "Второй"]
        )
        assert changed is False
        assert current == 0

        changed, current = _raw.combo(
            "Zeros", 1, "First\0Second\0Third\0"
        )
        assert changed is False
        assert current == 1

    _render_window(body)


def test_list_box_roundtrip(context):
    def body(visible):
        changed, current = _raw.list_box("Names", 1, ["Ann", "Bob"])
        assert changed is False
        assert current == 1

    _render_window(body)


def test_radio_button_overloads(context):
    def body(visible):
        assert _raw.radio_button("Enabled", True) is False
        assert _raw.radio_button("Disabled", False) is False
        assert _raw.radio_button("Mode", 1, 1) == (False, 1)

    _render_window(body)


def test_selectable_and_menu_item(context):
    def body(visible):
        assert _raw.selectable("Row") is False
        assert _raw.selectable("Selected", True) == (False, True)

        assert _raw.menu_item("Exit") is False
        assert _raw.menu_item("Copy", "Ctrl+C") is False
        assert _raw.menu_item("Bold", None, True) == (False, True)

    _render_window(body)


def test_collapsing_headers_and_trees(context):
    def body(visible):
        open_flag = int(_raw.TreeNodeFlags_.default_open)

        assert _raw.collapsing_header("Closed") is False
        assert _raw.collapsing_header("Open", open_flag) is True

        assert _raw.tree_node("collapsed") is False
        assert _raw.tree_node_ex("open", open_flag) is True
        _raw.tree_pop()

        # The (str_id, fmt) overload pushes its own ID.
        if _raw.tree_node("node_id", f"Formatted {1}"):
            _raw.text("child")
            _raw.tree_pop()

        _raw.tree_push("pushed")
        _raw.text("manual")
        _raw.tree_pop()

    _render_window(body)


def test_child_window_is_balanced(context):
    def body(visible):
        child_visible = _raw.begin_child("Log", (0, 100))
        try:
            assert isinstance(child_visible, bool)
            _raw.text("inside")
        finally:
            _raw.end_child()

    _render_window(body)


def test_menu_bar_and_menu(context):
    def body(visible):
        assert _raw.begin_menu_bar() is True
        try:
            if _raw.begin_menu("File"):
                try:
                    assert _raw.menu_item("Exit") is False
                finally:
                    _raw.end_menu()
        finally:
            _raw.end_menu_bar()

    _render_window(body, flags=int(_raw.WindowFlags_.menu_bar))


def test_tab_bar_and_tab_item(context):
    def body(visible):
        assert _raw.begin_tab_bar("tabs") is True
        try:
            selected, p_open = _raw.begin_tab_item("First")
            assert p_open is None
            if selected:
                try:
                    _raw.text("first tab")
                finally:
                    _raw.end_tab_item()
        finally:
            _raw.end_tab_bar()

    _render_window(body)


def test_table_layout(context):
    def body(visible):
        assert _raw.begin_table("table", 2) is True
        try:
            _raw.table_setup_column("Name")
            _raw.table_setup_column("Age")
            _raw.table_headers_row()

            _raw.table_next_row()
            assert _raw.table_next_column() is True
            _raw.text("Ann")
            assert _raw.table_next_column() is True
            _raw.text("42")
        finally:
            _raw.end_table()

    _render_window(body)


def test_legacy_columns(context):
    def body(visible):
        _raw.columns(3, "cols", True)
        try:
            assert _raw.get_columns_count() == 3
            _raw.text("first")
            _raw.next_column()
            assert _raw.get_column_index() == 1
        finally:
            _raw.columns(1)

    _render_window(body)


def test_progress_bar_tooltip_and_hover(context):
    def body(visible):
        _raw.progress_bar(0.5)
        _raw.progress_bar(0.25, size_arg=(120, 0), overlay="25%")
        assert _raw.is_item_hovered() is False
        _raw.set_tooltip("tip")

    _render_window(body)


def test_popups(context):
    def body(visible):
        _raw.open_popup("regular")
        if _raw.begin_popup("regular"):
            try:
                _raw.text("popup")
            finally:
                _raw.end_popup()

        _raw.open_popup("modal")
        modal_visible, p_open = _raw.begin_popup_modal("modal")
        assert p_open is None
        if modal_visible:
            try:
                _raw.text("modal")
            finally:
                _raw.end_popup()

    _render_window(body)


def test_imgui_proxy_value_semantics_for_remaining_widgets(context):
    proxy = _imgui.ImguiProxy(_raw)

    _start_frame()
    _raw.set_next_window_size((700, 560))
    visible, _ = proxy.begin("proxy containers")
    try:
        assert visible is True

        assert proxy.color_edit3("Color", [1.0, 0.5, 0.0]) == pytest.approx(
            [1.0, 0.5, 0.0]
        )
        assert proxy.color_edit3("Color") == pytest.approx([1.0, 0.5, 0.0])
        assert proxy.color_picker4("Picker", [0.1, 0.2, 0.3, 0.4]) == pytest.approx(
            [0.1, 0.2, 0.3, 0.4]
        )
        assert proxy.combo("Mode", 1, ["One", "Two"]) == 1
        assert proxy.combo("Mode", items=["One", "Two"]) == 1
        assert proxy.list_box("Names", 1, ["Ann", "Bob"]) == 1

        assert proxy.radio_button("Mode option", True) is False
        assert proxy.button("Click") is False
    finally:
        proxy.end()
    proxy.render()
