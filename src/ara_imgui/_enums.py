"""Public flag enums with the ``imgui_bundle`` snake_case spellings.

The generated ``_generated/enums.py`` module mirrors cimgui and keeps the
original C member names (``ImGuiWindowFlags_NoTitleBar``). The public API uses
only the snake_case spellings, so ``_generated/public_enums.py`` declares every
public group with those members and this module re-exports the classes under
the short names used by ``ara_imgui.flags``. ``flags.window`` and
``imgui.WindowFlags_`` therefore refer to the same public class.

C member names remain available only in the low-level ``_generated.enums``
module, not on the public classes.
"""

from __future__ import annotations

import re

from ._generated import public_enums as _public_enums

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


#: Public group name -> generated cimgui enum class. ``flags`` exposes the
#: public classes from ``_generated.public_enums`` under these group names.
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

# Public names without the ``ImGui`` prefix where applicable, matching
# imgui_bundle's classes. The generated classes keep the C names (their
# ``__name__`` is ``ImGuiWindowFlags_``), so type checkers and ``repr`` show the
# familiar cimgui spelling.
WindowFlags_ = _public_enums.ImGuiWindowFlags_
ChildFlags_ = _public_enums.ImGuiChildFlags_
PopupFlags_ = _public_enums.ImGuiPopupFlags_
ButtonFlags_ = _public_enums.ImGuiButtonFlags_
ComboFlags_ = _public_enums.ImGuiComboFlags_
InputFlags_ = _public_enums.ImGuiInputFlags_
InputTextFlags_ = _public_enums.ImGuiInputTextFlags_
ItemFlags_ = _public_enums.ImGuiItemFlags_
ListClipperFlags_ = _public_enums.ImGuiListClipperFlags_
MultiSelectFlags_ = _public_enums.ImGuiMultiSelectFlags_
SelectableFlags_ = _public_enums.ImGuiSelectableFlags_
SliderFlags_ = _public_enums.ImGuiSliderFlags_
TreeNodeFlags_ = _public_enums.ImGuiTreeNodeFlags_
TableFlags_ = _public_enums.ImGuiTableFlags_
TableColumnFlags_ = _public_enums.ImGuiTableColumnFlags_
TableRowFlags_ = _public_enums.ImGuiTableRowFlags_
TabBarFlags_ = _public_enums.ImGuiTabBarFlags_
TabItemFlags_ = _public_enums.ImGuiTabItemFlags_
ConfigFlags_ = _public_enums.ImGuiConfigFlags_
FocusedFlags_ = _public_enums.ImGuiFocusedFlags_
HoveredFlags_ = _public_enums.ImGuiHoveredFlags_
DragDropFlags_ = _public_enums.ImGuiDragDropFlags_
ColorEditFlags_ = _public_enums.ImGuiColorEditFlags_
DockNodeFlags_ = _public_enums.ImGuiDockNodeFlags_
ViewportFlags_ = _public_enums.ImGuiViewportFlags_
BackendFlags_ = _public_enums.ImGuiBackendFlags_
ImDrawFlags_ = _public_enums.ImDrawFlags_
ImDrawListFlags_ = _public_enums.ImDrawListFlags_
FontFlags_ = _public_enums.ImFontFlags_
FontAtlasFlags_ = _public_enums.ImFontAtlasFlags_

# ``GROUP_CLASSES`` maps the public group names to the actual public classes
# used by ``flags`` and ``_raw``.
GROUP_CLASSES: dict[str, type] = {
    name: getattr(_public_enums, class_name) for name, class_name in GROUPS.items()
}
