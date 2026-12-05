"""Grouped flag enums backed by the generated cimgui definitions.

Each group is the generated ``enum.IntFlag`` class, with the ``imgui_bundle``
member spellings installed as aliases (``flags.input_text.chars_uppercase`` is
the same value as ``ImGuiInputTextFlags_CharsUppercase``). No third-party
module is involved.
"""

from ._enums import (
    BackendFlags_ as backend,
)
from ._enums import (
    ButtonFlags_ as button,
)
from ._enums import (
    ChildFlags_ as child,
)
from ._enums import (
    ColorEditFlags_ as color_edit,
)
from ._enums import (
    ComboFlags_ as combo,
)
from ._enums import (
    ConfigFlags_ as config,
)
from ._enums import (
    DockNodeFlags_ as dock_node,
)
from ._enums import (
    DragDropFlags_ as drag_drop,
)
from ._enums import (
    FocusedFlags_ as focused,
)
from ._enums import (
    FontAtlasFlags_ as font_atlas,
)
from ._enums import (
    FontFlags_ as font,
)
from ._enums import (
    HoveredFlags_ as hovered,
)
from ._enums import (
    ImDrawFlags_ as draw,
)
from ._enums import (
    ImDrawListFlags_ as draw_list,
)
from ._enums import (
    InputFlags_ as input,
)
from ._enums import (
    InputTextFlags_ as input_text,
)
from ._enums import (
    ItemFlags_ as item,
)
from ._enums import (
    ListClipperFlags_ as list_clipper,
)
from ._enums import (
    MultiSelectFlags_ as multi_select,
)
from ._enums import (
    PopupFlags_ as popup,
)
from ._enums import (
    SelectableFlags_ as selectable,
)
from ._enums import (
    SliderFlags_ as slider,
)
from ._enums import (
    TabBarFlags_ as tab_bar,
)
from ._enums import (
    TabItemFlags_ as tab_item,
)
from ._enums import (
    TableColumnFlags_ as table_column,
)
from ._enums import (
    TableFlags_ as table,
)
from ._enums import (
    TableRowFlags_ as table_row,
)
from ._enums import (
    TreeNodeFlags_ as tree_node,
)
from ._enums import (
    ViewportFlags_ as viewport,
)
from ._enums import (
    WindowFlags_ as window,
)

__all__ = [
    "backend",
    "button",
    "child",
    "color_edit",
    "combo",
    "config",
    "dock_node",
    "drag_drop",
    "draw",
    "draw_list",
    "focused",
    "font",
    "font_atlas",
    "hovered",
    "input",
    "input_text",
    "item",
    "list_clipper",
    "multi_select",
    "popup",
    "selectable",
    "slider",
    "tab_bar",
    "tab_item",
    "table",
    "table_column",
    "table_row",
    "tree_node",
    "viewport",
    "window",
]
