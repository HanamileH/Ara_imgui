# Table column flags

`flags.table_column` — alias `imgui.TableColumnFlags_`

Flags for `imgui.table_setup_column()`: width policy, resizing, sorting, visibility, indentation, and header behavior.

## Usage

Pass the value to `imgui.table_setup_column(label, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Table column flags")

def gui():
    if imgui.begin_table("people", 2, flags=flags.table.borders):
        imgui.table_setup_column(
            "Name",
            flags=flags.table_column.width_stretch,
        )
        imgui.table_setup_column(
            "Age",
            flags=flags.table_column.width_fixed | flags.table_column.no_resize,
            init_width_or_weight=60.0,
        )
        imgui.table_headers_row()
        imgui.end_table()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `disabled` | `0x1` | Overriding/master disable flag: hide column, won't show in context menu (unlike calling TableSetColumnEnabled() which manipulates the user accessible state) |
| `default_hide` | `0x2` | Default as a hidden/disabled column. |
| `default_sort` | `0x4` | Default as a sorting column. |
| `width_stretch` | `0x8` | Column will stretch. Preferable with horizontal scrolling disabled (default if table sizing policy is _SizingStretchSame or _SizingStretchProp). |
| `width_fixed` | `0x10` | Column will not stretch. Preferable with horizontal scrolling enabled (default if table sizing policy is _SizingFixedFit and table is resizable). |
| `no_resize` | `0x20` | Disable manual resizing. |
| `no_reorder` | `0x40` | Disable manual reordering this column, this will also prevent other columns from crossing over this column. |
| `no_hide` | `0x80` | Disable ability to hide/disable this column. |
| `no_clip` | `0x100` | Disable clipping for this column (all NoClip columns will render in a same draw command). |
| `no_sort` | `0x200` | Disable ability to sort on this field (even if `flags.table.sortable` is set on the table). |
| `no_sort_ascending` | `0x400` | Disable ability to sort in the ascending direction. |
| `no_sort_descending` | `0x800` | Disable ability to sort in the descending direction. |
| `no_header_label` | `0x1000` | TableHeadersRow() will submit an empty label for this column. Convenient for some small columns. Name will still appear in context menu or in angled headers. You may append into this cell by calling TableSetColumnIndex() right after the TableHeadersRow() call. |
| `no_header_width` | `0x2000` | Disable header text width contribution to automatic column width. |
| `prefer_sort_ascending` | `0x4000` | Make the initial sort direction Ascending when first sorting on this column (default). |
| `prefer_sort_descending` | `0x8000` | Make the initial sort direction Descending when first sorting on this column. |
| `indent_enable` | `0x10000` | Use current Indent value when entering cell (default for column 0). |
| `indent_disable` | `0x20000` | Ignore current Indent value when entering cell (default for columns > 0). Indentation changes _within_ the cell will still be honored. |
| `angled_header` | `0x40000` | TableHeadersRow() will submit an angled header row for this column. Note this will add an extra row. |
| `is_enabled` | `0x1000000` | Status: is enabled == not hidden by user/api (referred to as "Hide" in _DefaultHide and _NoHide) flags. |
| `is_visible` | `0x2000000` | Status: is visible == is enabled AND not clipped by scrolling. |
| `is_sorted` | `0x4000000` | Status: is currently part of the sort specs |
| `is_hovered` | `0x8000000` | Status: is hovered by mouse |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `width_mask_` | `0x18` | Mask covering the width-policy bits. |
| `indent_mask_` | `0x30000` | Mask covering the indentation bits. |
| `status_mask_` | `0xF000000` | Mask covering the read-only status bits. |
| `no_direct_resize_` | `0x40000000` | [Internal] Disable user resizing this column directly (it may however we resized indirectly from its left edge) |

## See also

- [Flags overview](index.md)
- [Table column widget](../widgets/table.md)
