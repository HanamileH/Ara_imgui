# Focused flags

`flags.focused` — alias `imgui.FocusedFlags_`

Flags for window-focus queries: child windows, root windows, any window, popup hierarchy, and docking hierarchy.

## Usage

These flags belong to `IsWindowFocused()`. The documented 3.0 widget subset does not wrap that query.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `child_windows` | `0x1` | Return True if any children of the window is focused |
| `root_window` | `0x2` | Test from root window (top most parent of the current hierarchy) |
| `any_window` | `0x4` | Return True if any window is focused. Important: If you are trying to tell how to dispatch your low-level inputs, do NOT use this. Use 'io.WantCaptureMouse' instead! Please read the FAQ! |
| `no_popup_hierarchy` | `0x8` | Do not consider popup hierarchy (do not treat popup emitter as parent of popup) (when used with _ChildWindows or _RootWindow) |
| `dock_hierarchy` | `0x10` | Consider docking hierarchy (treat dockspace host as parent of docked window) (when used with _ChildWindows or _RootWindow) |
| `root_and_child_windows` | `0x3` | Match the root window and its child windows. |

## See also

- [Flags overview](index.md)
