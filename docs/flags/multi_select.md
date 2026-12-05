# Multi-select flags

`flags.multi_select` — alias `imgui.MultiSelectFlags_`

Flags for `BeginMultiSelect()`: selection modes, range selection, box selection, and navigation behavior.

## Usage

The documented 3.0 widget subset does not wrap the multi-select API.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `single_select` | `0x1` | Disable selecting more than one item. This is available to allow single-selection code to share same code/logic if desired. It essentially disables the main purpose of BeginMultiSelect() tho! |
| `no_select_all` | `0x2` | Disable Ctrl+A shortcut to select all. |
| `no_range_select` | `0x4` | Disable Shift+selection mouse/keyboard support (useful for unordered 2D selection). With BoxSelect is also ensure contiguous SetRange requests are not combined into one. This allows not handling interpolation in SetRange requests. |
| `no_auto_select` | `0x8` | Disable selecting items when navigating (useful for e.g. supporting range-select in a list of checkboxes). |
| `no_auto_clear` | `0x10` | Disable clearing selection when navigating or selecting another one (generally used with `flags.multi_select.no_auto_select`. useful for e.g. supporting range-select in a list of checkboxes). |
| `no_auto_clear_on_reselect` | `0x20` | Disable clearing selection when clicking/selecting an already selected item. |
| `box_select1d` | `0x40` | Enable box-selection with same width and same x pos items (e.g. full row Selectable()). Box-selection works better with little bit of spacing between items hit-box in order to be able to aim at empty space. |
| `box_select2d` | `0x80` | Enable box-selection with varying width or varying x pos items support (e.g. different width labels, or 2D layout/grid). This is slower: alters clipping logic so that e.g. horizontal movements will update selection of normally clipped items. |
| `box_select_no_scroll` | `0x100` | Disable scrolling when box-selecting and moving mouse near edges of scope. |
| `clear_on_escape` | `0x200` | Clear selection when pressing Escape while scope is focused. |
| `clear_on_click_void` | `0x400` | Clear selection when clicking on empty location within scope. |
| `scope_window` | `0x800` | Scope for _BoxSelect and _ClearOnClickVoid is whole window (Default). Use if BeginMultiSelect() covers a whole window or used a single time in same window. |
| `scope_rect` | `0x1000` | Scope for _BoxSelect and _ClearOnClickVoid is rectangle encompassing BeginMultiSelect()/EndMultiSelect(). Use if BeginMultiSelect() is called multiple times in same window. |
| `select_on_auto` | `0x2000` | Apply selection on mouse down when clicking on unselected item, on mouse up when clicking on selected item. (Default) |
| `select_on_click_always` | `0x4000` | Apply selection on mouse down when clicking on any items. Prevents Drag and Drop from being used on multiple-selection, but allows e.g. BoxSelect to always reselect even when clicking inside an existing selection. (Excel style behavior) |
| `select_on_click_release` | `0x8000` | Apply selection on mouse release when clicking an unselected item. Allow dragging an unselected item without altering selection. |
| `nav_wrap_x` | `0x10000` | [Temporary] Enable navigation wrapping on X axis. Provided as a convenience because we don't have a design for the general Nav API for this yet. When the more general feature be public we may obsolete this flag in favor of new one. |
| `no_select_on_right_click` | `0x20000` | Disable default right-click processing, which selects item on mouse down, and is designed for context-menus. |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `select_on_mask_` | `0xE000` | Mask covering the `select_on_*` behavior bits. |
| `checkbox_mode_` | `0x100000` | [Internal] |

## See also

- [Flags overview](index.md)
