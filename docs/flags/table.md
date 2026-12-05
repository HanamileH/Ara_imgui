# Table flags

`flags.table` — alias `imgui.TableFlags_`

Flags for `imgui.begin_table()`. They control resizing, sorting, borders, sizing policies, padding, scrolling, and highlighting.

## Usage

Pass the value to `imgui.begin_table(str_id, columns, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Table flags")

def gui():
    if imgui.begin_table(
        "people",
        2,
        flags=(
            flags.table.borders
            | flags.table.row_bg
            | flags.table.sizing_stretch_same
        ),
    ):
        imgui.table_setup_column("Name")
        imgui.table_setup_column("Age")
        imgui.table_headers_row()

        imgui.table_next_row()
        imgui.table_next_column()
        imgui.text("John")
        imgui.table_next_column()
        imgui.text("25")

        imgui.end_table()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `resizable` | `0x1` | Enable resizing columns. |
| `reorderable` | `0x2` | Enable reordering columns in header row. (Need calling TableSetupColumn() + TableHeadersRow() to display headers, or using `flags.table.context_menu_in_body` to access context-menu without headers). |
| `hideable` | `0x4` | Enable hiding/disabling columns in context menu. |
| `sortable` | `0x8` | Enable sorting. Call TableGetSortSpecs() to obtain sort specs. Also see `flags.table.sort_multi` and `flags.table.sort_tristate`. |
| `no_saved_settings` | `0x10` | Disable persisting columns order, width, visibility and sort settings in the .ini file. |
| `context_menu_in_body` | `0x20` | Right-click on columns body/contents will also display table context menu. By default it is available in TableHeadersRow(). |
| `row_bg` | `0x40` | Set each RowBg color with ImGuiCol_TableRowBg or ImGuiCol_TableRowBgAlt (equivalent of calling TableSetBgColor with ImGuiTableBgFlags_RowBg0 on each row manually) |
| `borders_inner_h` | `0x80` | Draw horizontal borders between rows. |
| `borders_outer_h` | `0x100` | Draw horizontal borders at the top and bottom. |
| `borders_inner_v` | `0x200` | Draw vertical borders between columns. |
| `borders_outer_v` | `0x400` | Draw vertical borders on the left and right sides. |
| `borders_h` | `0x180` | Draw horizontal borders. |
| `borders_v` | `0x600` | Draw vertical borders. |
| `borders_inner` | `0x280` | Draw inner borders. |
| `borders_outer` | `0x500` | Draw outer borders. |
| `borders` | `0x780` | Draw all borders. |
| `no_borders_in_body` | `0x800` | [ALPHA] Disable vertical borders in columns Body (borders will always appear in Headers). -> May move to style |
| `no_borders_in_body_until_resize` | `0x1000` | [ALPHA] Disable vertical borders in columns Body until hovered for resize (borders will always appear in Headers). -> May move to style |
| `sizing_fixed_fit` | `0x2000` | Columns default to _WidthFixed or _WidthAuto (if resizable or not resizable), matching contents width. |
| `sizing_fixed_same` | `0x4000` | Columns default to _WidthFixed or _WidthAuto (if resizable or not resizable), matching the maximum contents width of all columns. Implicitly enable `flags.table.no_keep_columns_visible`. |
| `sizing_stretch_prop` | `0x6000` | Columns default to _WidthStretch with default weights proportional to each columns contents widths. |
| `sizing_stretch_same` | `0x8000` | Columns default to _WidthStretch with default weights all equal, unless overridden by TableSetupColumn(). |
| `no_host_extend_x` | `0x10000` | Make outer width auto-fit to columns, overriding outer_size.x value. Only available when ScrollX/ScrollY are disabled and Stretch columns are not used. |
| `no_host_extend_y` | `0x20000` | Make outer height stop exactly at outer_size.y (prevent auto-extending table past the limit). Only available when ScrollX/ScrollY are disabled. Data below the limit will be clipped and not visible. |
| `no_keep_columns_visible` | `0x40000` | Disable keeping column always minimally visible when ScrollX is off and table gets too small. Not recommended if columns are resizable. |
| `precise_widths` | `0x80000` | Disable distributing remainder width to stretched columns (width allocation on a 100-wide table with 3 columns: Without this flag: 33,33,34. With this flag: 33,33,33). With larger number of columns, resizing will appear to be less smooth. |
| `no_clip` | `0x100000` | Disable clipping rectangle for every individual columns (reduce draw command count, items will be able to overflow into other columns). Generally incompatible with TableSetupScrollFreeze(). |
| `pad_outer_x` | `0x200000` | Default if BordersOuterV is on. Enable outermost padding. Generally desirable if you have headers. |
| `no_pad_outer_x` | `0x400000` | Default if BordersOuterV is off. Disable outermost padding. |
| `no_pad_inner_x` | `0x800000` | Disable inner padding between columns (double inner padding if BordersOuterV is on, single inner padding if BordersOuterV is off). |
| `scroll_x` | `0x1000000` | Enable horizontal scrolling. Require 'outer_size' parameter of BeginTable() to specify the container size. Changes default sizing policy. Because this creates a child window, ScrollY is currently generally recommended when using ScrollX. |
| `scroll_y` | `0x2000000` | Enable vertical scrolling. Require 'outer_size' parameter of BeginTable() to specify the container size. |
| `sort_multi` | `0x4000000` | Hold shift when clicking headers to sort on multiple column. TableGetSortSpecs() may return specs where (SpecsCount > 1). |
| `sort_tristate` | `0x8000000` | Allow no sorting, disable default sorting. TableGetSortSpecs() may return specs where (SpecsCount == 0). |
| `highlight_hovered_column` | `0x10000000` | Highlight column headers when hovered (may evolve into a fuller highlight) |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `sizing_mask_` | `0xE000` | Mask covering the table sizing-policy bits. |

## See also

- [Flags overview](index.md)
- [Table widget](../widgets/table.md)
