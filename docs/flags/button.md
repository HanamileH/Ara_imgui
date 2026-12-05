# Button flags

`flags.button` — alias `imgui.ButtonFlags_`

Extra behavior for invisible buttons and low-level button APIs. `imgui.button()` and `imgui.small_button()` do not accept a flags argument.

## Usage

Pass the value to `imgui.invisible_button(str_id, size, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Button flags")

def gui():
    if imgui.invisible_button(
        "##drag_area",
        imgui.ImVec2(160, 48),
        flags=flags.button.enable_nav | flags.button.allow_overlap,
    ):
        print("Invisible button pressed")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `mouse_button_left` | `0x1` | React on left mouse button (default) |
| `mouse_button_right` | `0x2` | React on right mouse button |
| `mouse_button_middle` | `0x4` | React on center mouse button |
| `enable_nav` | `0x8` | InvisibleButton(): do not disable navigation/tabbing. Otherwise disabled by default. |
| `allow_overlap` | `0x1000` | Hit testing will allow subsequent widgets to overlap this one. Require previous frame HoveredId to match before being usable. Shortcut to calling SetNextItemAllowOverlap(). |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `mouse_button_mask_` | `0x7` | [Internal] |

## See also

- [Flags overview](index.md)
- [Button widget](../widgets/button.md)
