# Combo flags

`flags.combo` — alias `imgui.ComboFlags_`

Flags for custom combo boxes created with `imgui.begin_combo()`. They change the popup alignment, height presets, preview, and arrow button.

## Usage

Pass the value to `imgui.begin_combo(label, preview, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Combo flags")

def gui():
    if imgui.begin_combo(
        "Fruit",
        "Choose one",
        flags=flags.combo.height_large | flags.combo.no_arrow_button,
    ):
        for item in ("Apple", "Banana", "Cherry"):
            if imgui.selectable(item):
                print(item)
        imgui.end_combo()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `popup_align_left` | `0x1` | Align the popup toward the left by default |
| `height_small` | `0x2` | Max ~4 items visible. Tip: If you want your combo popup to be a specific size you can use SetNextWindowSizeConstraints() prior to calling BeginCombo() |
| `height_regular` | `0x4` | Max ~8 items visible (default) |
| `height_large` | `0x8` | Max ~20 items visible |
| `height_largest` | `0x10` | As many fitting items as possible |
| `no_arrow_button` | `0x20` | Display on the preview box without the square arrow button |
| `no_preview` | `0x40` | Display only a square arrow button |
| `width_fit_preview` | `0x80` | Width dynamically calculated from preview contents |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `height_mask_` | `0x1E` | Mask covering the height preset bits. |

## See also

- [Flags overview](index.md)
- [Combo widget](../widgets/combo.md)
