#!/usr/bin/env python3
"""Build the native ``ara_imgui`` library.

The script only uses the standard library. It locates CMake (PATH, the
``CMAKE`` environment variable, or the copy bundled with Visual Studio on
Windows), configures ``native/`` and builds the shared library directly into
``src/ara_imgui/_native`` so the package can be imported without installing.

Examples::

    python tools/build_native.py
    python tools/build_native.py --clean
    python tools/build_native.py --config Debug --verbose
    python tools/build_native.py --osx-architectures "x86_64;arm64"
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE_DIR = ROOT / "native"
DEFAULT_BUILD_DIR = ROOT / "build" / "native"

_LIBRARY_NAMES = {
    "win32": "ara_imgui.dll",
    "darwin": "ara_imgui.dylib",
}


def library_file() -> Path:
    name = _LIBRARY_NAMES.get(sys.platform, "ara_imgui.so")
    return ROOT / "src" / "ara_imgui" / "_native" / name


def _existing(candidates: Iterable[str | None]) -> Path | None:
    for candidate in candidates:
        if not candidate:
            continue
        path = Path(candidate)
        if path.is_file():
            return path
    return None


def _vswhere_paths() -> list[Path]:
    """Return CMake executables bundled with Visual Studio installations."""
    if sys.platform != "win32":
        return []

    vswhere = (
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
        / "Microsoft Visual Studio"
        / "Installer"
        / "vswhere.exe"
    )
    if not vswhere.is_file():
        return []

    try:
        result = subprocess.run(
            [
                str(vswhere),
                "-latest",
                "-products",
                "*",
                "-property",
                "installationPath",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return []

    installations = [
        Path(line.strip()) for line in result.stdout.splitlines() if line.strip()
    ]

    paths: list[Path] = []
    for installation in installations:
        bundled = (
            installation
            / "Common7"
            / "IDE"
            / "CommonExtensions"
            / "Microsoft"
            / "CMake"
            / "CMake"
            / "bin"
            / "cmake.exe"
        )
        if bundled.is_file():
            paths.append(bundled)
    return paths


def find_cmake() -> Path:
    """Find a CMake executable or explain how to install one."""
    candidates = [
        os.environ.get("CMAKE"),
        shutil.which("cmake"),
    ]
    if sys.platform == "win32":
        candidates.extend(str(path) for path in _vswhere_paths())
        candidates.extend(
            [
                r"C:\Program Files\CMake\bin\cmake.exe",
                r"C:\Program Files (x86)\CMake\bin\cmake.exe",
            ]
        )

    cmake = _existing(candidates)
    if cmake is None:
        raise SystemExit(
            "CMake was not found.\n"
            "Install CMake >= 3.24 or the 'C++ CMake tools' component of "
            "Visual Studio, then re-run this script. Alternatively set the "
            "CMAKE environment variable to the cmake executable."
        )
    return cmake


def _run(command: list[str], verbose: bool) -> None:
    print("+ " + " ".join(command))
    if verbose:
        subprocess.run(command, check=True)
        return

    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        if result.stdout:
            print(result.stdout, file=sys.stderr)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        raise SystemExit(
            f"Command failed with exit code {result.returncode}: " + " ".join(command)
        )


def _require_vendor() -> None:
    missing = [
        path
        for path in (
            ROOT / "vendor" / "imgui" / "imgui.h",
            ROOT / "vendor" / "cimgui" / "cimgui.cpp",
            ROOT / "vendor" / "glfw" / "CMakeLists.txt",
        )
        if not path.is_file()
    ]
    if missing:
        raise SystemExit(
            "Vendored native sources are missing:\n  "
            + "\n  ".join(str(path) for path in missing)
            + "\nRun 'python tools/fetch_vendor.py' first."
        )


def platform_cmake_args(
    *,
    osx_architectures: str | None,
    osx_deployment_target: str | None,
    host_platform: str = sys.platform,
) -> list[str]:
    """Return the CMake cache arguments needed by the platform build.

    ``CMAKE_OSX_ARCHITECTURES`` is how the macOS release wheel gets both
    slices; the deployment target is pinned to the same macOS version that the
    wheel tag advertises. Both options are macOS-only so a typo in a Windows or
    Linux build fails loudly instead of being silently ignored by CMake.
    """
    options: list[str] = []
    if osx_architectures:
        if host_platform != "darwin":
            raise SystemExit(
                "--osx-architectures is only supported when building on macOS"
            )
        options.append(f"-DCMAKE_OSX_ARCHITECTURES={osx_architectures}")
    if osx_deployment_target:
        if host_platform != "darwin":
            raise SystemExit(
                "--osx-deployment-target is only supported when building on macOS"
            )
        options.append(f"-DCMAKE_OSX_DEPLOYMENT_TARGET={osx_deployment_target}")
    return options


def build(
    build_dir: Path,
    config: str,
    clean: bool,
    verbose: bool,
    extra_cmake_args: list[str] | None = None,
) -> Path:
    _require_vendor()
    cmake = find_cmake()
    build_dir = build_dir.resolve()

    if clean and build_dir.exists():
        print(f"Removing {build_dir}")
        shutil.rmtree(build_dir)

    configure = [
        str(cmake),
        "-S",
        str(NATIVE_DIR),
        "-B",
        str(build_dir),
        f"-DCMAKE_BUILD_TYPE={config}",
        *(extra_cmake_args or []),
    ]
    _run(configure, verbose)

    _run(
        [
            str(cmake),
            "--build",
            str(build_dir),
            "--config",
            config,
            "--parallel",
        ],
        verbose,
    )

    output = library_file()
    if not output.is_file():
        raise SystemExit(
            f"Build finished but {output} was not produced.\n"
            "Check the CMake output above."
        )
    return output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--build-dir",
        type=Path,
        default=DEFAULT_BUILD_DIR,
        help=f"CMake build directory (default: {DEFAULT_BUILD_DIR})",
    )
    parser.add_argument(
        "--config",
        default="Release",
        help="CMake configuration (default: Release)",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Remove the build directory before configuring",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show full CMake output",
    )
    parser.add_argument(
        "--osx-architectures",
        metavar="ARCHS",
        help=(
            "macOS only: CMAKE_OSX_ARCHITECTURES, e.g. 'x86_64;arm64' for "
            "the universal2 release build"
        ),
    )
    parser.add_argument(
        "--osx-deployment-target",
        metavar="VERSION",
        help="macOS only: CMAKE_OSX_DEPLOYMENT_TARGET (the release uses 11.0)",
    )
    args = parser.parse_args(argv)

    extra_cmake_args = platform_cmake_args(
        osx_architectures=args.osx_architectures,
        osx_deployment_target=args.osx_deployment_target,
    )
    output = build(
        args.build_dir,
        args.config,
        args.clean,
        args.verbose,
        extra_cmake_args,
    )
    print(f"Built {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
