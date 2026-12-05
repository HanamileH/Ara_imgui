# Config flags

`flags.config` — alias `imgui.ConfigFlags_`

Application-wide configuration stored in `io.config_flags`: keyboard/gamepad navigation, mouse and keyboard capture, docking, viewports, sRGB, and touch input.

## Usage

Set them on the native IO object: `imgui.raw.get_io().config_flags`.

> **Note:** The native runner already enables docking. Multi-viewport OS windows are disabled in v1, so `flags.config.viewports_enable` does not create separate platform windows.

```python
from ara_imgui import App, flags, imgui

app = App("Config flags")

def gui():
    io = imgui.raw.get_io()
    io.config_flags |= flags.config.nav_enable_keyboard
    imgui.text("Keyboard navigation enabled")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `nav_enable_keyboard` | `0x1` | 9218). |
| `nav_enable_gamepad` | `0x2` | Master gamepad navigation enable flag. Backend also needs to set `flags.backend.has_gamepad`. |
| `no_mouse` | `0x10` | Instruct dear imgui to disable mouse inputs and interactions. |
| `no_mouse_cursor_change` | `0x20` | Instruct backend to not alter mouse cursor shape and visibility. Use if the backend cursor changes are interfering with yours and you don't want to use SetMouseCursor() to change mouse cursor. You may want to honor requests from imgui by reading GetMouseCursor() yourself instead. |
| `no_keyboard` | `0x40` | Instruct dear imgui to disable keyboard inputs and interactions. This is done by ignoring keyboard events and clearing existing states. |
| `docking_enable` | `0x80` | Docking enable flags. |
| `viewports_enable` | `0x400` | Viewport enable flags (require both `flags.backend.platform_has_viewports` + `flags.backend.renderer_has_viewports` set by the respective backends) |
| `is_srgb` | `0x100000` | Application is SRGB-aware. |
| `is_touch_screen` | `0x200000` | Application is using a touch screen instead of a mouse. |

## See also

- [Flags overview](index.md)
