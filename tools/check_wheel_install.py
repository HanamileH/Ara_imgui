#!/usr/bin/env python3
"""Install a built wheel into a clean virtual environment and smoke-test it.

This is the release gate from ``AGENTS.md`` that cannot be checked by reading
the archive: a wheel may contain the native library and still fail to load on a
machine without the build tree or ``imgui_bundle``. The script creates a fresh
venv, installs the wheel with ``--no-index --no-deps`` (so a missing runtime
dependency or an accidental network fetch fails), and runs the checks from a
directory outside the repository.

Examples::

    python tools/check_wheel_install.py dist/*.whl
    python tools/check_wheel_install.py dist/*.whl --windowed
    xvfb-run -a python tools/check_wheel_install.py dist/*.whl --windowed
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

_IMPORT_CHECK = r"""
import importlib.metadata
import importlib.util
import pathlib
import sys

import ara_imgui
from ara_imgui import _binding, imgui

package = pathlib.Path(ara_imgui.__file__).resolve()
prefix = pathlib.Path(sys.prefix).resolve()
assert package.is_relative_to(prefix), (package, prefix)
assert _binding.is_available(), "the native library is not loadable"
assert importlib.util.find_spec("imgui_bundle") is None
version = imgui.get_version()
assert version.startswith("1.92."), version
requirements = importlib.metadata.requires("Ara_imgui") or []
runtime = [item for item in requirements if "extra ==" not in item]
assert not runtime, runtime
print(
    f"ara_imgui {importlib.metadata.version('Ara_imgui')} "
    f"(ImGui {version}) from {package.parent}"
)
"""

_WINDOW_CHECK = r"""
from ara_imgui import _runner

_runner.run(
    title="wheel smoke test",
    width=64,
    height=64,
    visible=False,
    max_frames=1,
)
print("windowed runner: ok")
"""


class WheelInstallError(RuntimeError):
    """The wheel cannot be installed or does not work in a clean environment."""


def venv_python(directory: Path) -> Path:
    """Return the interpreter path inside a virtual environment."""
    if os.name == "nt":
        return directory / "Scripts" / "python.exe"
    return directory / "bin" / "python"


def _run(
    command: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    verbose: bool,
    echo: bool = False,
) -> None:
    display = " ".join(command).splitlines()[0]
    print("+ " + display)
    result = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        check=False,
        capture_output=not verbose,
        text=True,
    )
    if result.returncode != 0:
        if not verbose:
            if result.stdout:
                print(result.stdout, file=sys.stderr)
            if result.stderr:
                print(result.stderr, file=sys.stderr)
        raise WheelInstallError(
            f"command failed with exit code {result.returncode}: {display}"
        )
    if not verbose and echo and result.stdout:
        print(result.stdout, end="")


def _clean_environment() -> dict[str, str]:
    """Return an environment that cannot pick up the repository checkout."""
    environment = os.environ.copy()
    for name in (
        "PYTHONPATH",
        "PYTHONHOME",
        "ARA_IMGUI_NATIVE_LIBRARY",
        "ARA_IMGUI_REQUIRE_NATIVE",
        "ARA_IMGUI_REQUIRE_WINDOW",
    ):
        environment.pop(name, None)
    return environment


def check_wheel(wheel: Path, *, windowed: bool, verbose: bool) -> None:
    """Install ``wheel`` into a fresh venv and run the smoke checks."""
    wheel = wheel.resolve()
    if not wheel.is_file():
        raise WheelInstallError(f"wheel not found: {wheel}")

    environment = _clean_environment()
    with tempfile.TemporaryDirectory(prefix="ara-wheel-install-") as temp:
        work = Path(temp)
        environment_dir = work / "venv"
        print(f"Creating {environment_dir}")
        venv.EnvBuilder(with_pip=True, clear=True).create(environment_dir)
        python = venv_python(environment_dir)

        _run(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--no-index",
                "--no-deps",
                "--disable-pip-version-check",
                str(wheel),
            ],
            cwd=work,
            env=environment,
            verbose=verbose,
        )

        _run(
            [str(python), "-I", "-c", _IMPORT_CHECK],
            cwd=work,
            env=environment,
            verbose=verbose,
            echo=True,
        )
        if windowed:
            _run(
                [str(python), "-I", "-c", _WINDOW_CHECK],
                cwd=work,
                env=environment,
                verbose=verbose,
                echo=True,
            )

    print(f"{wheel.name}: clean install and smoke checks passed")


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path, help="wheel file to install")
    parser.add_argument(
        "--windowed",
        action="store_true",
        help="also create a hidden GLFW/OpenGL window (needs a display or xvfb)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="show pip and smoke-test output",
    )
    args = parser.parse_args(argv)

    try:
        check_wheel(args.wheel, windowed=args.windowed, verbose=args.verbose)
        return 0
    except (WheelInstallError, OSError, subprocess.SubprocessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
