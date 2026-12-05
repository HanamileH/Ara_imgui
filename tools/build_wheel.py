#!/usr/bin/env python3
"""Build and verify the platform-tagged Ara_imgui wheel.

The runtime has no CPython extension modules, so the wheel must not be tagged
``py3-none-any``. This script selects the target platform, checks that the
native library matches it, builds the wheel through PEP 517 (the tagging is
done by ``setup.py``), and then inspects the archive before it can be uploaded.

Examples::

    python tools/build_wheel.py                   # current platform
    python tools/build_wheel.py --check dist/*.whl
    python tools/build_wheel.py --platform manylinux_2_17_x86_64
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
NATIVE_DIR = ROOT / "src" / "ara_imgui" / "_native"
MAX_WHEEL_SIZE = 5 * 1024 * 1024

_WINDOWS_ARCH = {
    "amd64": "win_amd64",
    "x86_64": "win_amd64",
    "arm64": "win_arm64",
}
_PE_MACHINE = {0x8664: "x86_64", 0xAA64: "arm64"}
_ELF_MACHINE = {0x3E: "x86_64", 0xB7: "arm64"}
_REQUIRED_LICENSES = {
    "Ara_imgui_LICENSE.txt",
    "DearImGui_LICENSE.txt",
    "GLFW_LICENSE.md",
    "cimgui_LICENSE.txt",
}


class WheelError(RuntimeError):
    """A wheel or its native payload does not meet the release contract."""


def _copy_build_sources(destination: Path, platform_tag: str) -> None:
    """Copy the files needed by the wheel build into a clean directory.

    Building in a temporary copy keeps stale ``egg-info`` and build output out
    of the repository, and mirrors what a release build sees on a clean
    checkout. Native libraries left by an earlier build for another platform
    are dropped: a wheel must contain exactly one ``ara_imgui`` library.
    """
    for name in ("pyproject.toml", "README.md", "setup.py"):
        shutil.copy2(ROOT / name, destination / name)
    for name in ("LICENSES", "src"):
        shutil.copytree(
            ROOT / name,
            destination / name,
            ignore=shutil.ignore_patterns(
                "__pycache__",
                "*.pyc",
                "*.pyo",
                "Ara_imgui.egg-info",
            ),
        )

    _remove_foreign_native_libraries(
        destination / "src" / "ara_imgui" / "_native",
        platform_tag,
    )


def _remove_foreign_native_libraries(native_dir: Path, platform_tag: str) -> None:
    """Delete native libraries that do not belong to ``platform_tag``."""
    expected = native_library_name(platform_tag)
    for path in native_dir.iterdir():
        if path.suffix in {".dll", ".so", ".dylib"} and path.name != expected:
            path.unlink()


def native_library_name(platform_tag: str) -> str:
    """Return the shared-library file name for a wheel platform tag."""
    if platform_tag.startswith("win"):
        return "ara_imgui.dll"
    if platform_tag.startswith("macosx"):
        return "ara_imgui.dylib"
    return "ara_imgui.so"


def native_library_path(platform_tag: str) -> Path:
    """Return the expected native library path for a wheel platform tag."""
    return NATIVE_DIR / native_library_name(platform_tag)


def detect_platform() -> str:
    """Return the wheel platform tag for the current host.

    Linux builds are only accepted from a manylinux environment (or with an
    explicit ``--platform``): a locally built ``linux_*`` wheel must never be
    uploaded to PyPI.
    """
    machine = platform.machine().lower()
    if sys.platform == "win32":
        try:
            return _WINDOWS_ARCH[machine]
        except KeyError:
            raise WheelError(
                f"unsupported Windows architecture: {machine!r}"
            ) from None

    if sys.platform == "darwin":
        # The release artifact is universal2; verify_native_library() checks
        # that the dylib really contains both slices.
        return "macosx_11_0_universal2"

    if sys.platform.startswith("linux"):
        auditwheel_platform = os.environ.get("AUDITWHEEL_PLAT")
        if auditwheel_platform:
            return auditwheel_platform
        raise WheelError(
            "Linux wheels must be built in a manylinux_2_17 container or the "
            "platform must be supplied explicitly with --platform "
            "(for example --platform manylinux_2_17_x86_64)."
        )

    raise WheelError(f"unsupported platform: {sys.platform!r}")


def expected_architecture(platform_tag: str) -> str | None:
    """Return the machine architecture encoded in a wheel platform tag."""
    if platform_tag.endswith("universal2"):
        return "universal2"
    if platform_tag.endswith(("arm64", "aarch64")):
        return "arm64"
    if platform_tag.endswith(("amd64", "x86_64")):
        return "x86_64"
    return None


def _pe_machine(path: Path) -> str:
    with path.open("rb") as file:
        if file.read(2) != b"MZ":
            raise WheelError(f"{path.name} is not a PE file")
        file.seek(0x3C)
        offset = int.from_bytes(file.read(4), "little")
        file.seek(offset)
        if file.read(4) != b"PE\0\0":
            raise WheelError(f"{path.name} has no PE signature")
        machine = int.from_bytes(file.read(2), "little")
    try:
        return _PE_MACHINE[machine]
    except KeyError:
        raise WheelError(
            f"{path.name} has an unsupported PE machine: 0x{machine:04x}"
        ) from None


def _elf_machine(path: Path) -> str:
    with path.open("rb") as file:
        ident = file.read(16)
        if ident[:4] != b"\x7fELF":
            raise WheelError(f"{path.name} is not an ELF file")
        byte_order = "little" if ident[5] == 1 else "big"
        file.seek(18)
        machine = int.from_bytes(file.read(2), byte_order)
    try:
        return _ELF_MACHINE[machine]
    except KeyError:
        raise WheelError(
            f"{path.name} has an unsupported ELF machine: 0x{machine:04x}"
        ) from None


def _macho_arches(path: Path) -> set[str]:
    try:
        result = subprocess.run(
            ["lipo", "-archs", str(path)],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise WheelError(
            f"cannot inspect {path.name} with lipo: {error}"
        ) from error
    return set(result.stdout.split())


def _library_arches(path: Path) -> set[str]:
    name = path.name
    if name.endswith(".dll"):
        return {_pe_machine(path)}
    if name.endswith(".so"):
        return {_elf_machine(path)}
    if name.endswith(".dylib"):
        return _macho_arches(path)
    raise WheelError(f"unknown native library type: {name}")


def verify_native_library(path: Path, platform_tag: str) -> None:
    """Check that the native library exists and matches the wheel tag."""
    expected_name = native_library_name(platform_tag)
    if path.name != expected_name:
        raise WheelError(
            f"expected {expected_name} for {platform_tag}, found {path.name}"
        )
    if not path.is_file() or path.stat().st_size == 0:
        raise WheelError(
            f"native library is missing: {path}\n"
            "Build it with 'python tools/build_native.py' before packaging."
        )

    architecture = expected_architecture(platform_tag)
    if architecture is None:
        return

    available = _library_arches(path)
    if architecture == "universal2":
        missing = {"x86_64", "arm64"} - available
        if missing:
            raise WheelError(
                f"{path.name} is not universal2; missing: "
                + ", ".join(sorted(missing))
                + ". Rebuild with "
                "CMAKE_OSX_ARCHITECTURES='arm64;x86_64'."
            )
        return

    if architecture not in available:
        raise WheelError(
            f"{path.name} was built for {', '.join(sorted(available))}, "
            f"but the wheel tag {platform_tag} requires {architecture}."
        )


def _wheel_headers(text: str, name: str) -> list[str]:
    prefix = f"{name}:"
    return [
        line.split(":", 1)[1].strip()
        for line in text.splitlines()
        if line.startswith(prefix)
    ]


def inspect_wheel(path: Path, platform_tag: str | None = None) -> dict[str, Any]:
    """Validate a built wheel and return a short summary of its payload."""
    if not path.is_file():
        raise WheelError(f"wheel not found: {path}")

    size = path.stat().st_size
    if size > MAX_WHEEL_SIZE:
        raise WheelError(
            f"{path.name} is {size} bytes, above the 5 MiB release limit"
        )

    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        wheel_files = [name for name in names if name.endswith(".dist-info/WHEEL")]
        if not wheel_files:
            raise WheelError(f"{path.name} has no .dist-info/WHEEL")
        dist_info = wheel_files[0].split("/")[0]
        wheel_text = archive.read(f"{dist_info}/WHEEL").decode("utf-8")
        metadata_text = ""
        metadata_name = f"{dist_info}/METADATA"
        if metadata_name in names:
            metadata_text = archive.read(metadata_name).decode("utf-8")

    tags = _wheel_headers(wheel_text, "Tag")
    if not tags:
        raise WheelError(f"{path.name} has no Tag header")

    tag = platform_tag
    if tag is None:
        universal_tags = [item for item in tags if item.startswith("py3-none-")]
        if len(universal_tags) != 1:
            raise WheelError(
                f"{path.name} has unexpected tags: {', '.join(tags)}"
            )
        tag = universal_tags[0].split("-", 2)[2]

    expected_tag = f"py3-none-{tag}"
    if expected_tag not in tags:
        raise WheelError(
            f"{path.name} is tagged {', '.join(tags)}; expected {expected_tag}"
        )
    if "Root-Is-Purelib: false" not in wheel_text.splitlines():
        raise WheelError(f"{path.name} is still marked as a pure-Python wheel")
    if not path.name.endswith(f"-{expected_tag}.whl"):
        raise WheelError(
            f"{path.name} does not carry the {expected_tag} filename tag"
        )

    native_entry = f"ara_imgui/_native/{native_library_name(tag)}"
    native_entries = [name for name in names if name.startswith("ara_imgui/_native/")]
    if native_entries != [native_entry]:
        raise WheelError(
            f"{path.name} must contain exactly {native_entry}; "
            f"found: {', '.join(native_entries) or 'nothing'}"
        )

    license_entries = [
        name for name in names if "/licenses/" in name
    ]
    license_names = {Path(name).name for name in license_entries}
    missing_licenses = _REQUIRED_LICENSES - license_names
    if missing_licenses:
        raise WheelError(
            f"{path.name} is missing license files: "
            + ", ".join(sorted(missing_licenses))
        )

    for line in metadata_text.splitlines():
        if line.startswith("Requires-Dist:") and "extra ==" not in line:
            raise WheelError(
                f"{path.name} has a runtime dependency: {line}"
            )

    forbidden = (".pdb", ".lib", ".exp")
    for name in names:
        if name.endswith(forbidden) or "__pycache__" in name:
            raise WheelError(f"{path.name} contains a build artifact: {name}")

    return {
        "path": str(path),
        "size": size,
        "platform": tag,
        "tags": tags,
        "native": native_entry,
        "licenses": sorted(license_names),
    }


def build_wheel(
    platform_tag: str,
    out_dir: Path,
    *,
    no_isolation: bool,
    verbose: bool,
) -> tuple[Path, dict[str, Any]]:
    """Build the wheel for ``platform_tag`` and verify its contents."""
    verify_native_library(native_library_path(platform_tag), platform_tag)
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if importlib.util.find_spec("build") is None:
        raise WheelError(
            "the 'build' package is not installed; run "
            "'python -m pip install build' or use 'pip install -e .[dev]'"
        )

    command = [
        sys.executable,
        "-m",
        "build",
        "--wheel",
        "--outdir",
        str(out_dir),
    ]
    if no_isolation:
        command.append("--no-isolation")
    if verbose:
        print("+ " + " ".join(command))

    environment = os.environ.copy()
    environment["ARA_IMGUI_WHEEL_PLATFORM"] = platform_tag
    with tempfile.TemporaryDirectory(prefix=".wheel-build-", dir=ROOT) as temp:
        source = Path(temp)
        _copy_build_sources(source, platform_tag)
        subprocess.run(command, cwd=source, env=environment, check=True)

    wheels = sorted(
        out_dir.glob(f"*-py3-none-{platform_tag}.whl"),
        key=lambda item: item.stat().st_mtime,
    )
    if not wheels:
        raise WheelError(
            f"build finished but no *-py3-none-{platform_tag}.whl was produced"
        )
    wheel = wheels[-1]
    return wheel, inspect_wheel(wheel, platform_tag)


def _format_size(size: int) -> str:
    return f"{size / (1024 * 1024):.2f} MiB"


def _print_summary(wheel: Path, info: dict[str, Any]) -> None:
    print(f"Built {wheel} ({_format_size(info['size'])})")
    print(f"  platform: {info['platform']}")
    print(f"  native:   {info['native']}")
    print(f"  licenses: {len(info['licenses'])}")


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--platform",
        help=(
            "wheel platform tag, e.g. win_amd64, "
            "macosx_11_0_universal2, manylinux_2_17_x86_64"
        ),
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "dist",
        help="wheel output directory (default: dist/)",
    )
    parser.add_argument(
        "--check",
        type=Path,
        metavar="WHEEL",
        help="inspect an existing wheel instead of building one",
    )
    parser.add_argument(
        "--no-isolation",
        action="store_true",
        help="pass --no-isolation to python -m build",
    )
    parser.add_argument("--verbose", action="store_true", help="show the build command")
    args = parser.parse_args(argv)

    try:
        if args.check is not None:
            info = inspect_wheel(args.check, args.platform)
            _print_summary(args.check, info)
            return 0

        platform_tag = args.platform or detect_platform()
        wheel, info = build_wheel(
            platform_tag,
            args.out_dir,
            no_isolation=args.no_isolation,
            verbose=args.verbose,
        )
        _print_summary(wheel, info)
        return 0
    except WheelError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
