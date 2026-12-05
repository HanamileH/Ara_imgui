# Type hints for the public ``ara_imgui.imgui`` module.
#
# The module re-exports the native ``ara_imgui._raw`` backend and overrides the
# parts Ara_imgui changes.  The wrapped widget signatures below are derived
# from the raw backend with ``(changed, value)`` reduced to the value.  Keep
# them in sync with ``CHANGED_WIDGETS`` in ``_imgui.py`` -- tests check that
# every wrapped name is declared here.
#
# The value argument of every wrapped widget is optional.  When it is omitted
# or ``None``, the value the same widget (same label ID) returned on the
# previous frame is reused.  ``default=`` supplies the value for the very first
# frame, before anything has been remembered.
#
# A label ending in ``++`` is expanded to a unique per-label, per-frame ID:
# ``"Name++"`` becomes ``"Name##Name_0"``, then ``"Name##Name_1"``.  Use
# ``\++`` for a literal trailing ``++``.
from types import ModuleType, TracebackType
from typing import Any, TypeAlias, overload

# Flag groups re-exported by ``ara_imgui.imgui``. These are the public
# snake_case classes (``imgui.WindowFlags_.no_title_bar``), not the low-level C
# mirror from ``ara_imgui._generated.enums``.
from ._enums import BackendFlags_ as BackendFlags_
from ._enums import ButtonFlags_ as ButtonFlags_
from ._enums import ChildFlags_ as ChildFlags_
from ._enums import ColorEditFlags_ as ColorEditFlags_
from ._enums import ComboFlags_ as ComboFlags_
from ._enums import ConfigFlags_ as ConfigFlags_
from ._enums import DockNodeFlags_ as DockNodeFlags_
from ._enums import DragDropFlags_ as DragDropFlags_
from ._enums import FocusedFlags_ as FocusedFlags_
from ._enums import FontAtlasFlags_ as FontAtlasFlags_
from ._enums import FontFlags_ as FontFlags_
from ._enums import HoveredFlags_ as HoveredFlags_
from ._enums import ImDrawFlags_ as ImDrawFlags_
from ._enums import ImDrawListFlags_ as ImDrawListFlags_
from ._enums import InputFlags_ as InputFlags_
from ._enums import InputTextFlags_ as InputTextFlags_
from ._enums import ItemFlags_ as ItemFlags_
from ._enums import ListClipperFlags_ as ListClipperFlags_
from ._enums import MultiSelectFlags_ as MultiSelectFlags_
from ._enums import PopupFlags_ as PopupFlags_
from ._enums import SelectableFlags_ as SelectableFlags_
from ._enums import SliderFlags_ as SliderFlags_
from ._enums import TabBarFlags_ as TabBarFlags_
from ._enums import TabItemFlags_ as TabItemFlags_
from ._enums import TableColumnFlags_ as TableColumnFlags_
from ._enums import TableFlags_ as TableFlags_
from ._enums import TableRowFlags_ as TableRowFlags_
from ._enums import TreeNodeFlags_ as TreeNodeFlags_
from ._enums import ViewportFlags_ as ViewportFlags_
from ._enums import WindowFlags_ as WindowFlags_
from ._raw import ImVec2, ImVec4

# Flag enums are int-compatible values; their classes live in ``_raw``
# (``WindowFlags_``, ``SliderFlags_``, ``ChildFlags_``, ...).
SliderFlags: TypeAlias = int
InputTextFlags: TypeAlias = int
ColorEditFlags: TypeAlias = int
ChildFlags: TypeAlias = int
WindowFlags: TypeAlias = int
InputTextCallback: TypeAlias = Any
ImVec2Like: TypeAlias = Any
ImVec4Like: TypeAlias = Any
ID: TypeAlias = Any


def checkbox(label: str, v: bool | None = None, *, default: Any = ...) -> bool:
    ...


@overload
def checkbox_flags(label: str, flags: int, flags_value: int, *, default: Any = ...) -> int:
    ...

@overload
def checkbox_flags(label: str, *, flags_value: int, default: Any = ...) -> int:
    ...
@overload
def combo(label: str, current_item: int, items: list[str], popup_max_height_in_items: int=-1, *, default: Any = ...) -> int:
    ...

@overload
def combo(label: str, *, items: list[str], popup_max_height_in_items: int=-1, default: Any = ...) -> int:
    ...

@overload
def combo(label: str, current_item: int, items_separated_by_zeros: str, popup_max_height_in_items: int=-1, *, default: Any = ...) -> int:
    ...

@overload
def combo(label: str, *, items_separated_by_zeros: str, popup_max_height_in_items: int=-1, default: Any = ...) -> int:
    ...

