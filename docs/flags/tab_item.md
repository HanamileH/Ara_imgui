# Tab item flags

`flags.tab_item` — alias `imgui.TabItemFlags_`

Flags for `imgui.begin_tab_item()`: unsaved marks, selection, closing, tooltips, reordering, and leading/trailing labels.

## Usage

Pass the value to `imgui.begin_tab_item(label, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Tab item flags")

def gui():
    if imgui.begin_tab_bar("settings"):
        selected, _ = imgui.begin_tab_item(
            "Document",
            flags=flags.tab_item.unsaved_document,
        )
        if selected:
            imgui.text("Unsaved document")
            imgui.end_tab_item()
        imgui.end_tab_bar()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `unsaved_document` | `0x1` | Display a dot next to the title + set `flags.tab_item.no_assumed_closure`. |
| `set_selected` | `0x2` | Trigger flag to programmatically make the tab selected when calling BeginTabItem() |
| `no_close_with_middle_mouse_button` | `0x4` | Disable behavior of closing tabs (that are submitted with p_open != None) with middle mouse button. You may handle this behavior manually on user's side with if (IsItemHovered() && IsMouseClicked(2)) *p_open = False. |
| `no_push_id` | `0x8` | Don't call PushID()/PopID() on BeginTabItem()/EndTabItem() |
| `no_tooltip` | `0x10` | Disable tooltip for the given tab |
| `no_reorder` | `0x20` | Disable reordering this tab or having another tab cross over this tab |
| `leading` | `0x40` | Enforce the tab position to the left of the tab bar (after the tab list popup button) |
| `trailing` | `0x80` | Enforce the tab position to the right of the tab bar (before the scrolling buttons) |
| `no_assumed_closure` | `0x100` | Tab is selected when trying to close + closure is not immediately assumed (will wait for user to stop submitting the tab). Otherwise closure is assumed when pressing the X, so if you keep submitting the tab may reappear at end of tab bar. |

## See also

- [Flags overview](index.md)
- [Tab item widget](../widgets/tabs.md)
