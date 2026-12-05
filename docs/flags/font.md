# Font flags

`flags.font` — alias `imgui.FontFlags_`

Flags for `ImFont`: load-error handling, glyph loading, baked-size locking, and implicit reference sizes.

## Usage

`App.load_font()` does not expose font flags. The class is part of the low-level Dear ImGui surface.

> **Note:** Use `App.load_font()` for application fonts. These flags are for low-level font configuration.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `no_load_error` | `0x2` | Do not report an error if the font fails to load. |
| `no_load_glyphs` | `0x4` | Do not load glyphs for this font (useful for merged fonts). |
| `lock_baked_sizes` | `0x8` | Lock baked sizes so the font does not rebake at other sizes. |
| `implicit_ref_size` | `0x10` | Use an implicit reference size for font baking. |

## See also

- [Flags overview](index.md)
