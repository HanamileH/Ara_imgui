# Tab bar flags

`flags.tab_bar` — alias `imgui.TabBarFlags_`

Flags for `imgui.begin_tab_bar()`: reordering, tab-list button, tooltips, overline, and fitting policy.

## Usage

Pass the value to `imgui.begin_tab_bar(str_id, flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Tab bar flags")

def gui():
    if imgui.begin_tab_bar(
        "settings",
        flags=flags.tab_bar.reorderable | flags.tab_bar.fitting_policy_shrink,
    ):
        if imgui.begin_tab_item("General")[0]:
            imgui.text("General settings")
            imgui.end_tab_item()
        imgui.end_tab_bar()

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `reorderable` | `0x1` | Allow manually dragging tabs to re-order them + New tabs are appended at the end of list |
| `auto_select_new_tabs` | `0x2` | Automatically select new tabs when they appear |
| `tab_list_popup_button` | `0x4` | Disable buttons to open the tab list popup |
| `no_close_with_middle_mouse_button` | `0x8` | Disable behavior of closing tabs (that are submitted with p_open != None) with middle mouse button. You may handle this behavior manually on user's side with if (IsItemHovered() && IsMouseClicked(2)) *p_open = False. |
| `no_tab_list_scrolling_buttons` | `0x10` | Disable scrolling buttons (apply when fitting policy is `flags.tab_bar.fitting_policy_scroll`) |
| `no_tooltip` | `0x20` | Disable tooltips when hovering a tab |
| `draw_selected_overline` | `0x40` | Draw selected overline markers over selected tab |
| `fitting_policy_mixed` | `0x80` | Shrink down tabs when they don't fit, until width is style.TabMinWidthShrink, then enable scrolling. Setting TabMinWidthShrink to FLT_MAX makes this behave like `flags.tab_bar.fitting_policy_scroll`. |
| `fitting_policy_shrink` | `0x100` | Shrink down tabs when they don't fit |
| `fitting_policy_scroll` | `0x200` | Enable scrolling buttons when tabs don't fit |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `fitting_policy_mask_` | `0x380` | Mask covering the tab-bar fitting-policy bits. |
| `fitting_policy_default_` | `0x80` | Default fitting policy (`fitting_policy_mixed`). |

## See also

- [Flags overview](index.md)
- [Tab bar widget](../widgets/tabs.md)
