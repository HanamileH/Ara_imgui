"""Setuptools build hook for the platform-specific Ara_imgui wheel.

The package has no CPython extension modules: Python talks to a plain C-ABI
shared library through ``ctypes``. Setuptools would therefore tag the wheel as
``py3-none-any``, which is wrong (the library is platform-specific) and would
let pip install a Windows build on Linux. This hook keeps the Python/ABI tags
universal but replaces the platform tag, and marks the wheel as non-pure so
pip installs it into ``platlib``.

The platform tag is selected by ``tools/build_wheel.py`` through
``ARA_IMGUI_WHEEL_PLATFORM``; ``bdist_wheel --plat-name`` is honoured too.
"""

from __future__ import annotations

import os

from setuptools import Distribution, setup
from setuptools.command.bdist_wheel import bdist_wheel


class BinaryDistribution(Distribution):
    """Treat the package as non-pure even though it has no ext_modules.

    The shared library is loaded through ``ctypes``, so setuptools would
    otherwise install the package into ``purelib`` and place the wheel payload
    under ``.data/purelib``. Reporting an extension module is the setuptools
    mechanism that selects ``platlib`` while keeping the top-level
    ``ara_imgui/`` layout.
    """

    def has_ext_modules(self) -> bool:
        """Return True so setuptools installs into platlib."""
        return True


class PlatformWheel(bdist_wheel):
    """Build a ``py3-none-<platform>`` wheel around the native library."""

    def finalize_options(self) -> None:
        """Mark the wheel as platform-specific before the tag is computed."""
        super().finalize_options()
        self.root_is_pure = False

    def get_tag(self) -> tuple[str, str, str]:
        """Return the universal Python tag and the real platform tag."""
        _, _, default_platform = super().get_tag()
        platform = (
            os.environ.get("ARA_IMGUI_WHEEL_PLATFORM")
            or getattr(self, "plat_name", None)
            or default_platform
        )
        # bdist_wheel/get_platform() can return hyphenated and dotted tags
        # (``win-amd64``, ``macosx-11.0-arm64``); wheel filenames require
        # underscores.
        normalized = platform.replace("-", "_").replace(".", "_")
        return "py3", "none", normalized


setup(distclass=BinaryDistribution, cmdclass={"bdist_wheel": PlatformWheel})
