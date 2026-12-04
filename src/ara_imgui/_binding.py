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
from typing import Any

from ._generated import functions as _c_functions
from ._generated import structs as _structs

__all__ = [
    "FUNCTIONS",
    "CFunction",
    "ImVec2",
    "ImVec4",
    "NativeError",
    "NativeLibraryNotFound",
    "clear_error",
    "create_context",
    "destroy_context",
    "draw_list_count",
    "function",
    "get_draw_data",
    "get_frame_count",
    "get_io",
    "get_main_viewport",
    "is_available",
    "is_item_edited",
    "last_error",
    "library_path",
    "new_frame",
    "new_frame_headless",
    "render",
    "render_frame",
    "version",
]

#: The generated C function table: exported symbol -> ctypes signature.
FUNCTIONS = _c_functions.FUNCTIONS
CFunction = _c_functions.CFunction

ImVec2 = _structs.ImVec2
ImVec4 = _structs.ImVec4
ImGuiIO = _structs.ImGuiIO
ImGuiViewport = _structs.ImGuiViewport
ImDrawData = _structs.ImDrawData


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

#: C signature of the per-frame callback owned by ``ara_run``.
FrameCallback = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p)


def _configure(lib: ctypes.CDLL) -> None:
    """Apply every ctypes signature from the generated table.

    The table is the single source of truth for the C ABI; declaring it here
    (instead of hand-writing ``argtypes`` per call) keeps the Python side in
    sync with the vendored cimgui headers. A symbol that the table promises
    but the shared library does not export means the native build and the
    generated files disagree, so loading fails with a precise message.
    """
    missing: list[str] = []
    for entry in FUNCTIONS.values():
        try:
            native = getattr(lib, entry.name)
        except AttributeError:
            missing.append(entry.name)
            continue
        native.argtypes = list(entry.argtypes)
        native.restype = entry.ret

    if missing:
        preview = ", ".join(missing[:8])
        if len(missing) > 8:
            preview += f", ... ({len(missing)} total)"
        raise NativeLibraryNotFound(
            "the native library does not export functions declared in "
            f"_generated/functions.py: {preview}. Rebuild it with "
            "'python tools/build_native.py'."
        )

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

    lib.ara_run.argtypes = [
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_float,
        ctypes.c_char_p,
        FrameCallback,
        ctypes.c_void_p,
    ]
    lib.ara_run.restype = ctypes.c_int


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


def function(name: str) -> Any:
    """Return the configured ctypes function for an exported C symbol."""
    return getattr(_get_library(), name)


def _struct_view(cls: type, pointer: int | None, caller: str) -> Any:
    """Cast an opaque ``T*`` returned by cimgui to a ctypes struct view."""
    if not pointer:
        _raise_native_error(f"{caller}() returned null")
    return ctypes.cast(ctypes.c_void_p(pointer), ctypes.POINTER(cls)).contents


def get_io() -> _structs.ImGuiIO:
    """Return the current context's ``ImGuiIO`` as a mutable struct view."""
    pointer = _get_library().igGetIO_Nil()
    return _struct_view(_structs.ImGuiIO, pointer, "igGetIO_Nil")


def get_main_viewport() -> _structs.ImGuiViewport:
    """Return the main viewport of the current context."""
    pointer = _get_library().igGetMainViewport()
    return _struct_view(_structs.ImGuiViewport, pointer, "igGetMainViewport")


def get_draw_data() -> _structs.ImDrawData | None:
    """Return the last frame's ``ImDrawData``, or ``None`` before rendering."""
    pointer = _get_library().igGetDrawData()
    if not pointer:
        return None
    return _struct_view(_structs.ImDrawData, pointer, "igGetDrawData")


def get_frame_count() -> int:
    """Return the number of frames submitted to the current context."""
    return int(_get_library().igGetFrameCount())


def is_item_edited() -> bool:
    """Return ``ImGui::IsItemEdited()`` for the last submitted item."""
    return bool(_get_library().igIsItemEdited())


def new_frame() -> None:
    """Start a new Dear ImGui frame (``ImGui::NewFrame``)."""
    _get_library().igNewFrame()


def render_frame() -> None:
    """Finish the frame and build draw data (``ImGui::Render``)."""
    _get_library().igRender()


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
