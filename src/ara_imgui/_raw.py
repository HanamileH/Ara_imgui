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
    "begin",
    "button",
    "checkbox",
    "checkbox_flags",
    "create_context",
    "destroy_context",
    "drag_float",
    "drag_float2",
    "drag_float3",
    "drag_float4",
    "drag_float_range2",
    "drag_int",
    "drag_int2",
    "drag_int3",
    "drag_int4",
    "drag_int_range2",
    "end",
    "get_content_region_avail",
    "get_draw_data",
    "get_frame_count",
    "get_io",
    "get_main_viewport",
    "get_version",
    "get_window_size",
    "input_double",
    "input_float",
    "input_float2",
    "input_float3",
    "input_float4",
    "input_int",
    "input_int2",
    "input_int3",
    "input_int4",
    "input_text",
    "input_text_multiline",
    "input_text_with_hint",
    "invisible_button",
    "is_item_edited",
    "new_frame",
    "render",
    "same_line",
    "separator",
    "set_next_window_pos",
    "set_next_window_size",
    "slider_angle",
    "slider_float",
    "slider_float2",
    "slider_float3",
    "slider_float4",
    "slider_int",
    "slider_int2",
    "slider_int3",
    "slider_int4",
    "small_button",
    "text",
    "v_slider_float",
    "v_slider_int",
]

ImVec2 = _structs.ImVec2
ImVec4 = _structs.ImVec4
ImGuiIO = _structs.ImGuiIO
ImGuiViewport = _structs.ImGuiViewport
ImDrawData = _structs.ImDrawData

_SNAKE_RE_1 = re.compile(r"(.)([A-Z][a-z]+)")
_SNAKE_RE_2 = re.compile(r"([a-z0-9])([A-Z])")


def _as_bytes(value: str) -> bytes:
    """Encode a Python label/text argument as NUL-terminated UTF-8."""
    return str(value).encode("utf-8")


def _as_vec2(value: Any, default: tuple[float, float] = (0.0, 0.0)) -> Any:
    """Accept ``ImVec2``, ``(x, y)`` or any object with ``x``/``y``."""
    if value is None:
        return ImVec2(*default)
    if isinstance(value, ImVec2):
        return value
    x = getattr(value, "x", None)
    y = getattr(value, "y", None)
    if x is not None and y is not None:
        return ImVec2(float(x), float(y))
    try:
        x, y = value
    except (TypeError, ValueError) as error:
        raise TypeError(
            f"expected ImVec2 or an (x, y) pair, got {type(value).__name__}"
        ) from error
    return ImVec2(float(x), float(y))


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


# ---------------------------------------------------------------------------
# Base window/widget layer
# ---------------------------------------------------------------------------


def begin(
    name: str,
    p_open: bool | None = None,
    flags: int = 0,
) -> tuple[bool, bool | None]:
    """Start a window; return ``(visible, p_open)`` like ``imgui_bundle``."""
    native = _binding.function("igBegin")
    if p_open is None:
        return bool(native(_as_bytes(name), None, int(flags))), None

    state = ctypes.c_bool(bool(p_open))
    visible = bool(
        native(_as_bytes(name), ctypes.byref(state), int(flags))
    )
    return visible, bool(state.value)


def end() -> None:
    """Close the window opened by :func:`begin`."""
    _binding.function("igEnd")()


def text(value: Any) -> None:
    """Draw ``value`` as UTF-8 text (formatted with ``str()``)."""
    _binding.function("igTextUnformatted")(_as_bytes(value), None)


def button(label: str, size: Any = None) -> bool:
    """Draw a button; ``size=None`` uses the automatic size."""
    return bool(
        _binding.function("igButton")(_as_bytes(label), _as_vec2(size))
    )


def small_button(label: str) -> bool:
    """Draw a compact button."""
    return bool(_binding.function("igSmallButton")(_as_bytes(label)))


def invisible_button(
    str_id: str,
    size: Any,
    flags: int = 0,
) -> bool:
    """Draw an invisible hit area of the requested size."""
    return bool(
        _binding.function("igInvisibleButton")(
            _as_bytes(str_id), _as_vec2(size), int(flags)
        )
    )


