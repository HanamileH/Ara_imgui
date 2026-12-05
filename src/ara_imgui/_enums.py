"""Public spellings of the generated cimgui enum groups.

The generator keeps the C member names (``ImGuiWindowFlags_NoTitleBar``) and
emits the ``imgui_bundle`` spellings (``WindowFlags_.no_title_bar``) as real
members of the generated ``IntFlag`` classes. Keeping the aliases in the class
body is what makes them visible to type checkers and IDE completion; this
module only re-exports the classes under the public unabbreviated names.

``_public_enum`` still installs a missing alias at import time, so an older or
hand-edited generated module keeps working, but the generated file already
contains every alias.
"""

from __future__ import annotations

import re
from enum import Enum
from typing import TypeVar

from ._generated import enums as _enums

_E = TypeVar("_E", bound=Enum)

__all__ = [
    "GROUPS",
    "BackendFlags_",
    "ButtonFlags_",
    "ChildFlags_",
    "ColorEditFlags_",
    "ComboFlags_",
    "ConfigFlags_",
    "DockNodeFlags_",
    "DragDropFlags_",
    "FocusedFlags_",
    "FontAtlasFlags_",
    "FontFlags_",
    "HoveredFlags_",
    "ImDrawFlags_",
    "ImDrawListFlags_",
    "InputFlags_",
    "InputTextFlags_",
    "ItemFlags_",
    "ListClipperFlags_",
    "MultiSelectFlags_",
    "PopupFlags_",
    "SelectableFlags_",
    "SliderFlags_",
    "TabBarFlags_",
    "TabItemFlags_",
    "TableColumnFlags_",
    "TableFlags_",
    "TableRowFlags_",
    "TreeNodeFlags_",
    "ViewportFlags_",
    "WindowFlags_",
]


def _snake_case(name: str) -> str:
    """Convert a C enum member suffix to the ``imgui_bundle`` spelling."""
    name = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return name.lower()


def _public_enum(enum_class: type[_E]) -> type[_E]:
    """Return a generated enum class with snake_case member aliases."""
    # Generated class names already end with ``_`` (``ImGuiWindowFlags_``),
    # and so do their C member names.
    prefix = enum_class.__name__
    for member_name, member in enum_class.__members__.items():
        short = member_name.removeprefix(prefix)
        alias = _snake_case(short)
        if alias and not hasattr(enum_class, alias):
            setattr(enum_class, alias, member)
    return enum_class


#: Public group name -> generated enum class. ``flags`` exposes the same map.
GROUPS: dict[str, str] = {
    # Windows and containers
    "window": "ImGuiWindowFlags_",
    "child": "ImGuiChildFlags_",
    "popup": "ImGuiPopupFlags_",
    # Widgets
    "button": "ImGuiButtonFlags_",
    "combo": "ImGuiComboFlags_",
    "input": "ImGuiInputFlags_",
    "input_text": "ImGuiInputTextFlags_",
    "item": "ImGuiItemFlags_",
    "list_clipper": "ImGuiListClipperFlags_",
    "multi_select": "ImGuiMultiSelectFlags_",
    "selectable": "ImGuiSelectableFlags_",
    "slider": "ImGuiSliderFlags_",
    "tree_node": "ImGuiTreeNodeFlags_",
    # Tables and tabs
    "table": "ImGuiTableFlags_",
    "table_column": "ImGuiTableColumnFlags_",
    "table_row": "ImGuiTableRowFlags_",
    "tab_bar": "ImGuiTabBarFlags_",
    "tab_item": "ImGuiTabItemFlags_",
    # Interaction and state
    "config": "ImGuiConfigFlags_",
    "focused": "ImGuiFocusedFlags_",
    "hovered": "ImGuiHoveredFlags_",
    "drag_drop": "ImGuiDragDropFlags_",
    "color_edit": "ImGuiColorEditFlags_",
    "dock_node": "ImGuiDockNodeFlags_",
    "viewport": "ImGuiViewportFlags_",
    "backend": "ImGuiBackendFlags_",
    # Drawing and fonts
    "draw": "ImDrawFlags_",
    "draw_list": "ImDrawListFlags_",
    "font": "ImFontFlags_",
    "font_atlas": "ImFontAtlasFlags_",
}

# Public names without the ``ImGui`` prefix, matching imgui_bundle's classes.
WindowFlags_ = _public_enum(_enums.ImGuiWindowFlags_)
ChildFlags_ = _public_enum(_enums.ImGuiChildFlags_)
PopupFlags_ = _public_enum(_enums.ImGuiPopupFlags_)
ButtonFlags_ = _public_enum(_enums.ImGuiButtonFlags_)
ComboFlags_ = _public_enum(_enums.ImGuiComboFlags_)
InputFlags_ = _public_enum(_enums.ImGuiInputFlags_)
InputTextFlags_ = _public_enum(_enums.ImGuiInputTextFlags_)
ItemFlags_ = _public_enum(_enums.ImGuiItemFlags_)
ListClipperFlags_ = _public_enum(_enums.ImGuiListClipperFlags_)
MultiSelectFlags_ = _public_enum(_enums.ImGuiMultiSelectFlags_)
SelectableFlags_ = _public_enum(_enums.ImGuiSelectableFlags_)
SliderFlags_ = _public_enum(_enums.ImGuiSliderFlags_)
TreeNodeFlags_ = _public_enum(_enums.ImGuiTreeNodeFlags_)
TableFlags_ = _public_enum(_enums.ImGuiTableFlags_)
TableColumnFlags_ = _public_enum(_enums.ImGuiTableColumnFlags_)
TableRowFlags_ = _public_enum(_enums.ImGuiTableRowFlags_)
TabBarFlags_ = _public_enum(_enums.ImGuiTabBarFlags_)
TabItemFlags_ = _public_enum(_enums.ImGuiTabItemFlags_)
ConfigFlags_ = _public_enum(_enums.ImGuiConfigFlags_)
FocusedFlags_ = _public_enum(_enums.ImGuiFocusedFlags_)
HoveredFlags_ = _public_enum(_enums.ImGuiHoveredFlags_)
DragDropFlags_ = _public_enum(_enums.ImGuiDragDropFlags_)
ColorEditFlags_ = _public_enum(_enums.ImGuiColorEditFlags_)
DockNodeFlags_ = _public_enum(_enums.ImGuiDockNodeFlags_)
ViewportFlags_ = _public_enum(_enums.ImGuiViewportFlags_)
BackendFlags_ = _public_enum(_enums.ImGuiBackendFlags_)
ImDrawFlags_ = _public_enum(_enums.ImDrawFlags_)
ImDrawListFlags_ = _public_enum(_enums.ImDrawListFlags_)
FontFlags_ = _public_enum(_enums.ImFontFlags_)
FontAtlasFlags_ = _public_enum(_enums.ImFontAtlasFlags_)

# ``_public_enum`` returns the generated class, whose ``__name__`` still has
# the ``ImGui`` prefix. Keep the mapping explicit for callers that need both.
GROUP_CLASSES: dict[str, type] = {
    name: getattr(_enums, class_name) for name, class_name in GROUPS.items()
}
