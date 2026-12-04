"""Low-level Dear ImGui module backed by the native ctypes library.

This is the replacement for ``imgui_bundle.imgui`` as the ``_imgui`` proxy's
``raw`` module. The migration is delivered in vertical slices: this module
currently implements the context lifecycle, the frame/render loop and the
headless structures (``ImGuiIO``, viewport, draw data). Widget entry points are
added in the next slices.

The public spelling mirrors ``imgui_bundle`` where practical: attributes are
``snake_case`` (``io.display_size``, ``io.backend_flags``) and enum groups are
available under their short names (``BackendFlags_``).
"""

from __future__ import annotations

import ctypes
import re
from typing import Any

from . import _binding
from ._enums import (
    BackendFlags_,
    ButtonFlags_,
    ChildFlags_,
    ColorEditFlags_,
    ComboFlags_,
    ConfigFlags_,
    DockNodeFlags_,
    DragDropFlags_,
    FocusedFlags_,
    FontAtlasFlags_,
    FontFlags_,
    HoveredFlags_,
    ImDrawFlags_,
    ImDrawListFlags_,
    InputFlags_,
    InputTextFlags_,
    ItemFlags_,
    ListClipperFlags_,
    MultiSelectFlags_,
    PopupFlags_,
    SelectableFlags_,
    SliderFlags_,
    TabBarFlags_,
    TabItemFlags_,
    TableColumnFlags_,
    TableFlags_,
    TableRowFlags_,
    TreeNodeFlags_,
    ViewportFlags_,
    WindowFlags_,
)
from ._generated import structs as _structs

__all__ = [
    "BackendFlags_",
    "ButtonFlags_",
    "ChildFlags_",
    "ColorEditFlags_",
    "ComboFlags_",
    "ConfigFlags_",
    "DockNodeFlags_",
    "DragDropFlags_",
    "FocusedFlags_",
    "FontAtlasFlags_",
    "FontFlags_",
    "HoveredFlags_",
    "ImDrawData",
    "ImDrawFlags_",
    "ImDrawListFlags_",
    "ImGuiIO",
    "ImGuiViewport",
    "ImVec2",
    "ImVec4",
    "InputFlags_",
    "InputTextFlags_",
    "ItemFlags_",
    "ListClipperFlags_",
    "MultiSelectFlags_",
    "PopupFlags_",
    "SelectableFlags_",
    "SliderFlags_",
    "TabBarFlags_",
    "TabItemFlags_",
    "TableColumnFlags_",
    "TableFlags_",
    "TableRowFlags_",
    "TreeNodeFlags_",
    "ViewportFlags_",
    "WindowFlags_",
    "create_context",
    "destroy_context",
    "get_draw_data",
    "get_frame_count",
    "get_io",
    "get_main_viewport",
    "get_version",
    "is_item_edited",
    "new_frame",
    "render",
]

ImVec2 = _structs.ImVec2
ImVec4 = _structs.ImVec4
ImGuiIO = _structs.ImGuiIO
ImGuiViewport = _structs.ImGuiViewport
ImDrawData = _structs.ImDrawData

_SNAKE_RE_1 = re.compile(r"(.)([A-Z][a-z]+)")
_SNAKE_RE_2 = re.compile(r"([a-z0-9])([A-Z])")


def _snake_case(name: str) -> str:
    name = _SNAKE_RE_1.sub(r"\1_\2", name)
    name = _SNAKE_RE_2.sub(r"\1_\2", name)
    return name.lower()


class _StructView:
    """A mutable snake_case view over an ``extern "C"`` struct pointer.

    Dear ImGui's C mirrors use ``PascalCase`` fields (``DisplaySize``), while
    the public ``imgui_bundle`` API exposes ``snake_case`` attributes. The view
    translates both, and accepts tuples for embedded ``ImVec2``/``ImVec4``
    values so ``io.display_size = (800, 600)`` keeps working.
    """

    __slots__ = ("_fields", "_struct")

    def __init__(self, struct_type: type, pointer: int) -> None:
        if not pointer:
            raise _binding.NativeError(
                f"cannot wrap a null {struct_type.__name__} pointer"
            )
        self._struct = ctypes.cast(
            ctypes.c_void_p(pointer), ctypes.POINTER(struct_type)
        ).contents
        self._fields = {
            _snake_case(field_name): (field_name, field_type)
            for field_name, field_type in struct_type._fields_
        }

    def _resolve(self, name: str) -> tuple[str, Any]:
        try:
            return self._fields[name]
        except KeyError:
            raise AttributeError(
                f"{type(self._struct).__name__} has no attribute {name!r}"
            ) from None

    def __getattr__(self, name: str) -> Any:
        field_name, _field_type = self._resolve(name)
        value = getattr(self._struct, field_name)
        if isinstance(value, ctypes.Structure):
            return _StructView(type(value), ctypes.addressof(value))
        return value

    def __setattr__(self, name: str, value: Any) -> None:
        if name.startswith("_"):
            object.__setattr__(self, name, value)
            return

        field_name, field_type = self._resolve(name)
        if (
            isinstance(field_type, type)
            and issubclass(field_type, ctypes.Structure)
            and not isinstance(value, ctypes.Structure)
        ):
            value = field_type(*value)
        setattr(self._struct, field_name, value)

    def __repr__(self) -> str:
        return f"<{type(self._struct).__name__} view>"


def create_context() -> int:
    """Create an ImGui context; the returned integer is the opaque handle."""
    return _binding.create_context()


def destroy_context(context: int | None = None) -> None:
    """Destroy a context created by :func:`create_context`."""
    _binding.destroy_context(context)


def get_io() -> _StructView:
    """Return the current context's ``ImGuiIO``."""
    return _StructView(
        _binding.ImGuiIO, _binding.function("igGetIO_Nil")()
    )


def get_main_viewport() -> _StructView:
    """Return the main viewport as a mutable struct view."""
    return _StructView(
        _binding.ImGuiViewport, _binding.function("igGetMainViewport")()
    )


def get_draw_data() -> _StructView | None:
    """Return the last frame's draw data, or ``None`` before the first render."""
    pointer = _binding.function("igGetDrawData")()
    if not pointer:
        return None
    return _StructView(_binding.ImDrawData, pointer)


def get_frame_count() -> int:
    """Return the number of frames submitted to the current context."""
    return _binding.get_frame_count()


def get_version() -> str:
    """Return the Dear ImGui version compiled into the native library."""
    return _binding.version()


def is_item_edited() -> bool:
    """Return whether the last submitted item was edited this frame."""
    return _binding.is_item_edited()


def new_frame() -> None:
    """Start a new frame.

    Headless use has no renderer backend to build/upload the font atlas, so
    ``RendererHasTextures`` is advertised before ``ImGui::NewFrame``. The
    windowed backend sets the same flag when it is added.
    """
    io = get_io()
    io.backend_flags |= int(BackendFlags_.renderer_has_textures)
    _binding.new_frame()


def render() -> None:
    """Finish the frame and build draw data."""
    _binding.render_frame()