def checkbox(label: str, value: bool) -> tuple[bool, bool]:
    """Draw a checkbox; return ``(changed, value)``."""
    state = ctypes.c_bool(bool(value))
    changed = bool(
        _binding.function("igCheckbox")(
            _as_bytes(label), ctypes.byref(state)
        )
    )
    return changed, bool(state.value)


def checkbox_flags(
    label: str,
    flags: int,
    flags_value: int,
) -> tuple[bool, int]:
    """Draw one bit of a mask; return ``(changed, flags)``."""
    state = ctypes.c_int(int(flags))
    changed = bool(
        _binding.function("igCheckboxFlags_IntPtr")(
            _as_bytes(label), ctypes.byref(state), int(flags_value)
        )
    )
    return changed, int(state.value)


_CALLBACK_RESIZE = int(InputTextFlags_.callback_resize)
_InputTextCallback = ctypes.CFUNCTYPE(
    ctypes.c_int, ctypes.POINTER(_structs.ImGuiInputTextCallbackData)
)


def _make_text_callback(buffer_state: dict, user_callback: Any) -> Any:
    """Build a C callback that can grow the text buffer on ``CallbackResize``."""

    @_InputTextCallback
    def trampoline(data_pointer):
        data = data_pointer.contents
        try:
            if int(data.EventFlag) & _CALLBACK_RESIZE:
                old = buffer_state["buffer"]
                new_size = max(int(data.BufSize) * 2, int(data.BufTextLen) + 1)
                new_buffer = ctypes.create_string_buffer(old.raw, new_size)
                buffer_state["buffer"] = new_buffer
                data.Buf = ctypes.cast(new_buffer, ctypes.c_void_p)
                data.BufSize = new_size

            if user_callback is not None:
                callback_data = _StructView(
                    _structs.ImGuiInputTextCallbackData,
                    ctypes.addressof(data),
                )
                user_callback(callback_data)
        except BaseException as error:  # noqa: BLE001 - re-raised below
            buffer_state["error"] = error
            return 1
        return 0

    return trampoline


def _input_text(
    c_name: str,
    label: str,
    text: str,
    flags: int,
    callback: Any,
    *,
    hint: str | None = None,
    size: Any = None,
) -> tuple[bool, str]:
    raw = _as_bytes(text)
    buffer_state = {
        "buffer": ctypes.create_string_buffer(raw, max(256, len(raw) + 1)),
        "error": None,
    }
    callback_pointer = None
    trampoline = None
    if callback is not None or int(flags) & _CALLBACK_RESIZE:
        trampoline = _make_text_callback(buffer_state, callback)
        callback_pointer = ctypes.cast(trampoline, ctypes.c_void_p)

    native = _binding.function(c_name)
    buffer = buffer_state["buffer"]
    label_bytes = _as_bytes(label)
    if c_name == "igInputText":
        changed = native(
            label_bytes, buffer, len(buffer), int(flags), callback_pointer, None
        )
    elif c_name == "igInputTextMultiline":
        changed = native(
            label_bytes,
            buffer,
            len(buffer),
            _as_vec2(size),
            int(flags),
            callback_pointer,
            None,
        )
    else:
        changed = native(
            label_bytes,
            _as_bytes(hint or ""),
            buffer,
            len(buffer),
            int(flags),
            callback_pointer,
            None,
        )

    if buffer_state["error"] is not None:
        raise buffer_state["error"]
    return bool(changed), buffer_state["buffer"].value.decode("utf-8", "replace")


def input_text(
    label: str,
    str,
    flags: int = 0,
    callback: Any = None,
    user_data: Any = None,
) -> tuple[bool, str]:
    """Draw a single-line text input; return ``(changed, text)``."""
    del user_data  # captured by the Python callback closure
    return _input_text("igInputText", label, str, flags, callback)


def input_text_multiline(
    label: str,
    str,
    size: Any = None,
    flags: int = 0,
    callback: Any = None,
    user_data: Any = None,
) -> tuple[bool, str]:
    """Draw a multiline text input; return ``(changed, text)``."""
    del user_data
    return _input_text(
        "igInputTextMultiline", label, str, flags, callback, size=size
    )


