# Hovered flags

`flags.hovered` — alias `imgui.HoveredFlags_`

Flags for hover queries: child and root windows, popup and docking hierarchy, blocked/overlapped states, tooltips, and delays.

## Usage

Pass the value to `imgui.is_item_hovered(flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Hovered flags")

def gui():
    if imgui.button("Hover me"):
        print("Clicked")
    if imgui.is_item_hovered(
        flags.hovered.allow_when_disabled | flags.hovered.rect_only
    ):
        imgui.set_tooltip("The button is hovered")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | Return True if directly over the item/window, not obstructed by another window, not obstructed by an active popup or modal blocking inputs under them. |
| `child_windows` | `0x1` | IsWindowHovered() only: Return True if any children of the window is hovered |
| `root_window` | `0x2` | IsWindowHovered() only: Test from root window (top most parent of the current hierarchy) |
| `any_window` | `0x4` | IsWindowHovered() only: Return True if any window is hovered |
| `no_popup_hierarchy` | `0x8` | IsWindowHovered() only: Do not consider popup hierarchy (do not treat popup emitter as parent of popup) (when used with _ChildWindows or _RootWindow) |
| `dock_hierarchy` | `0x10` | IsWindowHovered() only: Consider docking hierarchy (treat dockspace host as parent of docked window) (when used with _ChildWindows or _RootWindow) |
| `allow_when_blocked_by_popup` | `0x20` | Return True even if a popup window is normally blocking access to this item/window |
| `allow_when_blocked_by_active_item` | `0x80` | Return True even if an active item is blocking access to this item/window. Useful for Drag and Drop patterns. |
| `allow_when_overlapped_by_item` | `0x100` | IsItemHovered() only: Return True even if the item uses AllowOverlap mode and is overlapped by another hoverable item. |
| `allow_when_overlapped_by_window` | `0x200` | IsItemHovered() only: Return True even if the position is obstructed or overlapped by another window. |
| `allow_when_disabled` | `0x400` | IsItemHovered() only: Return True even if the item is disabled |
| `no_nav_override` | `0x800` | IsItemHovered() only: Disable using keyboard/gamepad navigation state when active, always query mouse |
| `allow_when_overlapped` | `0x300` | Allow when overlapped by another item or window. |
| `rect_only` | `0x3A0` | Test the item rectangle only, ignoring clipping. |
| `root_and_child_windows` | `0x3` | Match the root window and its child windows. |
| `for_tooltip` | `0x1000` | Shortcut for standard flags when using IsItemHovered() + SetTooltip() sequence. |
| `stationary` | `0x2000` | Require mouse to be stationary for style.HoverStationaryDelay (~0.15 sec) _at least one time_. After this, can move on same item/window. Using the stationary test tends to reduces the need for a long delay. |
| `delay_none` | `0x4000` | IsItemHovered() only: Return True immediately (default). As this is the default you generally ignore this. |
| `delay_short` | `0x8000` | IsItemHovered() only: Return True after style.HoverDelayShort elapsed (~0.15 sec) (shared between items) + requires mouse to be stationary for style.HoverStationaryDelay (once per item). |
| `delay_normal` | `0x10000` | IsItemHovered() only: Return True after style.HoverDelayNormal elapsed (~0.40 sec) (shared between items) + requires mouse to be stationary for style.HoverStationaryDelay (once per item). |
| `no_shared_delay` | `0x20000` | IsItemHovered() only: Disable shared delay system where moving from one item to the next keeps the previous timer for a short time (standard for tooltips with long delays) |

## See also

- [Flags overview](index.md)
