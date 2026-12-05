# Child flags

`flags.child` — alias `imgui.ChildFlags_`

Flags for child regions created with `imgui.child()` or `imgui.begin_child()`. They control borders, padding, and automatic or user resizing.

## Usage

Pass the value to the `child_flags` argument of `imgui.child()` or `imgui.begin_child()`.

```python
from ara_imgui import App, flags, imgui

app = App("Child flags")

def gui():
    with imgui.child(
        "Log",
        size=imgui.ImVec2(0, 120),
        child_flags=flags.child.borders | flags.child.resize_y,
    ):
        imgui.text("A bordered child region that can be resized vertically")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `borders` | `0x1` | Show an outer border and enable WindowPadding. (IMPORTANT: this is always == 1 == True for legacy reason) |
| `always_use_window_padding` | `0x2` | Pad with style.WindowPadding even if no border are drawn (no padding by default for non-bordered child windows because it makes more sense) |
| `resize_x` | `0x4` | Allow resize from right border (layout direction). Enable .ini saving (unless `flags.window.no_saved_settings` passed to window flags) |
| `resize_y` | `0x8` | Allow resize from bottom border (layout direction). " |
| `auto_resize_x` | `0x10` | Enable auto-resizing width. Read "IMPORTANT: Size measurement" details above. |
| `auto_resize_y` | `0x20` | Enable auto-resizing height. Read "IMPORTANT: Size measurement" details above. |
| `always_auto_resize` | `0x40` | Combined with AutoResizeX/AutoResizeY. Always measure size even when child is hidden, always return True, always disable clipping optimization! NOT RECOMMENDED. |
| `frame_style` | `0x80` | Style the child window like a framed item: use FrameBg, FrameRounding, FrameBorderSize, FramePadding instead of ChildBg, ChildRounding, ChildBorderSize, WindowPadding. |
| `nav_flattened` | `0x100` | [BETA] Share focus scope, allow keyboard/gamepad navigation to cross over parent border to this child or between sibling child windows. |

## See also

- [Flags overview](index.md)
- [Child widget](../widgets/child.md)