def input_text_with_hint(
    label: str,
    hint: str,
    str,
    flags: int = 0,
    callback: Any = None,
    user_data: Any = None,
) -> tuple[bool, str]:
    """Draw a text input with a placeholder hint."""
    del user_data
    return _input_text(
        "igInputTextWithHint", label, str, flags, callback, hint=hint
    )


def input_int(
    label: str,
    value: int,
    step: int = 1,
    step_fast: int = 100,
    flags: int = 0,
) -> tuple[bool, int]:
    """Draw an integer input; return ``(changed, value)``."""
    state = ctypes.c_int(int(value))
    changed = bool(
        _binding.function("igInputInt")(
            _as_bytes(label),
            ctypes.byref(state),
            int(step),
            int(step_fast),
            int(flags),
        )
    )
    return changed, int(state.value)


def _as_format(value: str | None) -> bytes | None:
    if value is None:
        return None
    return _as_bytes(value)


def _as_components(value: Any, size: int) -> list[Any]:
    """Return exactly ``size`` numeric components from a sequence or vector."""
    if isinstance(value, (str, bytes)):
        raise TypeError("expected a numeric sequence, not text")
    components = ("x", "y", "z", "w")[:size]
    if all(hasattr(value, name) for name in components):
        return [getattr(value, name) for name in components]
    try:
        values = list(value)
    except TypeError as error:
        raise TypeError(
            f"expected a sequence of {size} numbers, got {type(value).__name__}"
        ) from error
    if len(values) != size:
        raise ValueError(f"expected {size} values, got {len(values)}")
    return values


def _input_int_vector(
    c_name: str,
    label: str,
    values: Any,
    size: int,
    flags: int,
) -> tuple[bool, list[int]]:
    state = (ctypes.c_int * size)(
        *(int(value) for value in _as_components(values, size))
    )
    changed = bool(
        _binding.function(c_name)(_as_bytes(label), state, int(flags))
    )
    return changed, [int(value) for value in state]


def input_int2(label: str, value: Any, flags: int = 0) -> tuple[bool, list[int]]:
    """Draw two integer inputs; return ``(changed, values)``."""
    return _input_int_vector("igInputInt2", label, value, 2, flags)


def input_int3(label: str, value: Any, flags: int = 0) -> tuple[bool, list[int]]:
    """Draw three integer inputs; return ``(changed, values)``."""
    return _input_int_vector("igInputInt3", label, value, 3, flags)


def input_int4(label: str, value: Any, flags: int = 0) -> tuple[bool, list[int]]:
    """Draw four integer inputs; return ``(changed, values)``."""
    return _input_int_vector("igInputInt4", label, value, 4, flags)


