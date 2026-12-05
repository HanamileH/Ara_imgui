# Ara_imgui

**Ara_imgui** is a compact, Python-first wrapper around
[Dear ImGui](https://github.com/ocornut/imgui). It keeps the convenient
Ara_imgui API — one-call application launch, value-returning widgets, themes,
fonts, context managers — and ships its own native backend.

Since version **3.0.0** the runtime has:

- **no Python dependencies** — only the standard library, with `ctypes` as the
  bridge to the native code;
- a bundled native library containing **Dear ImGui 1.92.9 (docking)**,
  the **cimgui** C API, **GLFW 3.4** and the **OpenGL3** backend;
- one platform wheel for all supported Python versions (`py3-none-<platform>`);
- no runtime `imgui_bundle`, `hello_imgui` or `glfw` Python packages.

## Features

- Start a windowed Dear ImGui application with a single `App.run()` call.
- Value widgets return the new value directly; `imgui.is_item_changed()` reports
  whether the user edited it.
- Optional value memory: omit the value (or pass `None`) and the widget reuses
  the value it returned on the previous frame.
- Optional per-label `++` counter for widgets submitted repeatedly in a loop.
- Context managers for child regions, legacy columns/tables and tree nodes.
- Grouped, IDE-friendly flag enums in `ara_imgui.flags`.
- 17 built-in themes ported from `hello_imgui`.
- Custom TTF fonts with DPI-aware sizing; the built-in pixel font stays
  pixel-aligned.
- A low-level backend module, `imgui.raw`, usable **without a window** for
  headless tests and tooling.
- Ready-to-run examples in [`examples/`](./examples).

## Documentation

Detailed guides, the widget reference and older release notes are available at
[hanamileh.github.io/Ara_imgui](https://hanamileh.github.io/Ara_imgui/).

## Requirements and supported platforms

| Component | Requirement |
| --- | --- |
| Python | 3.10 – 3.14 |
| Windows | 10+ x86_64 (`win_amd64`) |
| macOS | 11+ universal2 (`macosx_11_0_universal2`) |
| Linux | x86_64 and aarch64, glibc 2.17+ (`manylinux_2_17`) |
| Graphics | OpenGL 3.3 core (macOS: 3.2 core); a working GPU driver |
| Linux display | The usual X11/Wayland client libraries required by GLFW |

Wheels contain the prebuilt native library, so installing from a wheel does not
need a compiler, CMake or network access. Not supported in v1: Python below
3.10, 32-bit systems, mobile platforms, WebAssembly, PyPy, and musllinux. On
Linux without a display server, run examples under `xvfb-run`.

## Installation

```bash
pip install ara_imgui
```

Verify that the bundled native backend loads:

```bash
python -c "from ara_imgui import imgui; print(imgui.raw.get_version())"
# 1.92.9
```

The native library is loaded lazily, on the first native call, so importing the
package succeeds even if the binary is missing. If it is missing, build the
library as described in [Building from source](#building-from-source).

## Quick start

```python
from ara_imgui import App, imgui

app = App("Hello world example")

def gui():
    imgui.text("Hello, world!")
    if imgui.button("Click me"):
        print("Clicked!")

app.run(gui)
```

`App.run(render=None, update=None, terminate=None)` accepts three optional
callbacks:

- `render` draws the interface every frame inside a full-size, non-movable main
  window;
- `update` runs before `render` on every frame;
- `terminate` runs once after the window loop ends.

The frame loop, GLFW window and OpenGL context are owned by the native runner;
Python callbacks are invoked once per frame. Exceptions raised in a callback are
propagated back to Python after the native window is torn down.

## Stateful widgets

Value widgets such as `input_text`, `combo`, `slider_float`, and `color_edit3`
return the new value directly. To find out whether the user changed it, call
`imgui.is_item_changed()` immediately after the widget:

```python
from ara_imgui import App, imgui

app = App("Widget example")

name = "Michail"
option = 0

def gui():
    global name, option

    name = imgui.input_text("Name", name)
    if imgui.is_item_changed():
        print(f"Name changed to {name}")

    option = imgui.combo("Option", option, ["One", "Two", "Three"])

app.run(gui)
```

Widgets that do not report a changed flag (buttons, tree nodes, layout helpers)
keep the usual ImGui return value.

The complete list of wrapped widgets lives in
[`src/ara_imgui/_imgui.py`](./src/ara_imgui/_imgui.py) (`CHANGED_WIDGETS`,
`LABEL_WIDGETS`, `VALUE_SPECS`). Type hints for the public module are in
[`src/ara_imgui/imgui.pyi`](./src/ara_imgui/imgui.pyi).

### Low-level `(changed, value)` results

The native backend is available as `imgui.raw`. It returns the raw ImGui
results and uses the same snake_case surface where practical:

```python
from ara_imgui import App, imgui

app = App("Widget example")

name = "Michail"
option = 0

def gui():
    global name, option

    changed, name = imgui.raw.input_text("Name", name)
    if changed:
        print(f"Name changed to {name}")

    _, option = imgui.raw.combo("Option", option, ["One", "Two", "Three"])

app.run(gui)
```

> **Breaking change in 3.0:** `imgui.raw` now points to the bundled native
> ctypes module, not to `imgui_bundle.imgui`. It intentionally covers the
> documented subset of Dear ImGui, not all 500+ symbols of `imgui_bundle`.

### Remembered widget values

The value can be omitted (or passed as `None`). In that case the widget reuses
the value it returned on the previous frame. Values are remembered by the widget
ID — the part of the label after `##` — so the same widget keeps its state
across frames. Use `default=` to set the value for the first frame:

```python
def gui():
    name = imgui.input_text("Name")
    age = imgui.input_int("Age##input_id", default=18)
    option = imgui.combo("Option", items=["One", "Two", "Three"])
```

Passing a value explicitly overwrites the remembered one, so both styles can be
mixed. For example, a button can reset a widget:

```python
new_age = 18 if imgui.button("Reset age") else None
age = imgui.input_int("Age##input_id", new_age, default=18)
```

The remembered value can also be changed explicitly with `set_item_value()`. It
accepts either the widget ID (the part after `##`) or the whole label:

```python
imgui.set_item_value("Age##input_id", 18)
```

Passing `None` forgets the remembered value, so the widget falls back to its
`default=` or zero value on the next frame.

### Automatic widget IDs with `++`

When the same widget is submitted several times in a loop, a label ending in
`++` gets a unique ID from a per-label counter. The counter restarts at zero
every frame:

```python
for row in rows:
    row_name["name"] = imgui.input_text("Name++", row["name"])
    if imgui.button("Delete++"):
        ...
```

The first `Name++` becomes `Name##Name_0`, the second `Name##Name_1`, and so
on. `Delete++` uses its own counter, independent of `Name++`.

Use `\++` when the label itself should end with a literal `++` (in Python
source, escape the backslash too):

```python
imgui.button("C\\++")  # displayed as C++
```

`++` cannot be combined with an explicit `##` ID: a warning is printed, and the
counter is appended to the explicit ID. Using `++` with a stateful (value)
widget also prints a warning, because a remembered value is attached to the
generated ID and can move to another item when the order changes.

> **This is not the best practice.** The counter depends on submission order:
> if rows are inserted, removed, or reordered, IDs shift and widgets can pick up
> another row's state. Use `++` only when the item order is stable. Otherwise
> specify an explicit ID, for example
> `imgui.input_text(f"Name##row_{row.id}", row["name"])`.

## Flag enums

Flag enums are located in `ara_imgui.flags` and are grouped by the widget or
function to which they relate:

```python
from ara_imgui import imgui, flags

input_flags = (
    flags.input_text.chars_no_blank
    | flags.input_text.password
)
password = imgui.input_text("Enter your password", password, flags=input_flags)
```

Available groups: `backend`, `button`, `child`, `color_edit`, `combo`,
`config`, `dock_node`, `drag_drop`, `draw`, `draw_list`, `focused`, `font`,
`font_atlas`, `hovered`, `input`, `input_text`, `item`, `list_clipper`,
`multi_select`, `popup`, `selectable`, `slider`, `tab_bar`, `tab_item`,
`table`, `table_column`, `table_row`, `tree_node`, `viewport`, `window`.

Each group has the same values as the corresponding `*Flags_` enum in Dear
ImGui. The public classes expose only the snake_case spellings: the C names
(`ImGuiWindowFlags_NoTitleBar`) live in the low-level
`ara_imgui._generated.enums` module and are not members of the public classes.
`imgui.WindowFlags_` refers to the same public class as `flags.window`.

The group members are declared directly on the enum classes, so editors and
type checkers complete a whole group: after typing `flags.slider.`, VS Code
(Pylance) suggests `logarithmic`, `no_input`, and the other slider flags.

## Context managers

`imgui.child()`, `imgui.table()`, and `imgui.tree()` can be used as context
managers, so the corresponding `end_child()` / `columns(1)` / `tree_pop()` call
is done for you:

```python
with imgui.child("Log", size=imgui.ImVec2(0, 120)):
    imgui.text("Child content")
```

`imgui.table()` wraps the legacy `imgui.columns()` API. Columns are set up for
you, and if `headers` is specified, they are drawn as the first row. Cells are
passed using `imgui.next_column()`, which automatically wraps to a new row after
the last column:

```python
with imgui.table("People", 3, ["Name", "Age", "Sex"]):
    for name, age, sex in people:
        imgui.text(name)
        imgui.next_column()

        imgui.text(str(age))
        imgui.next_column()

        imgui.text(sex)
        imgui.next_column()
```

`columns` can be omitted if `headers` is specified
(`imgui.table("People", headers=[...])`). Borders are enabled by default; pass
`borders=False` to disable them. If you need the modern table API (sorting,
resizing, scrolling), use `imgui.begin_table()` / `imgui.end_table()` directly.

A collapsed tree node should not draw its contents, so guard the body. The
context manager is truthy only while the node is open:

```python
with imgui.tree("Settings") as node:
    if node:
        imgui.text("Advanced options")
```

`imgui.child()` is also truthy while visible, so the same guard can be used
around expensive content.

## Custom fonts and themes

```python
from ara_imgui import App, imgui, themes

font_path = R"C:\Windows\Fonts\Arial.ttf"

app = App("Font Example")
app.apply_theme(themes.cherry)
app.load_font(font_path, font_size=20)

def gui():
    imgui.text("Sample text with custom font")

app.run(gui)
```

`App.load_font()` without arguments keeps the configured font or falls back to
the platform's default UI font. `App.load_default_font()` restores the built-in
Dear ImGui pixel font, which always renders at its native 13 px size.

### Themes

`themes` is an enum, so `themes.dark`, `themes.light`, `themes.cherry`, etc. can
be passed to `app.apply_theme()`. A plain string name also works:
`app.apply_theme("dark")`.

Available themes (the palettes are ports of the `hello_imgui` themes):

- `dark`
- `light`
- `classic`
- `material_flat`
- `photoshop_style`
- `gray_variations`
- `gray_variations_darker`
- `microsoft_style`
- `cherry`
- `darcula`
- `darcula_darker`
- `light_rounded`
- `so_dark_accent_blue`
- `so_dark_accent_yellow`
- `so_dark_accent_red`
- `black_is_black`
- `white_is_white`

Some of them keep the older internal names (for example, `themes.dark` is the
palette that used to be `hello_imgui.ImGuiTheme_.imgui_colors_dark`). This is
intentional to preserve backward compatibility with older versions of
`Ara_imgui`.

## Headless use

The native context can be driven without opening a window. This is useful for
tests, layout tooling and CI on machines without a display:

```python
from ara_imgui import imgui

raw = imgui.raw
context = raw.create_context()
try:
    io = raw.get_io()
    io.display_size = (800, 600)
    io.delta_time = 1 / 60

    raw.new_frame()
    raw.begin("Headless")
    raw.text("Hello")
    raw.end()
    raw.render()

    draw_data = raw.get_draw_data()
    print(raw.get_frame_count(), draw_data.valid)
finally:
    raw.destroy_context(context)
```

`raw.get_io()`, `raw.get_style()`, `raw.get_main_viewport()` and
`raw.get_draw_data()` return mutable snake_case views over the native structs.
Headless mode builds Dear ImGui draw data only; it does not create a GPU
context or rasterize anything.

## Backend architecture

```text
src/ara_imgui/
├── app.py              # public App: theme, callbacks, main window
├── flags.py            # 30 public flag groups
├── theme.py            # 17 themes, colors ported from hello_imgui (MIT)
├── imgui.py            # public module: native exports + Ara_imgui overrides
├── imgui.pyi           # type hints for the public module
├── _raw.py             # low-level backend, exposed as imgui.raw
├── _imgui.py           # value memory, ++ counters, context managers
├── _binding.py         # ctypes loading, signatures, error channel
├── _generated/         # generated ctypes enums, structs and functions
├── _runner.py          # Python side of the windowed frame loop
└── _native/
    └── ara_imgui.dll / .so / .dylib

native/
├── CMakeLists.txt
├── shim.cpp            # extern "C" runner and helpers
├── imconfig.h
└── abi_probe.cpp

vendor/                 # fetched by tools/fetch_vendor.py
├── imgui/              # 1.92.9 docking
├── glfw/               # 3.4
├── cimgui/             # 1.92.9 dock API
└── VERSIONS.json       # pinned versions and SHA-256 hashes
```

Key points:

- Python talks to the native library only through `ctypes`; the library is a
  plain C-ABI shared library, not a CPython extension module. That is why one
  wheel works on every supported Python version.
- `_generated/` is produced by `tools/generate_bindings.py` from the pinned
  cimgui JSON/header files. Do not edit those files by hand.
- `_binding.py` applies the generated signatures to the loaded library before
  the first call and reports missing symbols precisely.
- `_raw.py` implements the context lifecycle, frame/render entry points, struct
  views and the documented widget set.
- `App` delegates the window loop to `native/shim.cpp` (`ara_run`), which owns
  GLFW, the OpenGL context and the Dear ImGui context.
- Docking is enabled; multi-viewport (separate OS windows) is disabled in v1.

The native part is built from the pinned sources in `vendor/`:

| Source | Version | License |
| --- | --- | --- |
| Dear ImGui | 1.92.9 docking | MIT |
| cimgui | 1.92.9 (`1.92.9dock`) | MIT |
| GLFW | 3.4 | Zlib |

## Building from source

A wheel installation does not compile anything. Building the native library is
only needed for development, for a platform without a prebuilt wheel, or when
changing the native layer.

Prerequisites: CMake 3.24+, a C++17 compiler (MSVC 2022/2026 or MinGW-w64 on
Windows, Xcode command line tools on macOS, GCC/Clang on Linux), and — the first
time — network access to download the pinned vendored sources.

```bash
python tools/fetch_vendor.py        # download imgui, cimgui and GLFW
python tools/build_native.py        # build src/ara_imgui/_native/ara_imgui.*
python -m pip install -e ".[dev]"   # editable install plus build helpers
```

To build a distributable wheel, run the packaging helper after the native
library exists:

```bash
python tools/build_wheel.py
```

It verifies that the native library matches the target architecture, builds the
wheel through PEP 517 with the correct `py3-none-<platform>` tag, and inspects
the archive before it can be published: the native library, license texts and
platform tag must all be present. The result is written to `dist/`.

On Linux, build inside a `manylinux_2_17` container or pass the tag explicitly,
for example `--platform manylinux_2_17_x86_64`; a plain `linux_*` wheel is not
accepted by PyPI. On macOS the release target is
`--platform macosx_11_0_universal2`, and the dylib must contain both
architectures. Only wheels are published for v1; the sdist has no native build
hook and is not a supported installation path.

To verify the wheel the way a user receives it:

```bash
python tools/check_wheel_install.py dist/*.whl --windowed
```

This installs the wheel into a fresh venv with no index access, imports it from
outside the repository and creates a hidden window. The release workflow
(`.github/workflows/release.yml`) runs this on every supported platform, builds
the macOS universal2 and Linux manylinux wheels, and publishes on `v*` tags.

`tools/generate_bindings.py` is only needed after changing the pinned cimgui
version; the generated Python files are committed. Use
`python tools/generate_bindings.py --check` to verify that they are current.

For the detailed build configuration, ABI probe, troubleshooting and pinned
commit hashes, see [`docs/BUILD_SETUP.md`](./docs/BUILD_SETUP.md).

## Development and tests

```bash
python -m pytest -q
```

Set `ARA_IMGUI_REQUIRE_NATIVE=1` to fail instead of skip when the native library
is missing, and `ARA_IMGUI_REQUIRE_WINDOW=1` to require a real OpenGL display
for the windowed tests. `ARA_IMGUI_NATIVE_LIBRARY` points the loader at a
library built outside the package.

The test suite covers the public contract, a headless native context, raw
containers/widgets, themes, the windowed runner, the ABI layout and the
generated bindings. On Linux, run the windowed tests under `xvfb-run`.

## Examples

See the [`examples/`](./examples) folder:

* `hello_world.py` — Basic "Hello, world!" with a button.
* `basic_window.py` — A simple window with an input field.
* `custom_font.py` — Font rendering and multilingual text.
* `widget_examples.py` — Most common widgets.
* `table_example.py` — A table with headers built using `imgui.table()`.
* `flags_example.py` — A compact overview of the `ara_imgui.flags` groups.

## Migrating from 2.x

Version 3.0.0 replaces the `imgui_bundle`/`hello_imgui` runtime with the bundled
native backend. What to expect:

- **No runtime dependencies.** `imgui_bundle` and `hello_imgui` are no longer
  installed or imported by `ara_imgui`. They remain optional development
  dependencies for differential tests only.
- **The documented API is preserved.** `App`, `imgui`, `flags`, `themes`,
  value-returning widgets, `is_item_changed()`, `++` labels, remembered values
  and the context managers keep their behavior.
- **`imgui.raw` changed.** It now exposes the native backend, not
  `imgui_bundle.imgui`. Code that imported advanced `imgui_bundle` symbols
  (ImPlot, ImGuizmo, node editor, file dialogs, markdown, terminal, and other
  modules outside the documented subset) needs a different dependency.
- **No mixed backends.** Do not use `imgui_bundle` in the same process or ImGui
  context as `ara_imgui`.
- **Wheels are platform-specific but Python-version-independent.** Install the
  wheel matching the OS/architecture; no compiler is required.

## Limitations

- ImPlot, ImGuizmo, node editors, file dialogs, markdown and terminal widgets
  are not included.
- Docking core is enabled, but multi-viewport OS windows are disabled in v1.
- No Jupyter, WebAssembly or mobile backends.
- An sdist is not part of the v1 release: it would need the vendored sources
  and a native build hook. Only wheels are guaranteed to install without a
  toolchain.

## License

MIT License. Free to use and modify.

Bundled third-party components keep their own licenses; see
[`LICENSES/`](./LICENSES): Dear ImGui and cimgui are MIT, GLFW is Zlib.
