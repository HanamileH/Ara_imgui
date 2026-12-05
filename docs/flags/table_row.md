# Table row flags

`flags.table_row` — alias `imgui.TableRowFlags_`

Flags for `imgui.table_next_row()`.

## Usage

Pass the value to `imgui.table_next_row(row_flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Table row flags")

def gui():
    if imgui.begin_table("people", 2):
        imgui.table_setup_column("Name")
        imgui.table_setup_column("Age")
        imgui.table_next_row(flags.table_row.headers)
        imgui.table_next_column()
        imgui.text("Name")
        imgui.table_next_column()
        imgui.text("Age")
        imgui.end_table()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `headers` | `0x1` | Identify header row (set default background color + width of its contents accounted differently for auto column width) |

## See also

- [Flags overview](index.md)
- [Table row widget](../widgets/table.md)
