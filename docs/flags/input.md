# Input flags

`flags.input` — alias `imgui.InputFlags_`

Flags for the keyboard-shortcut and input-routing API. They are different from input-text flags, which apply to text fields.

## Usage

These flags belong to `Shortcut()` and item input routing. The documented 3.0 widget subset does not wrap those functions.

> **Note:** Use `flags.input_text` for `imgui.input_text()` and its variants.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `repeat` | `0x1` | Enable repeat. Return True on successive repeats. Default for legacy IsKeyPressed(). NOT Default for legacy IsMouseClicked(). MUST BE == 1. |
| `route_active` | `0x400` | Route to active item only. |
| `route_focused` | `0x800` | Route to windows in the focus stack (DEFAULT). Deep-most focused window takes inputs. Active item takes inputs over deep-most focused window. |
| `route_global` | `0x1000` | Global route (unless a focused window or active item registered the route). |
| `route_always` | `0x2000` | Do not register route, poll keys directly. |
| `route_over_focused` | `0x4000` | Option: global route: higher priority than focused route (unless active item in focused route). |
| `route_over_active` | `0x8000` | Option: global route: higher priority than active item. Unlikely you need to use that: will interfere with every active items, e.g. Ctrl+A registered by InputText will be overridden by this. May not be fully honored as user/internal code is likely to always assume they can access keys when active. |
| `route_unless_bg_focused` | `0x10000` | Option: global route: will not be applied if underlying background/None is focused (== no Dear ImGui windows are focused). Useful for overlay applications. |
| `route_from_root_window` | `0x20000` | Option: route evaluated from the point of view of root window rather than current window. |
| `tooltip` | `0x40000` | Automatically display a tooltip when hovering item [BETA] Unsure of right api (opt-in/opt-out) |

## See also

- [Flags overview](index.md)
