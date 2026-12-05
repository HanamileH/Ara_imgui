# What's new in Ara_imgui 3.0

Version **3.0.0** replaces the `imgui_bundle` / `hello_imgui` runtime with a
self-contained native backend. The user-facing API keeps its shape, but the
dependency and packaging model is different.

This page summarizes the changes and gives a migration checklist. The complete
documentation already describes the 3.0 API; see [Core concepts](concepts.md)
for the everyday usage.

## Highlights

- **No Python runtime dependencies.** The package uses only the standard
  library; `ctypes` is the bridge to the native library.
- **Bundled native library.** Dear ImGui 1.92.9 (docking), the cimgui C API,
  GLFW 3.4, and the OpenGL3 backend are compiled into
  `ara_imgui/_native/ara_imgui.*`.
- **One wheel per platform, independent of the Python version.** The wheel tag
  is `py3-none-<platform>`: `py3-none-win_amd64`,
  `py3-none-macosx_11_0_universal2`, `py3-none-manylinux_2_17_x86_64`, or
  `py3-none-manylinux_2_17_aarch64`.
- **Public API preserved.** `App`, `imgui`, `flags`, `themes`, value-returning
  widgets, `is_item_changed()`, remembered values, `++` labels, and the context
  managers keep their behavior.
- **New low-level backend.** `imgui.raw` now points at the bundled ctypes
  module and works without a window.

## Breaking changes

### `imgui.raw` is no longer `imgui_bundle.imgui`

`imgui.raw` exposes the native backend. It intentionally covers the documented
subset of Dear ImGui, not all 500+ symbols of `imgui_bundle`. Code that used
advanced `imgui_bundle` modules needs a different dependency:

- ImPlot, ImGuizmo, and node editors;
- file dialogs, markdown, and terminal widgets;
- other `imgui_bundle` modules outside the documented subset.

Do not mix `imgui_bundle` and `ara_imgui` in the same process or ImGui context.
The two packages would try to own different Dear ImGui instances.

### Flag classes expose snake_case members only

The public flag classes in `ara_imgui.flags` use the same snake_case spellings
as before, but the C member names are no longer members of those classes:

```python
from ara_imgui import flags, imgui

# Public snake_case spelling (3.0 and later)
flags.input_text.chars_no_blank
flags.window.no_decoration
imgui.WindowFlags_.no_decoration  # same public class as flags.window

# C member names are low-level only, not part of the public classes:
# from ara_imgui._generated.enums import ImGuiInputTextFlags_
```

Use `ara_imgui.flags`, `imgui.WindowFlags_`, and the other `imgui.*Flags_`
aliases in application code.

### Installation requirements changed

Ara_imgui 3.0 requires Python 3.10 – 3.14 and a platform wheel. The release
supports Windows x86_64, macOS 11+ universal2, and Linux x86_64/aarch64 with
glibc 2.17+. Python below 3.10, 32-bit systems, mobile platforms, WebAssembly,
PyPy, musllinux, and sdists are not supported in v1.

Installing a wheel does not require a compiler, CMake, or `imgui_bundle`.

### The built-in pixel font keeps its native size

`App.load_default_font()` restores the built-in Dear ImGui pixel font, which
always renders at its native 13 px size. `font_size` applies only to custom TTF
fonts. This keeps the default font pixel-aligned.

### Some 2.x convenience helpers are not in the subset

The documented 3.0 subset provides `imgui.text()` and the rest of the widgets
listed in this documentation. The `text_colored`, `text_disabled`,
`text_wrapped`, `text_link`, `text_link_open_url`, and
`close_current_popup` helpers from the 2.x / `imgui_bundle` passthrough API are
not part of it. Regular popups close when the user clicks outside them or
presses Escape; modal dialogs close through their `p_open` state.

### Themes are ported, not delegated

The 17 theme palettes are embedded in `ara_imgui.theme` instead of being read
from `hello_imgui`. The public theme names are unchanged, so
`app.apply_theme(themes.cherry)` and `app.apply_theme("cherry")` still work.

## Compatibility

The documented Ara_imgui API is preserved:

| Area | Status in 3.0 |
| --- | --- |
| `App`, `App.run()`, callbacks | Unchanged |
| `App.apply_theme()`, `App.load_font()`, `App.load_default_font()` | Unchanged |
| Value widgets and `is_item_changed()` | Unchanged |
| Remembered values, `set_item_value()`, `default=` | Unchanged |
| `++` label counters and `\++` escape | Unchanged |
| `imgui.child()`, `imgui.table()`, `imgui.tree()` context managers | Unchanged |
| `ara_imgui.flags` groups and `imgui.*Flags_` classes | Same public spellings |
| `themes` enum and theme names | Unchanged |
| `imgui.raw` | New native backend and documented subset |
| Advanced `imgui_bundle` symbols | Not provided |

Widgets that do not report a changed flag (buttons, tree nodes, layout helpers)
keep the usual Dear ImGui return values.

## Migration checklist

1. **Install the 3.0 wheel** for the current OS and architecture:

    ```bash
    pip install --upgrade ara_imgui
    ```

2. **Remove direct `imgui_bundle` / `hello_imgui` imports** from application
   code if they were only there as Ara_imgui's backend. Use `ara_imgui.imgui`
   and `ara_imgui.flags` instead.

3. **Check `imgui.raw` calls.** They return raw Dear ImGui results and may use
   module-level functions that are part of the documented subset only. Advanced
   modules such as ImPlot and ImGuizmo are not available.

4. **Check flag member names.** Keep `flags.*` and `imgui.*Flags_` snake_case
   spellings; do not rely on C member names on the public classes.

5. **Verify the backend** after installation:

    ```bash
    python -c "from ara_imgui import imgui; print(imgui.get_version())"
    # 1.92.9
    ```

6. **Run the application** on a machine with OpenGL 3.3 core (macOS 3.2 core).
   On Linux without a display server, use `xvfb-run`.

`imgui.get_version()` reports the bundled Dear ImGui version (1.92.9), not the
Ara_imgui package version.

## See also

- [Native backend](native_backend.md) — architecture, `imgui.raw`, headless use
- [Building from source](building.md) — native library, wheels, and tests
- [Core concepts](concepts.md) — the API shared by all widgets
- [Widget overview](widgets/index.md) — the documented widget subset
