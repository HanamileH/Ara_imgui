# Ara_imgui

**Ara_imgui** is a compact, Python-first wrapper around
[Dear ImGui](https://github.com/ocornut/imgui). It provides a small, convenient
API for building desktop tools: windows, buttons, text fields, sliders, tables,
trees, popups, and more.

Version **3.0.0** ships a self-contained native backend. The wheel bundles
Dear ImGui 1.92.9 (docking), the cimgui C API, GLFW 3.4, and the OpenGL3
backend, so the runtime has **no Python dependencies** and does not need
`imgui_bundle`, `hello_imgui`, or `glfw`.

You do not need prior Dear ImGui experience. The documentation explains each
widget, its parameters, and complete runnable examples.

!!! note "Upgrading from 2.x"
    This documentation describes Ara_imgui 3.0.0. Start with
    [What's new in 3.0](whats_new_3_0.md) if you are migrating an existing
    application. The documented API is preserved, but `imgui.raw` and the
    packaging model changed.

## Features

- Start an application with a single `App.run()` call
- Value widgets return their new value directly
- Value widgets can remember their previous value when the value is omitted
- Explicit IDs, plus a convenient `++` counter for repeated widgets
- Context managers for child windows, tables, and tree nodes
- Named flag groups for input, sliders, tables, and other widgets
- 17 built-in themes and custom TTF fonts with DPI-aware sizing
- A bundled, dependency-free native backend
- A low-level `imgui.raw` API that also works **without a window**, for tests
  and tooling

## Installation

```bash
pip install ara_imgui
```

Wheels contain the prebuilt native library, so installing does not need a
compiler, CMake, or network access:

| Component | Requirement |
| --- | --- |
| Python | 3.10 – 3.14 |
| Windows | 10+ x86_64 (`win_amd64`) |
| macOS | 11+ universal2 (`macosx_11_0_universal2`) |
| Linux | x86_64 and aarch64, glibc 2.17+ (`manylinux_2_17`) |
| Graphics | OpenGL 3.3 core (macOS: 3.2 core); a working GPU driver |
| Linux display | The usual X11/Wayland client libraries required by GLFW |

Not supported in v1: Python below 3.10, 32-bit systems, mobile platforms,
WebAssembly, PyPy, and musllinux. On Linux without a display server, run
examples under `xvfb-run`.

Verify that the bundled native backend loads and check the Dear ImGui version:

```bash
python -c "from ara_imgui import imgui; print(imgui.get_version())"
# 1.92.9
```

The library is loaded lazily on the first native call, so importing the package
succeeds even if the binary is missing. To build the library yourself, see
[Building from source](building.md).

## Quick start

```python
from ara_imgui import App, imgui

app = App("Hello world")

def gui():
    imgui.text("Hello, world!")
    if imgui.button("Click me"):
        print("Clicked!")

app.run(gui)
```

`App.run()` opens a window and calls `gui()` once per frame. Every call draws
the interface for that frame; see [Core concepts](concepts.md) for the mental
model.

`App.run(render=None, update=None, terminate=None)` accepts three optional
callbacks:

- `render` draws the interface every frame inside a full-size, non-movable main
  window;
- `update` runs before `render` on every frame;
- `terminate` runs once after the window loop ends.

## Learn the basics

- [What's new in 3.0](whats_new_3_0.md) — the new backend, breaking changes,
  and migration steps
- [Core concepts](concepts.md) — frame loop, labels and IDs, values, vectors,
  flags, and context managers
- [Native backend](native_backend.md) — architecture, `imgui.raw`, and headless
  use
- [Widget overview](widgets/index.md) — every widget grouped by category
- [Flag reference](flags/index.md) — one page per flag group, with all members
- [Cheat sheet](cheat_sheet.md) — a one-page lookup table
- [Building from source](building.md) — native library, wheels, and release
  checks

## Value widgets

Widgets such as `input_text`, `input_int`, `slider_float`, `combo`, and
`checkbox` return their new value directly:

```python
from ara_imgui import App, imgui

app = App("Value widgets")

def gui():
    name = imgui.input_text("Name", default="")
    age = imgui.input_int("Age##input_id", default=18)

    imgui.text(f"Hello, {name or 'unknown'}! Age: {age}")

app.run(gui)
```

The value argument is optional. Omit it, or pass `None`, and the widget reuses
the value from the previous frame. Use `default=` for the first frame:

```python
name = imgui.input_text("Name")                    # remembered automatically
age = imgui.input_int("Age##input_id", default=18) # 18 on the first frame
```

You can change the remembered value from code:

```python
imgui.set_item_value("Age##input_id", 18)
```

To detect edits, call `imgui.is_item_changed()` immediately after the widget.
See [Value memory](widgets/value_memory.md),
[imgui.set_item_value](widgets/set_item_value.md), and
[imgui.is_item_changed](widgets/is_item_changed.md).

## Labels and IDs

Every interactive widget needs an ID that is unique inside its window. The
visible label doubles as the ID by default. Use `##` to keep a stable ID while
changing the visible text:

```python
imgui.input_text("Name##player_name")
```

For widgets created in a loop, a label ending in `++` generates an ID
automatically:

```python
for row in rows:
    imgui.input_text("Name++", row["name"])
    if imgui.button("Delete++"):
        ...
```

This is convenient while the order of rows is stable. When rows can be
inserted, removed, or reordered, use an explicit ID instead:

```python
for row in rows:
    imgui.input_text(f"Name##row_{row.id}", row["name"])
    if imgui.button(f"Delete##row_{row.id}"):
        ...
```

See [Labels and IDs](widgets/labels_and_ids.md) for the escape sequence,
warnings, and the full rules.

## Flags

Some widgets accept an optional `flags` bit mask. Named flag groups live in
`ara_imgui.flags`:

```python
from ara_imgui import App, flags, imgui

app = App("Flags")

def gui():
    input_flags = flags.input_text.chars_no_blank | flags.input_text.password
    password = imgui.input_text("Password", flags=input_flags)
    imgui.text(f"Length: {len(password)}")

app.run(gui)
```

Available groups: `backend`, `button`, `child`, `color_edit`, `combo`,
`config`, `dock_node`, `drag_drop`, `draw`, `draw_list`, `focused`, `font`,
`font_atlas`, `hovered`, `input`, `input_text`, `item`, `list_clipper`,
`multi_select`, `popup`, `selectable`, `slider`, `tab_bar`, `tab_item`,
`table`, `table_column`, `table_row`, `tree_node`, `viewport`, `window`.
See the [flag reference](flags/index.md) for one page per group, including the
full member tables and examples.

The public classes expose only the snake_case spellings. The C names
(`ImGuiInputTextFlags_CharsNoBlank`) live in the low-level
`ara_imgui._generated.enums` module and are not members of the public classes.
`imgui.WindowFlags_` refers to the same public class as `flags.window`, so both
of these work:

```python
imgui.WindowFlags_.no_decoration
flags.window.no_decoration
```

## Context managers

`imgui.child()`, `imgui.table()`, and `imgui.tree()` clean up their matching
`end` call for you:

```python
with imgui.child("Log", size=imgui.ImVec2(0, 120)):
    imgui.text("Child content")

with imgui.table("People", 3, ["Name", "Age", "Sex"]):
    imgui.text("John")
    imgui.next_column()
    imgui.text("25")
    imgui.next_column()
    imgui.text("Male")
    imgui.next_column()

with imgui.tree("Settings") as opened:
    if opened:
        imgui.text("Advanced options")
```

See [Child window](widgets/child.md), [Tables](widgets/table.md), and
[Trees](widgets/tree.md) for details.

## Fonts and themes

```python
from ara_imgui import App, imgui, themes

app = App("Font example")
app.apply_theme(themes.cherry)
app.load_font(R"C:\Windows\Fonts\Arial.ttf", font_size=20)

def gui():
    imgui.text("Custom font and theme")

app.run(gui)
```

`themes` is an enum. A plain string name also works:
`app.apply_theme("dark")`.

Available themes:

- `dark`, `light`, `classic`
- `material_flat`
- `photoshop_style`
- `gray_variations`, `gray_variations_darker`
- `microsoft_style`
- `cherry`
- `darcula`, `darcula_darker`
- `light_rounded`
- `so_dark_accent_blue`, `so_dark_accent_yellow`, `so_dark_accent_red`
- `black_is_black`, `white_is_white`

The public theme names match the `hello_imgui` theme names for compatibility,
and the palettes are ported into `ara_imgui.theme`. `themes.dark`, for example,
is the palette formerly known as `hello_imgui.ImGuiTheme_.imgui_colors_dark`.
The runtime never imports `hello_imgui` or `imgui_bundle`.

`App.load_font()` without arguments keeps the configured font or falls back to
the platform's default UI font. `App.load_default_font()` restores the built-in
Dear ImGui pixel font, which always renders at its native 13 px size.

## Native backend and headless use

Since 3.0, the public `imgui` module is a thin Python layer over the bundled
native ctypes backend. The low-level API is available as `imgui.raw`:

```python
from ara_imgui import App, imgui

app = App("Widget example")

name = "Michail"

def gui():
    global name

    changed, name = imgui.raw.input_text("Name", name)
    if changed:
        print(f"Name changed to {name}")

app.run(gui)
```

`imgui.raw` returns raw Dear ImGui results, such as `(changed, value)` tuples.
It intentionally covers the documented subset of Dear ImGui, not every symbol
from `imgui_bundle`. See [Native backend](native_backend.md) for the
architecture, headless example, and supported environment variables.

## Examples

The repository contains ready-to-run examples:

- [hello_world.py](https://github.com/HanamileH/Ara_imgui/blob/main/examples/hello_world.py) — basic "Hello, world!" with a button
- [basic_window.py](https://github.com/HanamileH/Ara_imgui/blob/main/examples/basic_window.py) — a simple window with an input field
- [custom_font.py](https://github.com/HanamileH/Ara_imgui/blob/main/examples/custom_font.py) — custom fonts and multilingual text
- [widget_examples.py](https://github.com/HanamileH/Ara_imgui/blob/main/examples/widget_examples.py) — most common widgets
- [table_example.py](https://github.com/HanamileH/Ara_imgui/blob/main/examples/table_example.py) — a table with headers
- [flags_example.py](https://github.com/HanamileH/Ara_imgui/blob/main/examples/flags_example.py) — an overview of the flag groups

## Dependencies

- Python 3.10 – 3.14
- No Python runtime dependencies
- OpenGL 3.3 core (macOS: 3.2 core) and a working GPU driver
- CMake and a C++17 compiler only when building the native library from source

`imgui_bundle` and `hello_imgui` are no longer installed or imported by
`ara_imgui`. They remain optional development dependencies for the differential
tests only.

## License

MIT License. Free to use and modify.

Bundled third-party components keep their own licenses: Dear ImGui and cimgui
are MIT, GLFW is Zlib. See the
[LICENSES folder](https://github.com/HanamileH/Ara_imgui/tree/main/LICENSES)
for the full texts.
