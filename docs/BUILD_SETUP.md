# Native build setup

This document describes how to build `src/ara_imgui/_native/ara_imgui.{dll,so,dylib}`.
Python never compiles anything during `pip install`; the wheel ships a
pre-built library, and this CMake step is only needed for development.

## Status

The migration to a self-contained ctypes backend is in progress. The current
native library contains:

* Dear ImGui 1.92.9 (docking) core;
* the generated cimgui 1.92.9 C API;
* the Ara_imgui C shim: context lifecycle, error channel and a headless
  frame/render entry point (`native/shim.cpp`).

The generated ctypes layer (`src/ara_imgui/_generated/`) now describes every
cimgui enum, every ABI struct that ctypes can represent, and the exported C
function table (`functions.py`). `_binding.py` applies every table signature to
the loaded library before the first call; `native/abi_probe.cpp` reports the C++
layout that the Python tests compare against.

The headless part of the runtime already uses the new backend: `_raw.py`
provides the context lifecycle, `ImGuiIO`/viewport/draw-data struct views, the
frame/render entry points, the base window/widget layer (`begin`, `end`,
`text`, `button`, `checkbox`, `separator`, layout helpers), the input widgets
(`input_text*`, `input_int*`, `input_float*`, `input_double`) with UTF-8
buffers and a resize-aware callback trampoline, the slider/drag families
(`slider_int*`, `slider_float*`, `slider_angle`, `v_slider_*`, `drag_int*`,
`drag_float*`, range variants), colors and selection (`color_edit*`,
`color_picker*`, `combo`, `list_box`, `radio_button`, `selectable`,
`menu_item`), trees and collapsing headers, and the child/menu/popup/tab/table
containers with the legacy columns API. `_imgui.py` no longer imports
`imgui_bundle`. The public `ara_imgui.imgui` module still runs the legacy
binding until it and `App` are switched to the native backend in the next
slices.

GLFW 3.4 and the OpenGL3 backend are now linked into the native library. The
shim exports `ara_run()`, which owns the window, the OpenGL context and the
Dear ImGui context; `_runner.py` drives it from Python and propagates callback
exceptions safely across the C boundary. Docking is enabled and multi-viewport
is explicitly disabled. `App` does not use the runner yet: switching it over is
the next slice, together with the public `imgui` module and the themes.

## Prerequisites

| Component | Requirement |
| --- | --- |
| Python | 3.10–3.14 |
| CMake | >= 3.24 |
| Windows | Visual Studio 2022/2026 (Desktop C++) or MinGW-w64 |
| macOS | Xcode command line tools |
| Linux | GCC/Clang with C++17 |

On Windows CMake does not have to be in `PATH`: the build script also looks
for the copy bundled with Visual Studio (`vswhere` is used to find the
installation). Set the `CMAKE` environment variable to override the search.

## Quick start

```bash
python tools/fetch_vendor.py        # download imgui + cimgui into vendor/
python tools/generate_bindings.py   # regenerate src/ara_imgui/_generated/
python tools/build_native.py        # compile into src/ara_imgui/_native/
```

The generated Python files are committed, so `generate_bindings.py` is only
needed after changing the pinned cimgui version. The script reads cimgui's
`structs_and_enums.json`, `definitions.json` and the
`CIMGUI_DEFINE_ENUMS_AND_STRUCTS` section of `cimgui.h`; `--check` fails when
the committed files are stale.

`vendor/` is not committed. The fetch script reads `vendor/VERSIONS.json`,
downloads the exact archives (network access is needed the first time),
verifies their SHA-256 and extracts them. `vendor/VERSIONS.json` itself is the
only tracked file under `vendor/`.

The build script:

1. checks that `vendor/` was fetched;
2. finds CMake (`CMAKE`, `PATH`, Visual Studio bundle);
3. configures `native/` into `build/native/`;
4. builds the `Release` configuration;
5. writes the library directly to `src/ara_imgui/_native/`.

Useful options:

```bash
python tools/fetch_vendor.py --check           # verify vendor/ without network
python tools/fetch_vendor.py --force           # re-download and replace
python tools/generate_bindings.py --check      # fail if generated files are stale
python tools/build_native.py --clean           # wipe build/native first
python tools/build_native.py --config Debug    # Debug build
python tools/build_native.py --verbose         # full compiler output
```

Manual equivalent:

```bash
cmake -S native -B build/native -DCMAKE_BUILD_TYPE=Release
cmake --build build/native --config Release --parallel
```

## Verifying the build

```bash
python -c "from ara_imgui import _binding; print(_binding.version())"
# 1.92.9

python -m pytest tests/test_native_binding.py tests/test_generated_bindings.py -q
```

The ABI test runs `build/native/**/ara_abi_probe` and compares `sizeof`,
`alignof` and `offsetof` for `ImVec2`, `ImGuiIO`, `ImGuiStyle`, `ImDrawData`,
`ImDrawList`, `ImGuiViewport` and `ImGuiInputTextCallbackData` with the
generated ctypes classes. Set `ARA_ABI_PROBE` to use a probe from another
directory.

