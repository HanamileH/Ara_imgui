# Color edit flags

`flags.color_edit` — alias `imgui.ColorEditFlags_`

Flags for color editors, pickers, and color buttons: alpha preview, inputs, picker shape, and display mode.

## Usage

Pass the value to `imgui.color_edit3/4()`, `imgui.color_picker3/4()`, or `imgui.color_button()`.

```python
from ara_imgui import App, flags, imgui

app = App("Color edit flags")

def gui():
    color = imgui.color_edit3(
        "Color",
        default=[1.0, 0.5, 0.0],
        flags=flags.color_edit.no_inputs | flags.color_edit.display_hex,
    )
    imgui.text(f"Color: {color}")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `no_alpha` | `0x2` | ColorEdit, ColorPicker, ColorButton: ignore Alpha component (will only read 3 components from the input pointer). |
| `no_picker` | `0x4` | ColorEdit: disable picker when clicking on color square. |
| `no_options` | `0x8` | ColorEdit: disable toggling options menu when right-clicking on inputs/small preview. |
| `no_small_preview` | `0x10` | ColorEdit, ColorPicker: disable color square preview next to the inputs. (e.g. to show only the inputs) |
| `no_inputs` | `0x20` | ColorEdit, ColorPicker: disable inputs sliders/text widgets (e.g. to show only the small preview color square). |
| `no_tooltip` | `0x40` | ColorEdit, ColorPicker, ColorButton: disable tooltip when hovering the preview. |
| `no_label` | `0x80` | ColorEdit, ColorPicker: disable display of inline text label (the label is still forwarded to the tooltip and picker). |
| `no_side_preview` | `0x100` | ColorPicker: disable bigger color preview on right side of the picker, use small color square preview instead. |
| `no_drag_drop` | `0x200` | ColorEdit: disable drag and drop target/source. ColorButton: disable drag and drop source. |
| `no_border` | `0x400` | ColorButton: disable border (which is enforced by default) |
| `no_color_markers` | `0x800` | ColorEdit: disable rendering R/G/B/A color marker. May also be disabled globally by setting style.ColorMarkerSize = 0. |
| `alpha_opaque` | `0x1000` | ColorEdit, ColorPicker, ColorButton: disable alpha in the preview,. Contrary to _NoAlpha it may still be edited when calling ColorEdit4()/ColorPicker4(). For ColorButton() this does the same as _NoAlpha. |
| `alpha_no_bg` | `0x2000` | ColorEdit, ColorPicker, ColorButton: disable rendering a checkerboard background behind transparent color. |
| `alpha_preview_half` | `0x4000` | ColorEdit, ColorPicker, ColorButton: display half opaque / half transparent preview. |
| `alpha_bar` | `0x40000` | ColorEdit, ColorPicker: show vertical alpha bar/gradient in picker. |
| `hdr` | `0x80000` | (WIP) ColorEdit: Currently only disable 0.0..1.0 limits in RGBA edition (note: you probably want to use `flags.color_edit.float` flag as well). |
| `display_rgb` | `0x100000` | [Display] // ColorEdit: override _display_ type among RGB/HSV/Hex. ColorPicker: select any combination using one or more of RGB/HSV/Hex. |
| `display_hsv` | `0x200000` | [Display] // " |
| `display_hex` | `0x400000` | [Display] // " |
| `uint8` | `0x800000` | [DataType] // ColorEdit, ColorPicker, ColorButton: _display_ values formatted as 0..255. |
| `float` | `0x1000000` | [DataType] // ColorEdit, ColorPicker, ColorButton: _display_ values formatted as 0.0..1.0 floats instead of 0..255 integers. No round-trip of value via integers. |
| `picker_hue_bar` | `0x2000000` | [Picker] // ColorPicker: bar for Hue, rectangle for Sat/Value. |
| `picker_hue_wheel` | `0x4000000` | [Picker] // ColorPicker: wheel for Hue, triangle for Sat/Value. |
| `picker_no_rotate` | `0x8000000` | [Picker] // ColorPicker: disable rotating Sat/Value triangle. Best set in io.ConfigColorEditFlags once. |
| `input_rgb` | `0x10000000` | [Input] // ColorEdit, ColorPicker: input and output data in RGB format. |
| `input_hsv` | `0x20000000` | [Input] // ColorEdit, ColorPicker: input and output data in HSV format. |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `default_options_` | `0x12900000` | Default color-edit options used when no display/input mode is set. |
| `alpha_mask_` | `0x7002` | Mask covering the alpha-preview bits. |
| `display_mask_` | `0x700000` | Mask covering the display-mode bits. |
| `data_type_mask_` | `0x1800000` | Mask covering the data-type bits. |
| `picker_mask_` | `0x6000000` | Mask covering the picker-shape bits. |
| `input_mask_` | `0x30000000` | Mask covering the input-mode bits. |

## See also

- [Flags overview](index.md)
- [Color edit widget](../widgets/color_edit.md)
