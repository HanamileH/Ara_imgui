# Selectable flags

`flags.selectable` — alias `imgui.SelectableFlags_`

Flags for `imgui.selectable()`: span behavior, double-click, disabled state, overlap, and navigation selection.

## Usage

Pass the value to `imgui.selectable(label, selected, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Selectable flags")

selected = 0
rows = ["Alpha", "Beta", "Gamma"]

def gui():
    global selected
    for index, name in enumerate(rows):
        clicked, _ = imgui.selectable(
            f"{name}##row_{index}",
            index == selected,
            flags=flags.selectable.allow_double_click,
        )
        if clicked:
            selected = index
    imgui.text(f"Selected: {rows[selected]}")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `no_auto_close_popups` | `0x1` | Clicking this doesn't close parent popup window (overrides `flags.item.auto_close_popups`) |
| `span_all_columns` | `0x2` | Frame will span all columns of its container table (text will still fit in current column) |
| `allow_double_click` | `0x4` | Generate press events on double clicks too |
| `disabled` | `0x8` | Cannot be selected, display grayed out text |
| `allow_overlap` | `0x10` | Hit testing will allow subsequent widgets to overlap this one. Require previous frame HoveredId to match before being usable. Shortcut to calling SetNextItemAllowOverlap(). |
| `highlight` | `0x20` | Make the item be displayed as if it is hovered |
| `select_on_nav` | `0x40` | Auto-select when moved into, unless Ctrl is held. Automatic when in a BeginMultiSelect() block. |

## See also

- [Flags overview](index.md)
- [Selectable widget](../widgets/selectable.md)
