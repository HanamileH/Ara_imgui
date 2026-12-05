# Slider flags

`flags.slider` — alias `imgui.SliderFlags_`

Flags shared by sliders and drag widgets: logarithmic scale, text input, wrapping, clamping, and speed tweaks.

## Usage

Pass the value to any `imgui.slider_*`, `imgui.v_slider_*`, or `imgui.drag_*` widget.

```python
from ara_imgui import App, flags, imgui

app = App("Slider flags")

volume = 50

def gui():
    global volume
    volume = imgui.slider_int(
        "Volume",
        volume,
        1,
        1000,
        flags=flags.slider.logarithmic,
    )

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `logarithmic` | `0x20` | Make the widget logarithmic (linear otherwise). Consider using `flags.slider.no_round_to_format` with this if using a format-string with small amount of digits. |
| `no_round_to_format` | `0x40` | Disable rounding underlying value to match precision of the display format string (e.g. %.3 values are rounded to those 3 digits). |
| `no_input` | `0x80` | Disable Ctrl+Click or Enter key allowing to input text directly into the widget. |
| `wrap_around` | `0x100` | Enable wrapping around from max to min and from min to max. Only supported by DragXXX() functions for now. |
| `clamp_on_input` | `0x200` | Clamp value to min/max bounds when input manually with Ctrl+Click. By default Ctrl+Click allows going out of bounds. |
| `clamp_zero_range` | `0x400` | Clamp even if min==max==0.0. Otherwise due to legacy reason DragXXX functions don't clamp with those values. When your clamping limits are dynamic you almost always want to use it. |
| `no_speed_tweaks` | `0x800` | Disable keyboard modifiers altering tweak speed. Useful if you want to alter tweak speed yourself based on your own logic. |
| `color_markers` | `0x1000` | DragScalarN(), SliderScalarN(): Draw R/G/B/A color markers on each component. |
| `always_clamp` | `0x600` | Always clamp the value to the min/max range, even with Ctrl held. |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `invalid_mask_` | `0x7000000F` | [Internal] We treat using those bits as being potentially a 'float power' argument from legacy API (obsoleted 2020-08) that has got miscast to this enum, and will trigger an assert if needed. |

## See also

- [Flags overview](index.md)
- [Slider widget](../widgets/slider_float.md)
