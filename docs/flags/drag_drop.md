# Drag-drop flags

`flags.drag_drop` — alias `imgui.DragDropFlags_`

Flags for drag-and-drop sources and payload targets: preview tooltips, hover handling, cross-context payloads, and delivery behavior.

## Usage

These flags belong to `BeginDragDropSource()` and `AcceptDragDropPayload()`. The documented 3.0 widget subset does not wrap the drag-drop API.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `source_no_preview_tooltip` | `0x1` | Disable preview tooltip. By default, a successful call to BeginDragDropSource opens a tooltip so you can display a preview or description of the source contents. This flag disables this behavior. |
| `source_no_disable_hover` | `0x2` | By default, when dragging we clear data so that IsItemHovered() will return False, to avoid subsequent user code submitting tooltips. This flag disables this behavior so you can still call IsItemHovered() on the source item. |
| `source_no_hold_to_open_others` | `0x4` | Disable the behavior that allows to open tree nodes and collapsing header by holding over them while dragging a source item. |
| `source_allow_null_id` | `0x8` | Allow items such as Text(), Image() that have no unique identifier to be used as drag source, by manufacturing a temporary identifier based on their window-relative position. This is extremely unusual within the dear imgui ecosystem and so we made it explicit. |
| `source_extern` | `0x10` | External source (from outside of dear imgui), won't attempt to read current item/window info. Will always return True. Only one Extern source can be active simultaneously. |
| `payload_auto_expire` | `0x20` | Automatically expire the payload if the source cease to be submitted (otherwise payloads are persisting while being dragged) |
| `payload_no_cross_context` | `0x40` | Hint to specify that the payload may not be copied outside current dear imgui context. |
| `payload_no_cross_process` | `0x80` | Hint to specify that the payload may not be copied outside current process. |
| `accept_before_delivery` | `0x400` | AcceptDragDropPayload() will returns True even before the mouse button is released. You can then call IsDelivery() to test if the payload needs to be delivered. |
| `accept_no_draw_default_rect` | `0x800` | Do not draw the default highlight rectangle when hovering over target. |
| `accept_no_preview_tooltip` | `0x1000` | Request hiding the BeginDragDropSource tooltip from the BeginDragDropTarget site. |
| `accept_draw_as_hovered` | `0x2000` | Accepting item will render as if hovered. Useful for e.g. a Button() used as a drop target. |
| `accept_peek_only` | `0xC00` | For peeking ahead and inspecting the payload before delivery. |

## See also

- [Flags overview](index.md)