Set `ARA_IMGUI_REQUIRE_NATIVE=1` to make the native tests fail instead of
skipping when the library is missing:

```bash
ARA_IMGUI_REQUIRE_NATIVE=1 python -m pytest tests -q
```

`ARA_IMGUI_NATIVE_LIBRARY` overrides the library path, which is handy when
testing a build in a different directory.

## Generated ctypes bindings

`tools/generate_bindings.py` emits four files into
`src/ara_imgui/_generated/`:

* `enums.py` — `enum.IntFlag`/`enum.IntEnum` classes for all cimgui enums,
  using the C member names and pre-computed values;
* `structs.py` — `ctypes.Structure` classes in dependency order, aliases such
  as `ImVec2 = ImVec2_c`, and a `SKIPPED_STRUCTS` map explaining what could not
  be represented;
* `functions.py` — the exported C symbol table (`CFunction`: ctypes return type,
  `argtypes`, argument names, default expressions). Variadic functions, C++
  helpers and the uncompiled FreeType loader are listed in
  `SKIPPED_FUNCTIONS` with a reason;
* `__init__.py` — package marker.

Structs that contain C bitfields or anonymous unions are currently skipped
(ctypes cannot express them, and they are all internal Dear ImGui types such as
`ImGuiWindow` or `ImGuiTable`). They are listed in `SKIPPED_STRUCTS` with the
reason. Public structs embedded by value into a skipped struct are skipped
transitively as well.

The parser applies the same conditional configuration as the native build
(`IMGUI_DISABLE_OBSOLETE_FUNCTIONS`, no `IMGUI_USE_WCHAR32`, no freetype), so
the generated layout matches compiled code. It does not require a C compiler.

`native/abi_probe.cpp` is the independent check: it is compiled against the
real headers and prints the C++ layout as JSON. When you expose a new struct to
Python, add its fields to the probe as well.

## Vendored sources

`vendor/` is generated by `python tools/fetch_vendor.py` from
`vendor/VERSIONS.json` and is listed in `.gitignore`; only the pin file is
tracked. Each archive is checked against the SHA-256 stored in
`VERSIONS.json`, and the extracted tree is checked for the expected version.

| Source | Version | Commit / tag | License |
| --- | --- | --- | --- |
| `vendor/imgui` | 1.92.9 docking | `b334d19b667958ed970000073644d911fae17e57` | MIT |
| `vendor/cimgui` | 1.92.9 (`1.92.9dock`) | `cd61f1ae57a27b00c79af6ab0c12caf76fae212d` | MIT |
| `vendor/glfw` | 3.4 | `7b6aead9fb88b3623e3b3725ebb42670cbe4c579` | Zlib |

ImGui is pinned to the exact commit referenced by cimgui's submodule, so the
generated `cimgui.cpp`/`cimgui.h` match the core sources. Do not edit files
under `vendor/`; bump `VERSIONS.json` (version, commit, archive URL and
SHA-256), re-fetch with `--force`, rebuild and re-run the ABI/differential
tests.

`vendor/cimgui/imgui` is intentionally empty (its git submodule is not part of
the archive). `cimgui.cpp` includes `"./imgui/imgui.h"` and
`"./imgui/misc/freetype/imgui_freetype.h"`; the CMake project adds
`vendor/` itself to the include path, so those includes resolve to
`vendor/imgui/...` without copying or symlinking the ImGui tree.

## Build configuration

* C++17; `IMGUI_USER_CONFIG` points at `native/imconfig.h`.
* `IMGUI_DISABLE_OBSOLETE_FUNCTIONS=1`, matching cimgui's own build.
* `imgui_demo.cpp` is compiled because the generated cimgui API exports
  `igShowDemoWindow`/`igShowStyleEditor` and friends; excluding it breaks the
  link.
* MSVC uses the static CRT (`/MT`), so `ara_imgui.dll` has no
  `vcruntime`/`msvcp` dependencies. MinGW builds must use
  `-static-libstdc++ -static-libgcc` when they are added to the project.
  On Windows the only imports are system DLLs (`KERNEL32`, `USER32`,
  `SHELL32`, `IMM32`).
* Output is `PREFIX ""`, i.e. `ara_imgui.dll` / `ara_imgui.so` /
  `ara_imgui.dylib`, as expected by `_binding.py`.
* Warnings (`/W4 /WX`, `-Wall -Wextra -Werror`) are enforced only for
  `native/shim.cpp`; vendored sources use toolchain defaults.

## Troubleshooting

**CMake not found.** Install CMake >= 3.24, install the "C++ CMake tools for
Windows" component of Visual Studio, or set `CMAKE` to the executable path.

**`native library not found` at import time.** Importing the package is fine
without a library; the error appears on the first native call. Build it with
`python tools/build_native.py`, or point `ARA_IMGUI_NATIVE_LIBRARY` at an
existing library.

**DLL loads but `is_available()` is false.** `_binding.library_path()` prints
the exact expected path. On Windows the file must be `ara_imgui.dll`; on Linux
`ara_imgui.so`; on macOS `ara_imgui.dylib`.
