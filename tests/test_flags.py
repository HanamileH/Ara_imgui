"""Contract tests for the grouped flag enums in ``ara_imgui.flags``.

The groups must be backed by the generated cimgui enums and expose only the
``imgui_bundle``-style snake_case member names, without importing
``imgui_bundle`` at runtime.
"""

import ast
import enum
import types
from pathlib import Path

import pytest

from ara_imgui import _enums, flags
from ara_imgui._generated import enums, public_enums

GROUPS = {
    "backend": "ImGuiBackendFlags_",
    "button": "ImGuiButtonFlags_",
    "child": "ImGuiChildFlags_",
    "color_edit": "ImGuiColorEditFlags_",
    "combo": "ImGuiComboFlags_",
    "config": "ImGuiConfigFlags_",
    "dock_node": "ImGuiDockNodeFlags_",
    "drag_drop": "ImGuiDragDropFlags_",
    "draw": "ImDrawFlags_",
    "draw_list": "ImDrawListFlags_",
    "focused": "ImGuiFocusedFlags_",
    "font": "ImFontFlags_",
    "font_atlas": "ImFontAtlasFlags_",
    "hovered": "ImGuiHoveredFlags_",
    "input": "ImGuiInputFlags_",
    "input_text": "ImGuiInputTextFlags_",
    "item": "ImGuiItemFlags_",
    "list_clipper": "ImGuiListClipperFlags_",
    "multi_select": "ImGuiMultiSelectFlags_",
    "popup": "ImGuiPopupFlags_",
    "selectable": "ImGuiSelectableFlags_",
    "slider": "ImGuiSliderFlags_",
    "tab_bar": "ImGuiTabBarFlags_",
    "tab_item": "ImGuiTabItemFlags_",
    "table": "ImGuiTableFlags_",
    "table_column": "ImGuiTableColumnFlags_",
    "table_row": "ImGuiTableRowFlags_",
    "tree_node": "ImGuiTreeNodeFlags_",
    "viewport": "ImGuiViewportFlags_",
    "window": "ImGuiWindowFlags_",
}


def test_flags_is_a_module():
    assert isinstance(flags, types.ModuleType)


def test_all_thirty_groups_are_exposed():
    assert set(GROUPS) == set(_enums.GROUPS)
    assert len(GROUPS) == 30


def test_groups_map_to_public_enums():
    for group, enum_name in GROUPS.items():
        expected = getattr(public_enums, enum_name)
        assert getattr(flags, group) is expected
        assert _enums.GROUP_CLASSES[group] is expected


def test_every_group_is_an_enum_class():
    for group in GROUPS:
        group_enum = getattr(flags, group)
        assert isinstance(group_enum, type)
        assert issubclass(group_enum, enum.IntFlag)
        assert hasattr(group_enum, "__members__")


def test_every_c_member_has_a_snake_case_twin():
    for group, enum_name in GROUPS.items():
        c_enum = getattr(enums, enum_name)
        public_enum = getattr(flags, group)
        assert len(public_enum.__members__) == len(c_enum.__members__)
        for member_name, member in c_enum.__members__.items():
            alias = _enums._snake_case(member_name.removeprefix(enum_name))
            assert hasattr(public_enum, alias), (group, member_name, alias)
            assert int(getattr(public_enum, alias)) == int(member)


def test_public_enum_source_declares_only_snake_case_members():
    """IDE completion only sees class-body names, so the public source matters.

    The public classes must be declared in ``_generated/public_enums.py`` with
    snake_case members only; the C spellings stay in ``_generated/enums.py``.
    """
    tree = ast.parse(Path(public_enums.__file__).read_text(encoding="utf-8"))
    declarations: dict[str, set[str]] = {}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        names: set[str] = set()
        for statement in node.body:
            if isinstance(statement, ast.Assign):
                names.update(
                    target.id
                    for target in statement.targets
                    if isinstance(target, ast.Name)
                )
        declarations[node.name] = names

    assert set(declarations) == set(GROUPS.values())
    for group, enum_name in GROUPS.items():
        declared = declarations[enum_name]
        c_enum = getattr(enums, enum_name)
        for name in declared:
            assert name == name.lower(), (group, name)
        for member_name in c_enum.__members__:
            alias = _enums._snake_case(member_name.removeprefix(enum_name))
            assert alias in declared, (group, member_name, alias)


def test_c_member_names_live_only_in_the_c_mirror():
    assert int(enums.ImGuiInputTextFlags_.ImGuiInputTextFlags_Password) == int(
        flags.input_text.password
    )
    assert int(enums.ImGuiWindowFlags_.ImGuiWindowFlags_NoTitleBar) == int(
        flags.window.no_title_bar
    )
    assert not hasattr(flags.input_text, "ImGuiInputTextFlags_Password")
    assert not hasattr(flags.window, "ImGuiWindowFlags_NoTitleBar")


def test_imgui_reexports_the_same_public_enum_classes():
    from ara_imgui import imgui

    assert imgui.WindowFlags_ is flags.window
    assert imgui.SliderFlags_ is flags.slider
    assert imgui.InputTextFlags_ is flags.input_text


def test_flag_values_can_be_combined():
    combined = (
        flags.input_text.chars_uppercase
        | flags.input_text.chars_no_blank
        | flags.input_text.password
    )

    assert combined & flags.input_text.chars_uppercase
    assert combined & flags.input_text.chars_no_blank
    assert combined & flags.input_text.password


def test_backend_flags_used_by_headless_mode():
    assert int(flags.backend.renderer_has_textures) == 16


def _imports_module(path: Path, module: str) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(
            alias.name.split(".")[0] == module for alias in node.names
        ):
            return True
        if (
            isinstance(node, ast.ImportFrom)
            and node.module
            and node.module.split(".")[0] == module
        ):
            return True
    return False


def test_flags_module_has_no_imgui_bundle_import():
    assert not _imports_module(Path(flags.__file__), "imgui_bundle")


def test_values_match_imgui_bundle_when_installed():
    raw_imgui = pytest.importorskip("imgui_bundle").imgui
    for group, enum_name in GROUPS.items():
        # imgui_bundle exposes the public classes without the ``ImGui`` prefix,
        # except for the ImDraw* groups whose C names already start with ``Im``.
        reference_name = enum_name.removeprefix("ImGui")
        reference = getattr(raw_imgui, reference_name)
        ours = getattr(flags, group)
        for name, member in reference.__members__.items():
            assert hasattr(ours, name), (group, name)
            assert int(getattr(ours, name)) == int(member), (group, name)
