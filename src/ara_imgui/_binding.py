"""ctypes loader for the native ``ara_imgui`` library.

This module is the only place that knows how the shared library is found and
how its C entry points are declared. It uses :mod:`ctypes` from the standard
library exclusively: importing ``ara_imgui`` must never require a compiled
extension or a third-party pip package.

The library is loaded lazily, on the first call into it, so that tools which
only inspect the Python API keep working on machines where the native part has
not been built yet.
"""

from __future__ import annotations

import ctypes
import os
import sys
from pathlib import Path

__all__ = [
    "NativeError",
    "NativeLibraryNotFound",
    "clear_error",
    "create_context",
    "destroy_context",
    "draw_list_count",
    "is_available",
    "last_error",
    "library_path",
    "new_frame_headless",
    "render",
    "version",
]


#: Environment variable that overrides the library search path. It is meant
#: for development (e.g. pointing at a build directory) and for CI.
LIBRARY_PATH_ENV = "ARA_IMGUI_NATIVE_LIBRARY"

_LIBRARY_FILE_NAMES = {
    "win32": "ara_imgui.dll",
    "darwin": "ara_imgui.dylib",
}
_DEFAULT_LIBRARY_FILE_NAME = "ara_imgui.so"


class NativeError(RuntimeError):
    """A native call failed; the message comes from ``ara_last_error()``."""


class NativeLibraryNotFound(NativeError):
    """The platform library is missing or cannot be loaded."""


def library_path() -> Path:
    """Return the expected location of the native library.

    ``ARA_IMGUI_NATIVE_LIBRARY`` takes precedence; otherwise the library is
    looked up in the ``_native`` directory next to this module, where the CMake
    build places it (and where the wheel ships it).
    """
    override = os.environ.get(LIBRARY_PATH_ENV)
    if override:
        return Path(override).expanduser()

    file_name = _LIBRARY_FILE_NAMES.get(sys.platform, _DEFAULT_LIBRARY_FILE_NAME)
    return Path(__file__).resolve().parent / "_native" / file_name


def is_available() -> bool:
    """Return ``True`` when the native library file exists."""
    return library_path().is_file()


_library: ctypes.CDLL | None = None


def _configure(lib: ctypes.CDLL) -> None:
    lib.ara_version.argtypes = []
    lib.ara_version.restype = ctypes.c_char_p

    lib.ara_last_error.argtypes = []
    lib.ara_last_error.restype = ctypes.c_char_p

    lib.ara_clear_error.argtypes = []
    lib.ara_clear_error.restype = None

    lib.ara_create_context.argtypes = []
    lib.ara_create_context.restype = ctypes.c_void_p

    lib.ara_destroy_context.argtypes = [ctypes.c_void_p]
    lib.ara_destroy_context.restype = None

    lib.ara_new_frame_headless.argtypes = [
        ctypes.c_float,
        ctypes.c_float,
        ctypes.c_float,
    ]
    lib.ara_new_frame_headless.restype = ctypes.c_bool

    lib.ara_render.argtypes = []
    lib.ara_render.restype = ctypes.c_bool

    lib.ara_draw_list_count.argtypes = []
    lib.ara_draw_list_count.restype = ctypes.c_int


def _get_library() -> ctypes.CDLL:
    global _library

    if _library is not None:
        return _library

    path = library_path()
    if not path.is_file():
        raise NativeLibraryNotFound(
            f"native library not found: {path}\n"
            f"Build it with 'python tools/build_native.py', or set "
            f"{LIBRARY_PATH_ENV} to an existing library."
        )

    try:
        lib = ctypes.CDLL(str(path))
    except OSError as exc:
        raise NativeLibraryNotFound(
            f"failed to load native library {path}: {exc}"
        ) from exc

    _configure(lib)
    _library = lib
    return lib


def _decode(value: bytes | None) -> str:
    if not value:
        return ""
    return value.decode("utf-8", "replace")


def _last_error_message() -> str:
    return _decode(_get_library().ara_last_error())


def _raise_native_error(fallback: str) -> None:
    message = _last_error_message() or fallback
    _get_library().ara_clear_error()
    raise NativeError(message)


def version() -> str:
    """Return the Dear ImGui version compiled into the library."""
    return _decode(_get_library().ara_version())


def last_error() -> str:
    """Return the message of the last native failure, or ``""``."""
    return _last_error_message()


def clear_error() -> None:
    """Drop the last native error message."""
    _get_library().ara_clear_error()


def create_context() -> int:
    """Create a Dear ImGui context and make it current.

    The returned integer is an opaque ``ImGuiContext*``. Pass it to
    :func:`destroy_context` when done.
    """
    lib = _get_library()
    context = lib.ara_create_context()
    if not context:
        _raise_native_error("ara_create_context() failed")
    return int(context)


def destroy_context(context: int | None) -> None:
    """Destroy a context created by :func:`create_context`.

    ``None`` is accepted and ignored.
    """
    if context is None:
        return

    lib = _get_library()
    lib.ara_destroy_context(ctypes.c_void_p(context))
    error = _decode(lib.ara_last_error())
    if error:
        lib.ara_clear_error()
        raise NativeError(error)


def new_frame_headless(
    width: float,
    height: float,
    delta_time: float = 1.0 / 60.0,
) -> None:
    """Start a frame without a window, using a synthetic display size."""
    lib = _get_library()
    ok = lib.ara_new_frame_headless(
        ctypes.c_float(width),
        ctypes.c_float(height),
        ctypes.c_float(delta_time),
    )
    if not ok:
        _raise_native_error("ara_new_frame_headless() failed")


def render() -> None:
    """Finish the current frame and build the draw data."""
    lib = _get_library()
    if not lib.ara_render():
        _raise_native_error("ara_render() failed")


def draw_list_count() -> int:
    """Return ``ImDrawData.CmdListsCount`` for the last rendered frame."""
    lib = _get_library()
    count = lib.ara_draw_list_count()
    if count < 0:
        _raise_native_error("ara_draw_list_count() failed")
    return int(count)