def input_float(
    label: str,
    value: float,
    step: float = 0.0,
    step_fast: float = 0.0,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, float]:
    """Draw a float input; return ``(changed, value)``."""
    state = ctypes.c_float(float(value))
    changed = bool(
        _binding.function("igInputFloat")(
            _as_bytes(label),
            ctypes.byref(state),
            float(step),
            float(step_fast),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, float(state.value)


def _input_float_vector(
    c_name: str,
    label: str,
    values: Any,
    size: int,
    format: str,
    flags: int,
) -> tuple[bool, list[float]]:
    state = (ctypes.c_float * size)(
        *(float(value) for value in _as_components(values, size))
    )
    changed = bool(
        _binding.function(c_name)(
            _as_bytes(label), state, _as_bytes(format), int(flags)
        )
    )
    return changed, [float(value) for value in state]


def input_float2(
    label: str,
    value: Any,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw two float inputs; return ``(changed, values)``."""
    return _input_float_vector("igInputFloat2", label, value, 2, format, flags)


def input_float3(
    label: str,
    value: Any,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw three float inputs; return ``(changed, values)``."""
    return _input_float_vector("igInputFloat3", label, value, 3, format, flags)


def input_float4(
    label: str,
    value: Any,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw four float inputs; return ``(changed, values)``."""
    return _input_float_vector("igInputFloat4", label, value, 4, format, flags)


def input_double(
    label: str,
    value: float,
    step: float = 0.0,
    step_fast: float = 0.0,
    format: str = "%.6f",
    flags: int = 0,
) -> tuple[bool, float]:
    """Draw a double input; return ``(changed, value)``."""
    state = ctypes.c_double(float(value))
    changed = bool(
        _binding.function("igInputDouble")(
            _as_bytes(label),
            ctypes.byref(state),
            float(step),
            float(step_fast),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, float(state.value)


def slider_int(
    label: str,
    v: int,
    v_min: int,
    v_max: int,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, int]:
    """Draw an integer slider; return ``(changed, value)``."""
    state = ctypes.c_int(int(v))
    changed = bool(
        _binding.function("igSliderInt")(
            _as_bytes(label),
            ctypes.byref(state),
            int(v_min),
            int(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, int(state.value)


def _slider_int_vector(
    c_name: str,
    label: str,
    values: Any,
    size: int,
    v_min: int,
    v_max: int,
    format: str,
    flags: int,
) -> tuple[bool, list[int]]:
    state = (ctypes.c_int * size)(
        *(int(value) for value in _as_components(values, size))
    )
    changed = bool(
        _binding.function(c_name)(
            _as_bytes(label),
            state,
            int(v_min),
            int(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, [int(value) for value in state]


def slider_int2(
    label: str,
    v: Any,
    v_min: int,
    v_max: int,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, list[int]]:
    """Draw two integer sliders; return ``(changed, values)``."""
    return _slider_int_vector("igSliderInt2", label, v, 2, v_min, v_max, format, flags)


def slider_int3(
    label: str,
    v: Any,
    v_min: int,
    v_max: int,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, list[int]]:
    """Draw three integer sliders; return ``(changed, values)``."""
    return _slider_int_vector("igSliderInt3", label, v, 3, v_min, v_max, format, flags)


def slider_int4(
    label: str,
    v: Any,
    v_min: int,
    v_max: int,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, list[int]]:
    """Draw four integer sliders; return ``(changed, values)``."""
    return _slider_int_vector("igSliderInt4", label, v, 4, v_min, v_max, format, flags)


def v_slider_int(
    label: str,
    size: Any,
    v: int,
    v_min: int,
    v_max: int,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, int]:
    """Draw a vertical integer slider; return ``(changed, value)``."""
    state = ctypes.c_int(int(v))
    changed = bool(
        _binding.function("igVSliderInt")(
            _as_bytes(label),
            _as_vec2(size),
            ctypes.byref(state),
            int(v_min),
            int(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, int(state.value)


def slider_float(
    label: str,
    v: float,
    v_min: float,
    v_max: float,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, float]:
    """Draw a float slider; return ``(changed, value)``."""
    state = ctypes.c_float(float(v))
    changed = bool(
        _binding.function("igSliderFloat")(
            _as_bytes(label),
            ctypes.byref(state),
            float(v_min),
            float(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, float(state.value)


def _slider_float_vector(
    c_name: str,
    label: str,
    values: Any,
    size: int,
    v_min: float,
    v_max: float,
    format: str,
    flags: int,
) -> tuple[bool, list[float]]:
    state = (ctypes.c_float * size)(
        *(float(value) for value in _as_components(values, size))
    )
    changed = bool(
        _binding.function(c_name)(
            _as_bytes(label),
            state,
            float(v_min),
            float(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, [float(value) for value in state]


def slider_float2(
    label: str,
    v: Any,
    v_min: float,
    v_max: float,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw two float sliders; return ``(changed, values)``."""
    return _slider_float_vector(
        "igSliderFloat2", label, v, 2, v_min, v_max, format, flags
    )


def slider_float3(
    label: str,
    v: Any,
    v_min: float,
    v_max: float,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw three float sliders; return ``(changed, values)``."""
    return _slider_float_vector(
        "igSliderFloat3", label, v, 3, v_min, v_max, format, flags
    )


def slider_float4(
    label: str,
    v: Any,
    v_min: float,
    v_max: float,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw four float sliders; return ``(changed, values)``."""
    return _slider_float_vector(
        "igSliderFloat4", label, v, 4, v_min, v_max, format, flags
    )


def slider_angle(
    label: str,
    v_rad: float,
    v_degrees_min: float = -360.0,
    v_degrees_max: float = 360.0,
    format: str = "%.0f deg",
    flags: int = 0,
) -> tuple[bool, float]:
    """Draw an angle slider; return ``(changed, radians)``."""
    state = ctypes.c_float(float(v_rad))
    changed = bool(
        _binding.function("igSliderAngle")(
            _as_bytes(label),
            ctypes.byref(state),
            float(v_degrees_min),
            float(v_degrees_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, float(state.value)


def v_slider_float(
    label: str,
    size: Any,
    v: float,
    v_min: float,
    v_max: float,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, float]:
    """Draw a vertical float slider; return ``(changed, value)``."""
    state = ctypes.c_float(float(v))
    changed = bool(
        _binding.function("igVSliderFloat")(
            _as_bytes(label),
            _as_vec2(size),
            ctypes.byref(state),
            float(v_min),
            float(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, float(state.value)


def drag_int(
    label: str,
    v: int,
    v_speed: float = 1.0,
    v_min: int = 0,
    v_max: int = 0,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, int]:
    """Draw a draggable integer; return ``(changed, value)``."""
    state = ctypes.c_int(int(v))
    changed = bool(
        _binding.function("igDragInt")(
            _as_bytes(label),
            ctypes.byref(state),
            float(v_speed),
            int(v_min),
            int(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, int(state.value)


def _drag_int_vector(
    c_name: str,
    label: str,
    values: Any,
    size: int,
    v_speed: float,
    v_min: int,
    v_max: int,
    format: str,
    flags: int,
) -> tuple[bool, list[int]]:
    state = (ctypes.c_int * size)(
        *(int(value) for value in _as_components(values, size))
    )
    changed = bool(
        _binding.function(c_name)(
            _as_bytes(label),
            state,
            float(v_speed),
            int(v_min),
            int(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, [int(value) for value in state]


def drag_int2(
    label: str,
    v: Any,
    v_speed: float = 1.0,
    v_min: int = 0,
    v_max: int = 0,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, list[int]]:
    """Draw two draggable integers; return ``(changed, values)``."""
    return _drag_int_vector("igDragInt2", label, v, 2, v_speed, v_min, v_max, format, flags)


def drag_int3(
    label: str,
    v: Any,
    v_speed: float = 1.0,
    v_min: int = 0,
    v_max: int = 0,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, list[int]]:
    """Draw three draggable integers; return ``(changed, values)``."""
    return _drag_int_vector("igDragInt3", label, v, 3, v_speed, v_min, v_max, format, flags)


def drag_int4(
    label: str,
    v: Any,
    v_speed: float = 1.0,
    v_min: int = 0,
    v_max: int = 0,
    format: str = "%d",
    flags: int = 0,
) -> tuple[bool, list[int]]:
    """Draw four draggable integers; return ``(changed, values)``."""
    return _drag_int_vector("igDragInt4", label, v, 4, v_speed, v_min, v_max, format, flags)


def drag_int_range2(
    label: str,
    v_current_min: int,
    v_current_max: int,
    v_speed: float = 1.0,
    v_min: int = 0,
    v_max: int = 0,
    format: str = "%d",
    format_max: str | None = None,
    flags: int = 0,
) -> tuple[bool, tuple[int, int]]:
    """Draw an integer range drag; return ``(changed, (min, max))``."""
    current_min = ctypes.c_int(int(v_current_min))
    current_max = ctypes.c_int(int(v_current_max))
    changed = bool(
        _binding.function("igDragIntRange2")(
            _as_bytes(label),
            ctypes.byref(current_min),
            ctypes.byref(current_max),
            float(v_speed),
            int(v_min),
            int(v_max),
            _as_bytes(format),
            _as_format(format_max),
            int(flags),
        )
    )
    return changed, (int(current_min.value), int(current_max.value))


def drag_float(
    label: str,
    v: float,
    v_speed: float = 1.0,
    v_min: float = 0.0,
    v_max: float = 0.0,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, float]:
    """Draw a draggable float; return ``(changed, value)``."""
    state = ctypes.c_float(float(v))
    changed = bool(
        _binding.function("igDragFloat")(
            _as_bytes(label),
            ctypes.byref(state),
            float(v_speed),
            float(v_min),
            float(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, float(state.value)


def _drag_float_vector(
    c_name: str,
    label: str,
    values: Any,
    size: int,
    v_speed: float,
    v_min: float,
    v_max: float,
    format: str,
    flags: int,
) -> tuple[bool, list[float]]:
    state = (ctypes.c_float * size)(
        *(float(value) for value in _as_components(values, size))
    )
    changed = bool(
        _binding.function(c_name)(
            _as_bytes(label),
            state,
            float(v_speed),
            float(v_min),
            float(v_max),
            _as_bytes(format),
            int(flags),
        )
    )
    return changed, [float(value) for value in state]


def drag_float2(
    label: str,
    v: Any,
    v_speed: float = 1.0,
    v_min: float = 0.0,
    v_max: float = 0.0,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw two draggable floats; return ``(changed, values)``."""
    return _drag_float_vector(
        "igDragFloat2", label, v, 2, v_speed, v_min, v_max, format, flags
    )


def drag_float3(
    label: str,
    v: Any,
    v_speed: float = 1.0,
    v_min: float = 0.0,
    v_max: float = 0.0,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw three draggable floats; return ``(changed, values)``."""
    return _drag_float_vector(
        "igDragFloat3", label, v, 3, v_speed, v_min, v_max, format, flags
    )


def drag_float4(
    label: str,
    v: Any,
    v_speed: float = 1.0,
    v_min: float = 0.0,
    v_max: float = 0.0,
    format: str = "%.3f",
    flags: int = 0,
) -> tuple[bool, list[float]]:
    """Draw four draggable floats; return ``(changed, values)``."""
    return _drag_float_vector(
        "igDragFloat4", label, v, 4, v_speed, v_min, v_max, format, flags
    )


def drag_float_range2(
    label: str,
    v_current_min: float,
    v_current_max: float,
    v_speed: float = 1.0,
    v_min: float = 0.0,
    v_max: float = 0.0,
    format: str = "%.3f",
    format_max: str | None = None,
    flags: int = 0,
) -> tuple[bool, tuple[float, float]]:
    """Draw a float range drag; return ``(changed, (min, max))``."""
    current_min = ctypes.c_float(float(v_current_min))
    current_max = ctypes.c_float(float(v_current_max))
    changed = bool(
        _binding.function("igDragFloatRange2")(
            _as_bytes(label),
            ctypes.byref(current_min),
            ctypes.byref(current_max),
            float(v_speed),
            float(v_min),
            float(v_max),
            _as_bytes(format),
            _as_format(format_max),
            int(flags),
        )
    )
    return changed, (float(current_min.value), float(current_max.value))


def separator() -> None:
    """Draw a horizontal separator line."""
    _binding.function("igSeparator")()


def same_line(
    offset_from_start_x: float = 0.0,
    spacing: float = -1.0,
) -> None:
    """Continue the next item on the same line."""
    _binding.function("igSameLine")(
        float(offset_from_start_x), float(spacing)
    )


def set_next_window_pos(
    pos: Any,
    cond: int = 0,
    pivot: Any = None,
) -> None:
    """Set the position of the next window."""
    _binding.function("igSetNextWindowPos")(
        _as_vec2(pos), int(cond), _as_vec2(pivot)
    )


def set_next_window_size(size: Any, cond: int = 0) -> None:
    """Set the size of the next window."""
    _binding.function("igSetNextWindowSize")(_as_vec2(size), int(cond))


def get_window_size() -> Any:
    """Return the current window size as ``ImVec2``."""
    return _binding.function("igGetWindowSize")()


def get_content_region_avail() -> Any:
    """Return the current content region size as ``ImVec2``."""
    return _binding.function("igGetContentRegionAvail")()
