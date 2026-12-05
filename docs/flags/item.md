# Item flags

`flags.item` — alias `imgui.ItemFlags_`

Flags shared by submitted items. They control tab stops, navigation, popup closing, duplicate IDs, disabled state, and live editing.

## Usage

These flags belong to `PushItemFlag()`. The documented 3.0 widget subset does not wrap item-flag pushing.

> **Note:** Item flags are mostly a low-level tool. Application code normally uses widget-specific flags instead.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | Default: |
| `no_tab_stop` | `0x1` | False // Disable keyboard tabbing. This is a "lighter" version of `flags.item.no_nav`. |
| `no_nav` | `0x2` | False // Disable any form of focusing: keyboard/gamepad directional navigation and SetKeyboardFocusHere() calls. |
| `no_nav_default_focus` | `0x4` | False // Disable item being a candidate for default focus (e.g. used by title bar items). |
| `button_repeat` | `0x8` | False // Any button-like behavior will have repeat mode enabled (based on io.KeyRepeatDelay and io.KeyRepeatRate values). Note that you can also call IsItemActive() after any button to tell if it is being held. |
| `auto_close_popups` | `0x10` | True // MenuItem()/Selectable() automatically close their parent popup window. |
| `allow_duplicate_id` | `0x20` | False // Allow submitting an item with the same identifier as an item already submitted this frame without triggering a warning tooltip if io.ConfigDebugHighlightIdConflicts is set. |
| `disabled` | `0x40` | False // [Internal] Disable interactions. DOES NOT affect visuals. This is used by BeginDisabled()/EndDisabled() and only provided here so you can read back via GetItemFlags(). |
| `live_edit_on_input_text` | `0x80` | True // InputText: apply keyboard edits to backing value while typing. Otherwise, edits are applied when validating, tabbing out or losing focus. |
| `live_edit_on_input_scalar` | `0x100` | False // DragXXX, SliderXXX, InputScalar: apply keyboard edits to backing value while typing. Otherwise, edits are applied when validating, tabbing out or losing focus. |
| `live_edit_on_input` | `0x180` | Apply live edits when the input value changes. |

## See also

- [Flags overview](index.md)