def drag_float(label: str, v: float | None = None, v_speed: float=1.0, v_min: float=0.0, v_max: float=0.0, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> float:
    ...

def drag_float2(label: str, v: list[float] | None = None, v_speed: float=1.0, v_min: float=0.0, v_max: float=0.0, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> list[float]:
    ...

def drag_float3(label: str, v: list[float] | None = None, v_speed: float=1.0, v_min: float=0.0, v_max: float=0.0, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> list[float]:
    ...

def drag_float4(label: str, v: list[float] | None = None, v_speed: float=1.0, v_min: float=0.0, v_max: float=0.0, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> list[float]:
    ...

def drag_float_range2(label: str, v_current_min: float | None = None, v_current_max: float | None = None, v_speed: float=1.0, v_min: float=0.0, v_max: float=0.0, format: str='%.3', format_max: str | None=None, flags: SliderFlags=0, *, default: Any = ...) -> tuple[float, float]:
    ...

def drag_int(label: str, v: int | None = None, v_speed: float=1.0, v_min: int=0, v_max: int=0, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> int:
    ...

def drag_int2(label: str, v: list[int] | None = None, v_speed: float=1.0, v_min: int=0, v_max: int=0, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> list[int]:
    ...

def drag_int3(label: str, v: list[int] | None = None, v_speed: float=1.0, v_min: int=0, v_max: int=0, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> list[int]:
    ...

def drag_int4(label: str, v: list[int] | None = None, v_speed: float=1.0, v_min: int=0, v_max: int=0, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> list[int]:
    ...

def drag_int_range2(label: str, v_current_min: int | None = None, v_current_max: int | None = None, v_speed: float=1.0, v_min: int=0, v_max: int=0, format: str='%d', format_max: str | None=None, flags: SliderFlags=0, *, default: Any = ...) -> tuple[int, int]:
    ...

@overload
def slider_float(label: str, v: float, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> float:
    ...

@overload
def slider_float(label: str, *, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, default: Any = ...) -> float:
    ...

@overload
def slider_float2(label: str, v: list[float], v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def slider_float2(label: str, v: ImVec2Like, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> ImVec2:
    ...

@overload
def slider_float2(label: str, *, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, default: Any = ...) -> list[float]:
    ...

@overload
def slider_float3(label: str, v: list[float], v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def slider_float3(label: str, *, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, default: Any = ...) -> list[float]:
    ...

@overload
def slider_float4(label: str, v: list[float], v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def slider_float4(label: str, v: ImVec4Like, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> ImVec4:
    ...

@overload
def slider_float4(label: str, *, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, default: Any = ...) -> list[float]:
    ...

def slider_angle(label: str, v_rad: float | None = None, v_degrees_min: float=-360.0, v_degrees_max: float=+360.0, format: str='%.0 deg', flags: SliderFlags=0, *, default: Any = ...) -> float:
    ...

@overload
def slider_int(label: str, v: int, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> int:
    ...

@overload
def slider_int(label: str, *, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, default: Any = ...) -> int:
    ...

@overload
def slider_int2(label: str, v: list[int], v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> list[int]:
    ...

@overload
def slider_int2(label: str, *, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, default: Any = ...) -> list[int]:
    ...

@overload
def slider_int3(label: str, v: list[int], v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> list[int]:
    ...

@overload
def slider_int3(label: str, *, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, default: Any = ...) -> list[int]:
    ...

@overload
def slider_int4(label: str, v: list[int], v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> list[int]:
    ...

@overload
def slider_int4(label: str, *, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, default: Any = ...) -> list[int]:
    ...

@overload
def v_slider_float(label: str, size: ImVec2Like, v: float, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, *, default: Any = ...) -> float:
    ...

@overload
def v_slider_float(label: str, *, size: ImVec2Like, v_min: float, v_max: float, format: str='%.3', flags: SliderFlags=0, default: Any = ...) -> float:
    ...

@overload
def v_slider_int(label: str, size: ImVec2Like, v: int, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, *, default: Any = ...) -> int:
    ...

@overload
def v_slider_int(label: str, *, size: ImVec2Like, v_min: int, v_max: int, format: str='%d', flags: SliderFlags=0, default: Any = ...) -> int:
    ...

def input_float(label: str, v: float | None = None, step: float=0.0, step_fast: float=0.0, format: str='%.3', flags: InputTextFlags=0, *, default: Any = ...) -> float:
    ...

@overload
def input_float2(label: str, v: list[float], format: str='%.3', flags: InputTextFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def input_float2(label: str, v: ImVec2Like, format: str='%.3', flags: InputTextFlags=0, *, default: Any = ...) -> ImVec2:
    ...

@overload
def input_float2(label: str, *, format: str='%.3', flags: InputTextFlags=0, default: Any = ...) -> list[float]:
    ...

def input_float3(label: str, v: list[float] | None = None, format: str='%.3', flags: InputTextFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def input_float4(label: str, v: list[float], format: str='%.3', flags: InputTextFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def input_float4(label: str, v: ImVec4Like, format: str='%.3', flags: InputTextFlags=0, *, default: Any = ...) -> ImVec4:
    ...

@overload
def input_float4(label: str, *, format: str='%.3', flags: InputTextFlags=0, default: Any = ...) -> list[float]:
    ...

def input_int(label: str, v: int | None = None, step: int=1, step_fast: int=100, flags: InputTextFlags=0, *, default: Any = ...) -> int:
    ...

def input_int2(label: str, v: list[int] | None = None, flags: InputTextFlags=0, *, default: Any = ...) -> list[int]:
    ...

def input_int3(label: str, v: list[int] | None = None, flags: InputTextFlags=0, *, default: Any = ...) -> list[int]:
    ...

def input_int4(label: str, v: list[int] | None = None, flags: InputTextFlags=0, *, default: Any = ...) -> list[int]:
    ...

def input_double(label: str, v: float | None = None, step: float=0.0, step_fast: float=0.0, format: str='%.6', flags: InputTextFlags=0, *, default: Any = ...) -> float:
    ...

@overload
def color_edit3(label: str, col: list[float], flags: ColorEditFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def color_edit3(label: str, col: ImVec4Like, flags: ColorEditFlags=0, *, default: Any = ...) -> ImVec4:
    ...

@overload
def color_edit3(label: str, *, flags: ColorEditFlags=0, default: Any = ...) -> list[float]:
    ...

@overload
def color_edit4(label: str, col: list[float], flags: ColorEditFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def color_edit4(label: str, col: ImVec4Like, flags: ColorEditFlags=0, *, default: Any = ...) -> ImVec4:
    ...

@overload
def color_edit4(label: str, *, flags: ColorEditFlags=0, default: Any = ...) -> list[float]:
    ...

@overload
def color_picker3(label: str, col: list[float], flags: ColorEditFlags=0, *, default: Any = ...) -> list[float]:
    ...

@overload
def color_picker3(label: str, col: ImVec4Like, flags: ColorEditFlags=0, *, default: Any = ...) -> ImVec4:
    ...

@overload
def color_picker3(label: str, *, flags: ColorEditFlags=0, default: Any = ...) -> list[float]:
    ...

@overload
def color_picker4(label: str, col: list[float], flags: ColorEditFlags=0, ref_col: float | None=None, *, default: Any = ...) -> list[float]:
    ...

@overload
def color_picker4(label: str, col: ImVec4Like, flags: ColorEditFlags=0, ref_col: ImVec4Like | None=None, *, default: Any = ...) -> ImVec4:
    ...

@overload
def color_picker4(label: str, *, flags: ColorEditFlags=0, ref_col: float | None=None, default: Any = ...) -> list[float]:
    ...

@overload
def list_box(label: str, current_item: int, items: list[str], height_in_items: int=-1, *, default: Any = ...) -> int:
    ...

@overload
def list_box(label: str, *, items: list[str], height_in_items: int=-1, default: Any = ...) -> int:
    ...

def input_text(label: str, str: str | None = None, flags: InputTextFlags=0, callback: InputTextCallback=None, user_data: Any | None=None, *, default: Any = ...) -> str:
    ...

def input_text_multiline(label: str, str: str | None = None, size: ImVec2Like | None=None, flags: InputTextFlags=0, callback: InputTextCallback=None, user_data: Any | None=None, *, default: Any = ...) -> str:
    ...

def input_text_with_hint(label: str, hint: str, str: str | None = None, flags: InputTextFlags=0, callback: InputTextCallback=None, user_data: Any | None=None, *, default: Any = ...) -> str:
    ...


class _ChildContext:
    visible: bool
    def __enter__(self) -> _ChildContext: ...  # noqa: PYI034 - Self needs 3.11
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool: ...
    def __bool__(self) -> bool: ...


class _TableContext:
    def __enter__(self) -> _TableContext: ...  # noqa: PYI034
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool: ...


class _TreeContext:
    expanded: bool
    def __enter__(self) -> _TreeContext: ...  # noqa: PYI034
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool: ...
    def __bool__(self) -> bool: ...


@overload
def child(str_id: str, size: ImVec2Like | None = None, child_flags: ChildFlags = 0, window_flags: WindowFlags = 0) -> _ChildContext: ...
@overload
def child(id_: ID, size: ImVec2Like | None = None, child_flags: ChildFlags = 0, window_flags: WindowFlags = 0) -> _ChildContext: ...


def table(label: str, columns: int | None = None, headers: list[str] | None = None, borders: bool = True) -> _TableContext: ...


@overload
def tree(label: str) -> _TreeContext: ...
@overload
def tree(str_id: str, fmt: str) -> _TreeContext: ...
@overload
def tree(ptr_id: Any, fmt: str) -> _TreeContext: ...


def is_item_changed() -> bool: ...


def set_item_value(id: Any, value: Any) -> None: ...


def new_frame() -> None: ...


def get_style() -> Any: ...


def set_next_item_open(is_open: bool, cond: int = 0) -> None: ...


raw: ModuleType
