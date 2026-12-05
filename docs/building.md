# Building from source

A wheel installation does not compile anything. Building the native library is
only needed for development, for a platform without a prebuilt wheel, or when
changing the native layer.

The full build configuration, ABI probe, and troubleshooting notes live in
[`docs/BUILD_SETUP.md`](https://github.com/HanamileH/Ara_imgui/blob/main/docs/BUILD_SETUP.md)
in the repository. This page covers the normal workflow and release checks.

## Prerequisites

| Component | Requirement |
| --- | --- |
| Python | 3.10 – 3.14 |
| CMake | 3.24 or newer |
| Windows | Visual Studio 2022/2026 (Desktop C++) or MinGW-w64 |
| macOS | Xcode command line tools |
| Linux | GCC/Clang with C++17 |

On Windows, CMake does not have to be in `PATH`: the build script also looks for
the copy bundled with Visual Studio (`vswhere` is used to find the
installation). Set the `CMAKE` environment variable to override the search.

The first build needs network access to download the pinned vendored sources.

## Quick start

From the repository root:

```bash
python tools/fetch_vendor.py        # download imgui, cimgui and GLFW into vendor/
python tools/build_native.py        # build src/ara_imgui/_native/ara_imgui.*
python -m pip install -e ".[dev]"   # editable install plus build helpers
```

The generated Python files in `src/ara_imgui/_generated/` are committed.
`tools/generate_bindings.py` is only needed after changing the pinned cimgui
version:

```bash
python tools/generate_bindings.py          # regenerate the bindings
python tools/generate_bindings.py --check  # verify the committed files are current
```

`vendor/` is not committed. The fetch script reads `vendor/VERSIONS.json`,
downloads the exact archives, verifies their SHA-256, and extracts them. The
`VERSIONS.json` pin file is the only tracked file under `vendor/`.

Useful build options:

```bash
python tools/fetch_vendor.py --check           # verify vendor/ without network
python tools/fetch_vendor.py --force           # re-download and replace
python tools/build_native.py --clean           # wipe build/native first
python tools/build_native.py --config Debug    # Debug build
python tools/build_native.py --verbose         # full compiler output
```

Manual equivalent:

```bash
cmake -S native -B build/native -DCMAKE_BUILD_TYPE=Release
cmake --build build/native --config Release --parallel
```

The build script:

1. checks that `vendor/` was fetched;
2. finds CMake (`CMAKE`, `PATH`, or the Visual Studio bundle);
3. configures `native/` into `build/native/`;
4. builds the `Release` configuration;
5. writes the library directly to `src/ara_imgui/_native/`.

## Building and checking the wheel

The wheel is platform-specific but Python-version-independent. Install the
`build` helper through the `dev` extra, then run the packaging script:

```bash
python -m pip install -e ".[dev]"
python tools/build_wheel.py          # writes and validates dist/*.whl
```

`tools/build_wheel.py` refuses to build unless the native library exists and its
architecture matches the target tag. It runs the PEP 517 build and inspects the
result: the wheel must contain `ara_imgui/_native/ara_imgui.*`, the license
texts, no runtime `Requires-Dist`, and must stay under the 5 MiB release limit.
`setup.py` supplies the custom `bdist_wheel` command that replaces
`py3-none-any` with the real platform tag and marks the wheel as non-pure.

Validate an already built artifact:

```bash
python tools/build_wheel.py --check dist/ara_imgui-3.0.0-py3-none-win_amd64.whl
```

Platform notes:

- **Windows:** the tag is inferred from the host architecture
  (`win_amd64`; `win_arm64` is not part of v1).
- **macOS:** the release target is `--platform macosx_11_0_universal2`; the
  dylib must contain both `x86_64` and `arm64` slices
  (`CMAKE_OSX_ARCHITECTURES="arm64;x86_64"`).
- **Linux:** build inside a `manylinux_2_17` container, or pass
  `--platform manylinux_2_17_x86_64` explicitly. A plain `linux_*` wheel is not
  accepted by PyPI. The release build uses `GLFW_BUILD_WAYLAND=OFF` and links
  `libstdc++`/`libgcc` statically, so the wheel only needs the system X11/GL
  libraries.

Only wheels are published for v1. The sdist has no native build hook and is not
a supported installation path.

## Verifying a wheel

Run the same clean-install gate as CI:

```bash
python tools/check_wheel_install.py dist/ara_imgui-3.0.0-py3-none-win_amd64.whl
python tools/check_wheel_install.py dist/*.whl --windowed   # also opens a hidden window
```

The checker creates a temporary venv, installs the wheel with
`--no-index --no-deps`, imports it from outside the repository, and verifies
that the native library loads, `imgui_bundle` is absent, and the metadata has no
runtime dependencies. On Linux, run the windowed form under `xvfb-run`.

## Tests

```bash
python -m pytest -q
```

The test suite covers the public contract, a headless native context, raw
containers and widgets, themes, the windowed runner, the ABI layout, and the
generated bindings.

Useful test environment variables:

| Variable | Effect |
| --- | --- |
| `ARA_IMGUI_REQUIRE_NATIVE=1` | Fail instead of skip when the native library is missing. |
| `ARA_IMGUI_REQUIRE_WINDOW=1` | Require a real OpenGL display for windowed tests. |
| `ARA_IMGUI_NATIVE_LIBRARY` | Use a native library built outside the package. |

On Linux, run the windowed tests under `xvfb-run`.

The ABI test runs `build/native/**/ara_abi_probe` and compares `sizeof`,
`alignof`, and `offsetof` for public ImGui structs with the generated ctypes
classes. Set `ARA_ABI_PROBE` to use a probe from another directory.

## Release automation

[`.github/workflows/release.yml`](https://github.com/HanamileH/Ara_imgui/blob/main/.github/workflows/release.yml)
builds and verifies the supported wheels:

| Job | Runner | Output |
| --- | --- | --- |
| Windows x86_64 | `windows-latest` | `py3-none-win_amd64` |
| macOS universal2 | `macos-15` (arm64) | `py3-none-macosx_11_0_universal2` |
| Linux x86_64 | `ubuntu-latest` + `manylinux2014_x86_64` | `py3-none-manylinux_2_17_x86_64` |
| Linux aarch64 | `ubuntu-24.04-arm` + `manylinux2014_aarch64` | `py3-none-manylinux_2_17_aarch64` |

Pushing a tag matching `v*` publishes the wheels to PyPI. A pull request to
`main` or a manual dispatch builds and tests the wheels without publishing.
Publishing uses PyPI trusted publishing, so no API token is stored in the
repository.

## Vendored sources

| Source | Version | Commit / tag | License |
| --- | --- | --- | --- |
| `vendor/imgui` | 1.92.9 docking | `b334d19b667958ed970000073644d911fae17e57` | MIT |
| `vendor/cimgui` | 1.92.9 (`1.92.9dock`) | `cd61f1ae57a27b00c79af6ab0c12caf76fae212d` | MIT |
| `vendor/glfw` | 3.4 | `7b6aead9fb88b3623e3b3725ebb42670cbe4c579` | Zlib |

Do not edit files under `vendor/`. To upgrade, bump `vendor/VERSIONS.json`
(version, commit, archive URL, and SHA-256), re-fetch with `--force`, rebuild,
and rerun the ABI and differential tests.

See [`docs/BUILD_SETUP.md`](https://github.com/HanamileH/Ara_imgui/blob/main/docs/BUILD_SETUP.md)
for the CMake configuration, generated ctypes layer, ABI probe, and
troubleshooting.
