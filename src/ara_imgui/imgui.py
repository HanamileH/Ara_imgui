"""The public ``ara_imgui.imgui`` module.

The module re-exports the native :mod:`ara_imgui._raw` layer (ctypes only, no
third-party package) and overrides the parts Ara_imgui customizes:

- value widgets return the new value instead of ``(changed, value)``; read the
  flag with :func:`is_item_changed`;
- the value argument of a value widget may be omitted or passed as ``None``:
  the widget remembers the value it returned on the previous frame (keyed by
  the label ID) and reuses it; ``default=`` sets the value for the first
  frame, and an explicitly passed value overwrites the remembered one;
- :func:`set_item_value` explicitly changes a remembered value by widget ID;
- a label ending in ``++`` gets a unique per-label, per-frame counter ID
  (``"Name++"`` becomes ``"Name##Name_0"``, ``"Name##Name_1"``, ...); use
  ``\\++`` for a literal trailing ``++``;
- :func:`child`, :func:`table` and :func:`tree` are context managers;
- :data:`raw` points at the native backend module.

Type hints for the whole module live in the sibling ``imgui.pyi``, so IDE
completion and signatures match this module's actual API.
"""

from . import _raw as _native
from ._imgui import CHANGED_WIDGETS as _CHANGED_WIDGETS
from ._imgui import LABEL_WIDGETS as _LABEL_WIDGETS
from ._imgui import ImguiProxy

# Re-export the native surface. Copying ``_raw.__all__`` explicitly keeps the
# public module a real module (not a proxy object) while avoiding a star
# import that hides the exported names from linters.
for _name in _native.__all__:
    globals()[_name] = getattr(_native, _name)
del _name

_proxy = ImguiProxy(_native)

for _widget in _CHANGED_WIDGETS:
    globals()[_widget] = getattr(_proxy, _widget)

for _widget in _LABEL_WIDGETS:
    globals()[_widget] = getattr(_proxy, _widget)

del _widget

child = _proxy.child
table = _proxy.table
tree = _proxy.tree
is_item_changed = _proxy.is_item_changed
set_item_value = _proxy.set_item_value
new_frame = _proxy.new_frame
raw = _proxy.raw
