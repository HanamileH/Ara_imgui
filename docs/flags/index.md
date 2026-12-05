# Flag reference

Ara_imgui exposes Dear ImGui flag enums under `ara_imgui.flags`.
Each group is an `enum.IntFlag` class and has the same public
snake_case spellings as the corresponding `imgui.*Flags_` class.

Combine flags with the bitwise OR operator and pass the result to the
widget or backend field that accepts the group:

```python
from ara_imgui import App, flags, imgui

app = App("Flags")

def gui():
    password = imgui.input_text(
        "Password",
        flags=flags.input_text.password | flags.input_text.chars_no_blank,
    )
    imgui.text(f"Length: {len(password)}")

app.run(gui)
```

`imgui.WindowFlags_` and the other `imgui.*Flags_` names refer to the
same classes as the groups below. The original C member names
(`ImGuiWindowFlags_NoTitleBar`) are available only in the low-level
`ara_imgui._generated.enums` module; they are not members of the
public classes.

## Groups

### Windows and containers

| Group | Class | Summary |
| --- | --- | --- |
| [`flags.window`](window.md) | `imgui.WindowFlags_` | Flags for `imgui.begin()` and the window flags of child windows and popups. |
| [`flags.child`](child.md) | `imgui.ChildFlags_` | Flags for child regions created with `imgui.child()` or `imgui.begin_child()`. |
| [`flags.popup`](popup.md) | `imgui.PopupFlags_` | Flags for popup opening and querying. |
| [`flags.dock_node`](dock_node.md) | `imgui.DockNodeFlags_` | Flags for docking nodes and dock spaces, shared by child nodes. |

### Widgets

| Group | Class | Summary |
| --- | --- | --- |
| [`flags.button`](button.md) | `imgui.ButtonFlags_` | Extra behavior for invisible buttons and low-level button APIs. |
| [`flags.combo`](combo.md) | `imgui.ComboFlags_` | Flags for custom combo boxes created with `imgui.begin_combo()`. |
| [`flags.input`](input.md) | `imgui.InputFlags_` | Flags for the keyboard-shortcut and input-routing API. |
| [`flags.input_text`](input_text.md) | `imgui.InputTextFlags_` | Flags for text inputs: character filtering, password mode, undo, callbacks, and multi-line behavior. |
| [`flags.item`](item.md) | `imgui.ItemFlags_` | Flags shared by submitted items. |
| [`flags.list_clipper`](list_clipper.md) | `imgui.ListClipperFlags_` | Flags for `ImGuiListClipper`, used when a long list is submitted with manual clipping. |
| [`flags.multi_select`](multi_select.md) | `imgui.MultiSelectFlags_` | Flags for `BeginMultiSelect()`: selection modes, range selection, box selection, and navigation behavior. |
| [`flags.selectable`](selectable.md) | `imgui.SelectableFlags_` | Flags for `imgui.selectable()`: span behavior, double-click, disabled state, overlap, and navigation selection. |
| [`flags.slider`](slider.md) | `imgui.SliderFlags_` | Flags shared by sliders and drag widgets: logarithmic scale, text input, wrapping, clamping, and speed tweaks. |
| [`flags.tree_node`](tree_node.md) | `imgui.TreeNodeFlags_` | Flags for tree nodes and collapsing headers: default state, framing, span behavior, bullet/leaf styles, and lines. |
| [`flags.color_edit`](color_edit.md) | `imgui.ColorEditFlags_` | Flags for color editors, pickers, and color buttons: alpha preview, inputs, picker shape, and display mode. |

### Tables and tabs

| Group | Class | Summary |
| --- | --- | --- |
| [`flags.table`](table.md) | `imgui.TableFlags_` | Flags for `imgui.begin_table()`. |
| [`flags.table_column`](table_column.md) | `imgui.TableColumnFlags_` | Flags for `imgui.table_setup_column()`: width policy, resizing, sorting, visibility, indentation, and header behavior. |
| [`flags.table_row`](table_row.md) | `imgui.TableRowFlags_` | Flags for `imgui.table_next_row()`. |
| [`flags.tab_bar`](tab_bar.md) | `imgui.TabBarFlags_` | Flags for `imgui.begin_tab_bar()`: reordering, tab-list button, tooltips, overline, and fitting policy. |
| [`flags.tab_item`](tab_item.md) | `imgui.TabItemFlags_` | Flags for `imgui.begin_tab_item()`: unsaved marks, selection, closing, tooltips, reordering, and leading/trailing labels. |

### Interaction and state

| Group | Class | Summary |
| --- | --- | --- |
| [`flags.config`](config.md) | `imgui.ConfigFlags_` | Application-wide configuration stored in `io.config_flags`: keyboard/gamepad navigation, mouse and keyboard capture, docking, viewports, sRGB, and touch input. |
| [`flags.backend`](backend.md) | `imgui.BackendFlags_` | Capabilities reported by the platform and renderer backend in `io.backend_flags`. |
| [`flags.focused`](focused.md) | `imgui.FocusedFlags_` | Flags for window-focus queries: child windows, root windows, any window, popup hierarchy, and docking hierarchy. |
| [`flags.hovered`](hovered.md) | `imgui.HoveredFlags_` | Flags for hover queries: child and root windows, popup and docking hierarchy, blocked/overlapped states, tooltips, and delays. |
| [`flags.drag_drop`](drag_drop.md) | `imgui.DragDropFlags_` | Flags for drag-and-drop sources and payload targets: preview tooltips, hover handling, cross-context payloads, and delivery behavior. |
| [`flags.viewport`](viewport.md) | `imgui.ViewportFlags_` | Flags stored in `ImGuiViewport.flags`. |

### Drawing and fonts

| Group | Class | Summary |
| --- | --- | --- |
| [`flags.draw`](draw.md) | `imgui.ImDrawFlags_` | Flags for low-level drawing functions: corner rounding, closing paths, and internal masks. |
| [`flags.draw_list`](draw_list.md) | `imgui.ImDrawListFlags_` | Flags for an `ImDrawList` instance: anti-aliasing, vertex offsets, and text pixel snapping. |
| [`flags.font`](font.md) | `imgui.FontFlags_` | Flags for `ImFont`: load-error handling, glyph loading, baked-size locking, and implicit reference sizes. |
| [`flags.font_atlas`](font_atlas.md) | `imgui.FontAtlasFlags_` | Flags for `ImFontAtlas` build: texture height, mouse cursors, and baked lines. |

## See also

- [Core concepts](../concepts.md#flags) — combining flags and passing them to widgets
- [Widget overview](../widgets/index.md) — widgets that accept each group
- [Native backend](../native_backend.md) — `imgui.raw` and the native IO object
