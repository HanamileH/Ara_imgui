"""Headless contract for the native ``_raw`` backend.

The tests create a real Dear ImGui context without a window, drive a frame
through the public ``_raw`` module and verify the struct view layer used by
``_imgui``.
"""

from __future__ import annotations

import ast
import os
from pathlib import Path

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


def test_raw_module_is_the_default_proxy_backend():
    assert _imgui.ImguiProxy().raw is _raw
    assert _imgui.ImguiProxy(_raw).raw is _raw


def test_raw_implements_every_wrapped_widget():
    assert set(_imgui.CHANGED_WIDGETS) <= set(dir(_raw))
    assert set(_imgui.LABEL_WIDGETS) <= set(dir(_raw))
    assert set(_imgui.VALUE_SPECS) <= set(dir(_raw))


def test_raw_exposes_the_documented_helper_functions():
    helpers = {
        "begin",
        "begin_child",
        "begin_table",
        "columns",
        "create_context",
        "end",
        "end_child",
        "end_table",
        "get_column_index",
        "get_columns_count",
        "get_io",
        "get_main_viewport",
        "is_item_hovered",
        "new_frame",
        "next_column",
        "progress_bar",
        "radio_button",
        "render",
        "set_next_window_pos",
        "set_next_window_size",
        "set_tooltip",
        "text",
        "tree_node_ex",
        "tree_pop",
    }

    assert helpers <= set(dir(_raw))


def test_imgui_core_does_not_import_imgui_bundle():
    tree = ast.parse(Path(_imgui.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert not any(
                alias.name.split(".")[0] == "imgui_bundle" for alias in node.names
            )
        elif isinstance(node, ast.ImportFrom):
            assert not (
                node.module and node.module.split(".")[0] == "imgui_bundle"
            )


def test_io_struct_view_accepts_snake_case_values(context):
    io = _raw.get_io()
    io.display_size = (400, 300)
    io.delta_time = 1 / 30

    assert io.display_size.x == 400.0
    assert io.display_size.y == 300.0
    assert io.delta_time == pytest.approx(1 / 30)


def test_struct_views_reuse_the_cached_field_map(context):
    # The map depends only on the struct layout; per-frame views must not
    # rebuild it (ImGuiIO has 116 fields).
    first = _raw.get_io()
    second = _raw.get_io()

    assert first._fields is second._fields


def test_headless_frame_renders_without_a_window(context):
    io = _raw.get_io()
    io.display_size = (800, 600)
    io.delta_time = 1 / 60

    _raw.new_frame()
    _raw.render()

    draw_data = _raw.get_draw_data()
    assert draw_data is not None
    assert draw_data.valid
    assert draw_data.cmd_lists.size == 0
    assert _raw.get_frame_count() == 1


def test_main_viewport_tracks_the_headless_display_size(context):
    io = _raw.get_io()
    io.display_size = (1024, 768)
    io.delta_time = 1 / 60

    _raw.new_frame()
    _raw.render()

    viewport = _raw.get_main_viewport()
    assert viewport.size.x == 1024.0
    assert viewport.size.y == 768.0


def test_raw_exposes_the_public_flag_spellings(context):
    assert _raw.WindowFlags_.no_title_bar
    assert _raw.BackendFlags_.renderer_has_textures
    assert _raw.ImVec2(1, 2).x == 1.0


def test_style_view_is_mutable(context):
    style = _raw.get_style()
    original = style.frame_rounding

    style.frame_rounding = 7.0
    assert _raw.get_style().frame_rounding == 7.0

    style.frame_rounding = original
    assert _raw.get_style().frame_rounding == original
    assert len(style.colors) == 63


def test_set_next_item_open_controls_a_tree_node(context):
    _raw.get_io().display_size = (400, 300)
    _raw.get_io().delta_time = 1 / 60

    _raw.new_frame()
    _raw.set_next_item_open(True)
    assert _raw.tree_node("open node") is True
    _raw.tree_pop()
    _raw.render()

    _raw.new_frame()
    _raw.set_next_item_open(False)
    assert _raw.tree_node("open node") is False
    _raw.render()


def test_public_modules_do_not_import_imgui_bundle():
    package = Path(_raw.__file__).parent
    for name in ("imgui.py", "app.py", "theme.py", "_runner.py", "_imgui.py"):
        tree = ast.parse((package / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert not any(
                    alias.name.split(".")[0] == "imgui_bundle"
                    for alias in node.names
                ), name
            elif isinstance(node, ast.ImportFrom):
                assert not (
                    node.module
                    and node.module.split(".")[0] == "imgui_bundle"
                ), name
