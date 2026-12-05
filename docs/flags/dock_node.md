# Dock node flags

`flags.dock_node` — alias `imgui.DockNodeFlags_`

Flags for docking nodes and dock spaces, shared by child nodes. Docking is enabled in the native backend, but multi-viewport OS windows are disabled in v1.

## Usage

These flags belong to the docking API. The documented 3.0 widget subset does not wrap dock-space creation.

> **Note:** The class is available for compatibility and low-level code. There is no public dock-space helper in the documented subset.

## Flags

| Flag | Value | Description |
| --- | --- | --- |
| `none` | `0` | No flags (`0`). |
| `keep_alive_only` | `0x1` | Don't display the dockspace node but keep it alive. Windows docked into this dockspace node won't be undocked. |
| `no_docking_over_central_node` | `0x4` | Disable docking over the Central Node, which will be always kept empty. |
| `passthru_central_node` | `0x8` | Enable passthru dockspace: 1) DockSpace() will render a ImGuiCol_WindowBg background covering everything excepted the Central Node when empty. Meaning the host window should probably use SetNextWindowBgAlpha(0.0) prior to Begin() when using this. 2) When Central Node is empty: let inputs pass-through + won't display a DockingEmptyBg background. See demo for details. |
| `no_docking_split` | `0x10` | Disable other windows/nodes from splitting this node. |
| `no_resize` | `0x20` | Saved // Disable resizing node using the splitter/separators. Useful with programmatically setup dockspaces. |
| `auto_hide_tab_bar` | `0x40` | Tab bar will automatically hide when there is a single window in the dock node. |
| `no_undocking` | `0x80` | Disable undocking this node. |

## See also

- [Flags overview](index.md)
