# Input text flags

`flags.input_text` — alias `imgui.InputTextFlags_`

Flags for text inputs: character filtering, password mode, undo, callbacks, and multi-line behavior.

## Usage

Pass the value to `imgui.input_text()`, `imgui.input_text_multiline()`, or `imgui.input_text_with_hint()`.

```python
from ara_imgui import App, flags, imgui

app = App("Input text flags")

def gui():
    password = imgui.input_text(
        "Password",
        flags=flags.input_text.password | flags.input_text.chars_no_blank,
    )
    imgui.text(f"Length: {len(password)}")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `chars_decimal` | `0x1` | Allow 0123456789.+-*/ |
| `chars_hexadecimal` | `0x2` | Allow 0123456789ABCDEFabcdef |
| `chars_scientific` | `0x4` | Allow 0123456789.+-*/eE (Scientific notation input) |
| `chars_uppercase` | `0x8` | Turn a..z into A..Z |
| `chars_no_blank` | `0x10` | Filter out spaces, tabs |
| `allow_tab_input` | `0x20` | Pressing TAB input a '\t' character into the text field |
| `enter_returns_true` | `0x40` | Return 'True' when Enter is pressed (as opposed to every time the value was modified). Consider disabling LiveEdit! or using IsItemDeactivatedAfterEdit() instead! |
| `escape_clears_all` | `0x80` | Escape key clears content if not empty, and deactivate otherwise (contrast to default behavior of Escape to revert) |
| `ctrl_enter_for_new_line` | `0x100` | In multi-line mode: validate with Enter, add new line with Ctrl+Enter (default is opposite: validate with Ctrl+Enter, add line with Enter). Note that Shift+Enter always enter a new line either way. |
| `read_only` | `0x200` | Read-only mode |
| `password` | `0x400` | Password mode, display all characters as '*', disable copy |
| `always_overwrite` | `0x800` | Overwrite mode |
| `auto_select_all` | `0x1000` | Select entire text when first taking mouse focus |
| `parse_empty_ref_val` | `0x2000` | InputFloat(), InputInt(), InputScalar() etc. only: parse empty string as zero value. |
| `display_empty_ref_val` | `0x4000` | InputFloat(), InputInt(), InputScalar() etc. only: when value is zero, do not display it. Generally used with `flags.input_text.parse_empty_ref_val`. |
| `no_horizontal_scroll` | `0x8000` | Disable following the cursor horizontally |
| `no_undo_redo` | `0x10000` | Disable undo/redo. Note that input text owns the text data while active, if you want to provide your own undo/redo stack you need e.g. to call ClearActiveID(). |
| `elide_left` | `0x20000` | When text doesn't fit, elide left side to ensure right side stays visible. Useful for path/filenames. Single-line only! |
| `callback_completion` | `0x40000` | Callback on pressing TAB (for completion handling) |
| `callback_history` | `0x80000` | Callback on pressing Up/Down arrows (for history handling) |
| `callback_always` | `0x100000` | Callback on each iteration. User code may query cursor position, modify text buffer. |
| `callback_char_filter` | `0x200000` | Callback on character inputs to replace or discard them. Modify 'EventChar' to replace or discard, or return 1 in callback to discard. |
| `callback_resize` | `0x400000` | Callback on buffer capacity changes request (beyond 'buf_size' parameter value), allowing the string to grow. Notify when the string wants to be resized (for string types which hold a cache of their Size). You will be provided a new BufSize in the callback and NEED to honor it. (see misc/cpp/imgui_stdlib.h for an example of using this) |
| `callback_edit` | `0x800000` | Callback on any edit. Note that InputText() already returns True on edit + you can always use IsItemEdited(). The callback is useful to manipulate the underlying buffer while focus is active. |
| `word_wrap` | `0x1000000` | InputTextMultiline(): word-wrap lines that are too long. |

## See also

- [Flags overview](index.md)
- [Input text widget](../widgets/input_text.md)
