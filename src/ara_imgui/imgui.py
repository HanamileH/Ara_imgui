"""The public ``ara_imgui.imgui`` module.

Every function, type and constant from :mod:`imgui_bundle.imgui` is
re-exported unchanged, then the parts Ara_imgui customizes are overridden:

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
- :data:`raw` points at the untouched ``imgui_bundle.imgui`` module.

Type hints for the whole module live in the sibling ``imgui.pyi``, so IDE
completion and signatures match this module's actual API.
"""

from imgui_bundle import imgui as _bundle_imgui
from imgui_bundle.imgui import *

from ._imgui import CHANGED_WIDGETS as _CHANGED_WIDGETS
from ._imgui import LABEL_WIDGETS as _LABEL_WIDGETS
from ._imgui import ImguiProxy

# The public module still runs on the legacy binding until the value widgets
# are ported. ``_imgui`` itself is already backend-neutral and defaults to the
# native ``_raw`` module.
_proxy = ImguiProxy(_bundle_imgui)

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
