"""Contract tests for the grouped flag enums in ``ara_imgui.flags``.

The groups must be backed by the generated cimgui enums and expose the
``imgui_bundle``-style snake_case member names, without importing
``imgui_bundle`` at runtime.
"""

import ast
import enum
import types
from pathlib import Path

import pytest

from ara_imgui import _enums, flags
from ara_imgui._generated import enums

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


def test_groups_map_to_generated_enums():
    for group, enum_name in GROUPS.items():
        expected = getattr(enums, enum_name)
        assert getattr(flags, group) is expected
        assert _enums.GROUP_CLASSES[group] is expected


def test_every_group_is_an_enum_class():
    for group in GROUPS:
        group_enum = getattr(flags, group)
        assert isinstance(group_enum, type)
        assert issubclass(group_enum, enum.IntFlag)
        assert hasattr(group_enum, "__members__")


def test_every_member_has_the_snake_case_alias():
    for group, enum_name in GROUPS.items():
        group_enum = getattr(flags, group)
        for member_name, member in group_enum.__members__.items():
            # ``__members__`` also contains the snake_case aliases themselves.
            if not member_name.startswith(enum_name):
                continue
            short = member_name[len(enum_name) :]
            alias = _enums._snake_case(short)
            assert hasattr(group_enum, alias), (group, member_name, alias)
            assert getattr(group_enum, alias) is member


def test_generated_source_declares_the_snake_case_aliases():
    """The aliases must be real class members, not runtime ``setattr``.

    Type checkers and IDE completion only see names declared in the class body,
    so every public alias has to be present in ``_generated/enums.py``.
    """
    tree = ast.parse(Path(enums.__file__).read_text(encoding="utf-8"))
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

    for group, enum_name in GROUPS.items():
        declared = declarations[enum_name]
        group_enum = getattr(flags, group)
        for member_name in group_enum.__members__:
            if not member_name.startswith(enum_name):
                continue
            alias = _enums._snake_case(member_name.removeprefix(enum_name))
            assert alias in declared, (group, member_name, alias)


def test_c_member_names_are_still_available():
    assert flags.input_text.ImGuiInputTextFlags_Password is flags.input_text.password
    assert flags.window.ImGuiWindowFlags_NoTitleBar is flags.window.no_title_bar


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
