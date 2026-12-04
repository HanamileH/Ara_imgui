// Build configuration for the Dear ImGui copy vendored in ``vendor/imgui``.
//
// This file is selected with ``IMGUI_USER_CONFIG`` from ``native/CMakeLists.txt``
// so that the library, the cimgui translation unit and our shim all agree on
// the same settings.
#pragma once

// Courtesy maths operators for ImVec2/ImVec4. cimgui is generated with them
// enabled, and the shim uses them as well.
#ifndef IMGUI_DEFINE_MATH_OPERATORS
#define IMGUI_DEFINE_MATH_OPERATORS
#endif
