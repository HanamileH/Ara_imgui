# Tree node flags

`flags.tree_node` — alias `imgui.TreeNodeFlags_`

Flags for tree nodes and collapsing headers: default state, framing, span behavior, bullet/leaf styles, and lines.

## Usage

Pass the value to `imgui.tree_node_ex(..., flags=...)` or `imgui.collapsing_header(..., flags=...)`.

```python
from ara_imgui import App, flags, imgui

app = App("Tree node flags")

def gui():
    if imgui.collapsing_header(
        "Details",
        flags=flags.tree_node.default_open | flags.tree_node.framed,
    ):
        imgui.text("Visible by default")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `selected` | `0x1` | Draw as selected |
| `framed` | `0x2` | Draw frame with background (e.g. for CollapsingHeader) |
| `allow_overlap` | `0x4` | Hit testing will allow subsequent widgets to overlap this one. Require previous frame HoveredId to match before being usable. Shortcut to calling SetNextItemAllowOverlap(). |
| `no_tree_push_on_open` | `0x8` | Don't do a TreePush() when open (e.g. for CollapsingHeader) = no extra indent nor pushing on ID stack |
| `no_auto_open_on_log` | `0x10` | Don't automatically and temporarily open node when Logging is active (by default logging will automatically open tree nodes) |
| `default_open` | `0x20` | Default node to be open |
| `open_on_double_click` | `0x40` | Open on double-click instead of simple click (default for multi-select unless any _OpenOnXXX behavior is set explicitly). Both behaviors may be combined. |
| `open_on_arrow` | `0x80` | Open when clicking on the arrow part (default for multi-select unless any _OpenOnXXX behavior is set explicitly). Both behaviors may be combined. |
| `leaf` | `0x100` | No collapsing, no arrow (use as a convenience for leaf nodes). Note: will always open a tree/id scope and return True. If you never use that scope, add `flags.tree_node.no_tree_push_on_open`. |
| `bullet` | `0x200` | Display a bullet instead of arrow. IMPORTANT: node can still be marked open/close if you don't set the _Leaf flag! |
| `frame_padding` | `0x400` | Use FramePadding (even for an unframed text node) to vertically align text baseline to regular widget height. Equivalent to calling AlignTextToFramePadding() before the node. |
| `span_avail_width` | `0x800` | Extend hit box to the right-most edge, even if not framed. This is not the default in order to allow adding other items on the same line without using AllowOverlap mode. |
| `span_full_width` | `0x1000` | Extend hit box to the left-most and right-most edges (cover the indent area). |
| `span_label_width` | `0x2000` | Narrow hit box + narrow hovering highlight, will only cover the label text. |
| `span_all_columns` | `0x4000` | Frame will span all columns of its container table (label will still fit in current column) |
| `label_span_all_columns` | `0x8000` | Label will span all columns of its container table |
| `nav_left_jumps_to_parent` | `0x20000` | Nav: left arrow moves back to parent. This is processed in TreePop() when there's an unfulfilled Left nav request remaining. |
| `collapsing_header` | `0x1A` | Use collapsing-header behavior for this node. |
| `draw_lines_none` | `0x40000` | No lines drawn |
| `draw_lines_full` | `0x80000` | Horizontal lines to child nodes. Vertical line drawn down to TreePop() position: cover full contents. Faster (for large trees). |
| `draw_lines_to_nodes` | `0x100000` | Horizontal lines to child nodes. Vertical line drawn down to bottom-most child node. Slower (for large trees). |

## See also

- [Flags overview](index.md)
- [Tree node widget](../widgets/tree.md)
