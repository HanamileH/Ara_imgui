# Font atlas flags

`flags.font_atlas` — alias `imgui.FontAtlasFlags_`

Flags for `ImFontAtlas` build: texture height, mouse cursors, and baked lines.

## Usage

`App.load_font()` manages the atlas for you. The documented 3.0 subset does not expose atlas construction flags.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `no_power_of_two_height` | `0x1` | Don't round the height to next power of two |
| `no_mouse_cursors` | `0x2` | Don't build software mouse cursors into the atlas (save a little texture memory) |
| `no_baked_lines` | `0x4` | Don't build thick line textures into the atlas (save a little texture memory, allow support for point/nearest filtering). The AntiAliasedLinesUseTex features uses them, otherwise they will be rendered using polygons (more expensive for CPU/GPU). |

## See also

- [Flags overview](index.md)
