# imgui.text

## Description

Draws a line of text in the current window or child region. Use it for labels,
instructions, status messages, and any other read-only content. Text does not
react to clicks and does not keep state.

If you need a value formatted into the text, format it in Python first with an
f-string or `str()`.

## Syntax

```py
imgui.text(text)
```

## Parameters

- **text** – (str) The text to draw. Non-string values should be converted with `str()` or an f-string.

## Return

- This function does not return a value.

## Usage example

```python
from ara_imgui import App, imgui

app = App("Text example")

def gui():
    imgui.text("Hello, world!")
    imgui.text(str(123))
    imgui.text(f"pi = {3.14159265:.2f}")

app.run(gui)
```

`imgui.text` is the text-drawing helper in the Ara_imgui 3.0 subset. The
`text_colored`, `text_disabled`, `text_wrapped`, `text_link`, and
`text_link_open_url` conveniences from the 2.x / `imgui_bundle` API are not
provided by this subset. Use the plain text widget for read-only content.

## See also

- [Text concepts](../concepts.md#text)
