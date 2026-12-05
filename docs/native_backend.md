# Native backend

Since version 3.0.0, Ara_imgui runs on a bundled native library instead of
`imgui_bundle` / `hello_imgui`. Python talks to the library through `ctypes`
only; there is no CPython extension module and no third-party Python package in
the runtime.

## Bundled components

The wheel contains one platform library:
`src/ara_imgui/_native/ara_imgui.dll`, `.so`, or `.dylib`.

| Component | Version | License |
| --- | --- | --- |
| Dear ImGui | 1.92.9 docking | MIT |
| cimgui | 1.92.9 (`1.92.9dock`) | MIT |
| GLFW | 3.4 | Zlib |

The OpenGL3 backend is linked into the same library. `App.run()` delegates the
window loop to a C shim (`ara_run`), which owns the GLFW window, the OpenGL
context, and the Dear ImGui context. Python callbacks are invoked once per
frame; exceptions raised in a callback are propagated back to Python after the
native window is torn down.

Docking is enabled. Multi-viewport (separate OS windows) is disabled in v1.

## Package layout

```text
src/ara_imgui/
├── app.py              # public App: theme, callbacks, main window
├── flags.py            # 30 public flag groups
├── theme.py            # 17 themes, palettes ported from hello_imgui (MIT)
├── imgui.py            # public module: native exports + Ara_imgui overrides
├── imgui.pyi           # type hints for the public module
├── _raw.py             # low-level backend, exposed as imgui.raw
├── _imgui.py           # value memory, ++ counters, context managers
├── _binding.py         # ctypes loading, signatures, error channel
├── _generated/         # generated ctypes enums, structs, and functions
├── _runner.py          # Python side of the windowed frame loop
└── _native/
    └── ara_imgui.dll / .so / .dylib
```

`_generated/` is produced by `tools/generate_bindings.py` from the pinned
cimgui files. Do not edit it by hand; use
`python tools/generate_bindings.py --check` to verify that it is current.

## Public `imgui` and low-level `imgui.raw`

`ara_imgui.imgui` re-exports the native surface and overrides the parts
Ara_imgui customizes:

- value widgets return the new value instead of `(changed, value)`;
- the value argument may be omitted or passed as `None` to reuse the previous
  value;
- `set_item_value()` changes a remembered value by widget ID;
- a label ending in `++` gets a unique per-label, per-frame counter ID;
- `child()`, `table()`, and `tree()` are context managers.

`imgui.raw` is the underlying native module. It keeps the raw Dear ImGui
results:

```python
from ara_imgui import App, imgui

app = App("Raw backend example")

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

Warning "Raw API is a documented subset"
    `imgui.raw` covers the widgets and helpers listed in this documentation.
    It is not a drop-in replacement for every symbol in `imgui_bundle.imgui`.
    Advanced modules such as ImPlot, ImGuizmo, node editors, file dialogs,
    markdown, and terminal widgets are not included.

## Headless use

The native context can be driven without opening a window. This is useful for
tests, layout tooling, and CI on machines without a display:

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

`raw.get_io()`, `raw.get_style()`, `raw.get_main_viewport()`, and
`raw.get_draw_data()` return mutable snake_case views over the native structs.

Headless mode builds Dear ImGui draw data only. It does not create a GPU
context or rasterize anything.

## Library loading and diagnostics

The native library is loaded lazily on the first native call, so
`import ara_imgui` succeeds even if the binary is missing. A missing or
incompatible library fails at the first call with the expected path in the
message.

Useful environment variables:

| Variable | Effect |
| --- | --- |
| `ARA_IMGUI_NATIVE_LIBRARY` | Load the native library from an explicit path instead of the packaged one. |
| `ARA_IMGUI_REQUIRE_NATIVE=1` | Make tests fail instead of skip when the native library is missing. |
| `ARA_IMGUI_REQUIRE_WINDOW=1` | Require a real OpenGL display for the windowed tests. |

Diagnostics from Python:

```python
from ara_imgui import _binding, imgui

print(_binding.library_path())
print(_binding.version())   # Dear ImGui version compiled into the library
print(imgui.get_version())  # the same value through the public module
```

`imgui.get_version()` reports the Dear ImGui version (1.92.9), not the
Ara_imgui package version.

## Building the library

A wheel installation does not compile anything. See
[Building from source](building.md) when you need to build the native library,
regenerate the bindings, or produce a wheel for a platform.
