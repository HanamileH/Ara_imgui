# Draw list flags

`flags.draw_list` — alias `imgui.ImDrawListFlags_`

Flags for an `ImDrawList` instance: anti-aliasing, vertex offsets, and text pixel snapping.

## Usage

These flags are normally set automatically by Dear ImGui; the documented 3.0 subset does not expose draw-list creation.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `anti_aliased_lines` | `0x1` | Enable anti-aliased lines/borders (*2 the number of triangles for 1.0 wide line or lines thin enough to be drawn using textures, otherwise *3 the number of triangles) |
| `anti_aliased_lines_use_tex` | `0x2` | Enable anti-aliased lines/borders using textures when possible. Require backend to render with bilinear filtering (NOT point/nearest filtering). |
| `anti_aliased_fill` | `0x4` | Enable anti-aliased edge around filled shapes (rounded rectangles, circles). |
| `allow_vtx_offset` | `0x8` | Can emit 'VtxOffset > 0' to allow large meshes. Set when '`flags.backend.renderer_has_vtx_offset`' is enabled. |
| `text_no_pixel_snap` | `0x10` | Disable automatically snapping AddText() calls to pixel boundaries. |

## See also

- [Flags overview](index.md)
