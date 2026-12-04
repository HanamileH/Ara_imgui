"""Public spellings of the generated cimgui enum groups.

The generator keeps the C member names (``ImGuiWindowFlags_NoTitleBar``).
The public Ara_imgui API has always used the ``imgui_bundle`` spellings
(``WindowFlags_.no_title_bar``), so this module adds those aliases to the
generated classes instead of duplicating the values.

Aliases are installed once, at import time, on the generated ``IntFlag``
classes. ``flags.window`` and the future ``imgui.WindowFlags_`` therefore refer
to the same class.
"""

from __future__ import annotations

import re

from ._generated import enums as _enums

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


def _public_enum(class_name: str) -> type:
    """Return a generated enum class with snake_case member aliases."""
    enum_class = getattr(_enums, class_name)
    # Generated class names already end with ``_`` (``ImGuiWindowFlags_``),
    # and so do their C member names.
    prefix = class_name
    for member_name, member in enum_class.__members__.items():
        short = (
            member_name[len(prefix) :]
            if member_name.startswith(prefix)
            else member_name
        )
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
WindowFlags_ = _public_enum("ImGuiWindowFlags_")
ChildFlags_ = _public_enum("ImGuiChildFlags_")
PopupFlags_ = _public_enum("ImGuiPopupFlags_")
ButtonFlags_ = _public_enum("ImGuiButtonFlags_")
ComboFlags_ = _public_enum("ImGuiComboFlags_")
InputFlags_ = _public_enum("ImGuiInputFlags_")
InputTextFlags_ = _public_enum("ImGuiInputTextFlags_")
ItemFlags_ = _public_enum("ImGuiItemFlags_")
ListClipperFlags_ = _public_enum("ImGuiListClipperFlags_")
MultiSelectFlags_ = _public_enum("ImGuiMultiSelectFlags_")
SelectableFlags_ = _public_enum("ImGuiSelectableFlags_")
SliderFlags_ = _public_enum("ImGuiSliderFlags_")
TreeNodeFlags_ = _public_enum("ImGuiTreeNodeFlags_")
TableFlags_ = _public_enum("ImGuiTableFlags_")
TableColumnFlags_ = _public_enum("ImGuiTableColumnFlags_")
TableRowFlags_ = _public_enum("ImGuiTableRowFlags_")
TabBarFlags_ = _public_enum("ImGuiTabBarFlags_")
TabItemFlags_ = _public_enum("ImGuiTabItemFlags_")
ConfigFlags_ = _public_enum("ImGuiConfigFlags_")
FocusedFlags_ = _public_enum("ImGuiFocusedFlags_")
HoveredFlags_ = _public_enum("ImGuiHoveredFlags_")
DragDropFlags_ = _public_enum("ImGuiDragDropFlags_")
ColorEditFlags_ = _public_enum("ImGuiColorEditFlags_")
DockNodeFlags_ = _public_enum("ImGuiDockNodeFlags_")
ViewportFlags_ = _public_enum("ImGuiViewportFlags_")
BackendFlags_ = _public_enum("ImGuiBackendFlags_")
ImDrawFlags_ = _public_enum("ImDrawFlags_")
ImDrawListFlags_ = _public_enum("ImDrawListFlags_")
FontFlags_ = _public_enum("ImFontFlags_")
FontAtlasFlags_ = _public_enum("ImFontAtlasFlags_")

# ``_public_enum`` returns the generated class, whose ``__name__`` still has
# the ``ImGui`` prefix. Keep the mapping explicit for callers that need both.
GROUP_CLASSES: dict[str, type] = {
    name: getattr(_enums, class_name) for name, class_name in GROUPS.items()
}
