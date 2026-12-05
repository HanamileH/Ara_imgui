# Draw flags

`flags.draw` — alias `imgui.ImDrawFlags_`

Flags for low-level drawing functions: corner rounding, closing paths, and internal masks.

## Usage

The documented 3.0 widget subset does not expose `ImDrawList` drawing functions directly.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `round_corners_top_left` | `0x10` | Round top-left corner only (when rounding > 0.0, we default to all corners). |
| `round_corners_top_right` | `0x20` | Round top-right corner only (when rounding > 0.0, we default to all corners). |
| `round_corners_bottom_left` | `0x40` | Round bottom-left corner only (when rounding > 0.0, we default to all corners). |
| `round_corners_bottom_right` | `0x80` | Round bottom-right corner only (when rounding > 0.0, we default to all corners). |
| `round_corners_none` | `0x100` | Disable rounding even if `float rounding > 0.0`. This is NOT zero, NOT an implicit flag! |
| `round_corners_all` | `0xF0` | (Default!!) |
| `round_corners_top` | `0x30` | Round both top corners. |
| `round_corners_bottom` | `0xC0` | Round both bottom corners. |
| `round_corners_left` | `0x50` | Round both left corners. |
| `round_corners_right` | `0xA0` | Round both right corners. |
| `closed` | `0x200` | PathStroke(), AddPolyline(): specify that shape should be closed. |

## Internal and mask flags

These members are implementation details or bit masks. Use the
named composite flags where possible.

| Flag | Value | Description |
| --- | --- | --- |
| `round_corners_default_` | `0xF0` | Default corner rounding (`round_corners_all`). |
| `round_corners_mask_` | `0x1F0` | Mask covering all corner bits. |
| `invalid_mask_` | `-2147483633` | == 0x8000000F, |

## See also

- [Flags overview](index.md)
