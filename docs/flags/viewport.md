# Viewport flags

`flags.viewport` — alias `imgui.ViewportFlags_`

Flags stored in `ImGuiViewport.flags`. They describe platform windows and give instructions to the platform backend.

## Usage

These flags are read or set by platform backends. Multi-viewport OS windows are disabled in Ara_imgui v1.

> **Note:** The class is provided for compatibility and low-level backend code.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `is_platform_window` | `0x1` | Represent a Platform Window |
| `is_platform_monitor` | `0x2` | Represent a Platform Monitor (unused yet) |
| `owned_by_app` | `0x4` | Platform Window: Is created/managed by the user application? (rather than our backend) |
| `no_decoration` | `0x8` | Platform Window: Disable platform decorations: title bar, borders, etc. (generally set all windows, but if `flags.config.viewports_decoration` is set we only set this on popups/tooltips) |
| `no_task_bar_icon` | `0x10` | Platform Window: Disable platform task bar icon (generally set on popups/tooltips, or all windows if `flags.config.viewports_no_task_bar_icon` is set) |
| `no_focus_on_appearing` | `0x20` | Platform Window: Don't take focus when created. |
| `no_focus_on_click` | `0x40` | Platform Window: Don't take focus when clicked on. |
| `no_inputs` | `0x80` | Platform Window: Make mouse pass through so we can drag this window while peaking behind it. |
| `no_renderer_clear` | `0x100` | Platform Window: Renderer doesn't need to clear the framebuffer ahead (because we will fill it entirely). |
| `no_auto_merge` | `0x200` | Platform Window: Avoid merging this window into another host window. This can only be set via ImGuiWindowClass viewport flags override (because we need to now ahead if we are going to create a viewport in the first place!). |
| `top_most` | `0x400` | Platform Window: Display on top (for tooltips only). |
| `can_host_other_windows` | `0x800` | Viewport can host multiple imgui windows (secondary viewports are associated to a single window). // FIXME: In practice there's still probably code making the assumption that this is always and only on the MainViewport. Will fix once we add support for "no main viewport". |
| `is_minimized` | `0x1000` | Platform Window: Window is minimized, can skip render. When minimized we tend to avoid using the viewport pos/size for clipping window or testing if they are contained in the viewport. |
| `is_focused` | `0x2000` | Platform Window: Window is focused (last call to Platform_GetWindowFocus() returned True) |

## See also

- [Flags overview](index.md)
