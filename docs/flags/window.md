# Window flags

`flags.window` — alias `imgui.WindowFlags_`

Flags for `imgui.begin()` and the window flags of child windows and popups. They control decorations, resizing, scrolling, focus, docking, and input behavior.

## Usage

Pass the value to `imgui.begin(name, flags=...)` or to the `window_flags` argument of `imgui.child()` / `imgui.begin_child()`.

```python
from ara_imgui import App, flags, imgui

app = App("Window flags")

def gui():
    visible, _ = imgui.begin(
        "Tools##tools",
        flags=flags.window.no_title_bar | flags.window.always_auto_resize,
    )
    if visible:
        imgui.text("A floating window without a title bar")
    imgui.end()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `no_title_bar` | `0x1` | Disable title-bar |
| `no_resize` | `0x2` | Disable user resizing with the lower-right grip |
| `no_move` | `0x4` | Disable user moving the window |
| `no_scrollbar` | `0x8` | Disable scrollbars (window can still scroll with mouse or programmatically) |
| `no_scroll_with_mouse` | `0x10` | Disable user vertically scrolling with mouse wheel. On child window, mouse wheel will be forwarded to the parent unless NoScrollbar is also set. |
| `no_collapse` | `0x20` | Disable user collapsing window by double-clicking on it. Also referred to as Window Menu Button (e.g. within a docking node). |
| `always_auto_resize` | `0x40` | Resize every window to its content every frame |
| `no_background` | `0x80` | Disable drawing background color (WindowBg, etc.) and outside border. Similar as using SetNextWindowBgAlpha(0.0). |
| `no_saved_settings` | `0x100` | Never load/save settings in .ini file |
| `no_mouse_inputs` | `0x200` | Disable catching mouse, hovering test with pass through. |
| `menu_bar` | `0x400` | Has a menu-bar |
| `horizontal_scrollbar` | `0x800` | Allow horizontal scrollbar to appear (off by default). You may use SetNextWindowContentSize(ImVec2(width,0.0)); prior to calling Begin() to specify width. Read code in imgui_demo in the "Horizontal Scrolling" section. |
| `no_focus_on_appearing` | `0x1000` | Disable taking focus when transitioning from hidden to visible state |
| `no_bring_to_front_on_focus` | `0x2000` | Disable bringing window to front when taking focus (e.g. clicking on it or programmatically giving it focus) |
| `always_vertical_scrollbar` | `0x4000` | Always show vertical scrollbar (even if ContentSize.y < Size.y) |
| `always_horizontal_scrollbar` | `0x8000` | Always show horizontal scrollbar (even if ContentSize.x < Size.x) |
| `no_nav_inputs` | `0x10000` | No keyboard/gamepad navigation within the window |
| `no_nav_focus` | `0x20000` | No focusing toward this window with keyboard/gamepad navigation (e.g. skipped by Ctrl+Tab) |
| `unsaved_document` | `0x40000` | Display a dot next to the title. When used in a tab/docking context, tab is selected when clicking the X + closure is not assumed (will wait for user to stop submitting the tab). Otherwise closure is assumed when pressing the X, so if you keep submitting the tab may reappear at end of tab bar. |
| `no_docking` | `0x80000` | Disable docking of this window |
| `no_nav` | `0x30000` | Disable navigation inputs and navigation focus. |
| `no_decoration` | `0x2B` | Disable title bar, resizing, scrollbars, and collapsing. |
| `no_inputs` | `0x30200` | Disable both mouse and navigation inputs. |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `dock_node_host` | `0x800000` | Don't use! For internal use by Begin()/NewFrame() |
| `child_window` | `0x1000000` | Don't use! For internal use by BeginChild() |
| `tooltip` | `0x2000000` | Don't use! For internal use by BeginTooltip() |
| `popup` | `0x4000000` | Don't use! For internal use by BeginPopup() |
| `modal` | `0x8000000` | Don't use! For internal use by BeginPopupModal() |
| `child_menu` | `0x10000000` | Don't use! For internal use by BeginMenu() |

## See also

- [Flags overview](index.md)
- [Window widget](../widgets/window.md)
