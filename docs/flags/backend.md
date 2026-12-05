# Backend flags

`flags.backend` — alias `imgui.BackendFlags_`

Capabilities reported by the platform and renderer backend in `io.backend_flags`. They are set by the backend, not by widgets.

## Usage

Read or inspect them through `imgui.raw.get_io().backend_flags`.

```python
from ara_imgui import App, flags, imgui

app = App("Backend flags")

def gui():
    io = imgui.raw.get_io()
    print(bool(io.backend_flags & flags.backend.renderer_has_textures))
    imgui.text("The native backend provides the renderer")

app.run(gui)
```

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `has_gamepad` | `0x1` | Backend Platform supports gamepad and currently has one connected. |
| `has_mouse_cursors` | `0x2` | Backend Platform supports honoring GetMouseCursor() value to change the OS cursor shape. |
| `has_set_mouse_pos` | `0x4` | Backend Platform supports io.WantSetMousePos requests to reposition the OS mouse position (only used if io.ConfigNavMoveSetMousePos is set). |
| `renderer_has_vtx_offset` | `0x8` | Backend Renderer supports ImDrawCmd::VtxOffset. This enables output of large meshes (64K+ vertices) while still using 16-bit indices. |
| `renderer_has_textures` | `0x10` | Backend Renderer supports ImTextureData requests to create/update/destroy textures. This enables incremental texture updates and texture reloads. See https://github.com/ocornut/imgui/blob/master/docs/BACKENDS.md for instructions on how to upgrade your custom backend. |
| `renderer_has_viewports` | `0x400` | Backend Renderer supports multiple viewports. |
| `platform_has_viewports` | `0x800` | Backend Platform supports multiple viewports. |
| `has_mouse_hovered_viewport` | `0x1000` | Backend Platform supports calling io.AddMouseViewportEvent() with the viewport under the mouse. IF POSSIBLE, ignore viewports with the `flags.viewport.no_inputs` flag (Win32 backend, GLFW 3.30+ backend can do this, SDL backend cannot). If this cannot be done, Dear ImGui needs to use a flawed heuristic to find the viewport under. |
| `has_parent_viewport` | `0x2000` | Backend Platform supports honoring viewport->ParentViewport/ParentViewportId value, by applying the corresponding parent/child relationship at the Platform level. Child windows always appear in front of their parent window. |

## See also

- [Flags overview](index.md)
