# List clipper flags

`flags.list_clipper` — alias `imgui.ListClipperFlags_`

Flags for `ImGuiListClipper`, used when a long list is submitted with manual clipping.

## Usage

The documented 3.0 widget subset does not expose a list-clipper wrapper.

> **Note:** The class is provided for compatibility with the Dear ImGui API.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `no_set_table_row_counters` | `0x1` | [Internal] Disabled modifying table row counters. Avoid assumption that 1 clipper item == 1 table row. |

## See also

- [Flags overview](index.md)
