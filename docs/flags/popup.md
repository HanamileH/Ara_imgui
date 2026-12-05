# Popup flags

`flags.popup` — alias `imgui.PopupFlags_`

Flags for popup opening and querying. They select the mouse button, control reopening, and restrict where a popup may appear.

## Usage

Pass the value to `imgui.open_popup(str_id, popup_flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Popup flags")

def gui():
    if imgui.button("Open context menu"):
        imgui.open_popup(
            "menu",
            popup_flags=flags.popup.no_open_over_existing_popup,
        )

    if imgui.begin_popup("menu"):
        imgui.text("Popup content")
        imgui.end_popup()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `mouse_button_left` | `0x4` | For BeginPopupContext*(): open on Left Mouse release. Only one button allowed! |
| `mouse_button_right` | `0x8` | For BeginPopupContext*(): open on Right Mouse release. Only one button allowed! (default) |
| `mouse_button_middle` | `0xC` | For BeginPopupContext*(): open on Middle Mouse release. Only one button allowed! |
| `no_reopen` | `0x20` | For OpenPopup*(), BeginPopupContext*(): don't reopen same popup if already open (won't reposition, won't reinitialize navigation) |
| `no_open_over_existing_popup` | `0x80` | For OpenPopup*(), BeginPopupContext*(): don't open if there's already a popup at the same level of the popup stack |
| `no_open_over_items` | `0x100` | For BeginPopupContextWindow(): don't return True when hovering items, only when hovering empty space |
| `any_popup_id` | `0x400` | For IsPopupOpen(): ignore the ImGuiID parameter and test for any popup. |
| `any_popup_level` | `0x800` | For IsPopupOpen(): search/test at any level of the popup stack (default test in the current level) |
| `any_popup` | `0xC00` | Match any popup, regardless of ID and level. |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `mouse_button_shift_` | `0x2` | [Internal] |
| `mouse_button_mask_` | `0xC` | [Internal] |
| `invalid_mask_` | `0x3` | [Internal] Reserve legacy bits 0-1 to detect incorrectly passing 1 or 2 to the function. |

## See also

- [Flags overview](index.md)
- [Popup widget](../widgets/popups.md)
