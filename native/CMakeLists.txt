cmake_minimum_required(VERSION 3.24)

project(ara_imgui_native LANGUAGES CXX)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
set(ARA_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/..")
set(ARA_VENDOR "${ARA_ROOT}/vendor")
set(ARA_OUTPUT_DIR "${ARA_ROOT}/src/ara_imgui/_native")

foreach(required_file
        "${ARA_VENDOR}/imgui/imgui.h"
        "${ARA_VENDOR}/imgui/imgui.cpp"
        "${ARA_VENDOR}/cimgui/cimgui.h"
        "${ARA_VENDOR}/cimgui/cimgui.cpp")
    if(NOT EXISTS "${required_file}")
        message(FATAL_ERROR
            "Missing vendored dependency: ${required_file}\n"
            "See docs/BUILD_SETUP.md for the pinned versions and download URLs.")
    endif()
endforeach()

# ---------------------------------------------------------------------------
# Native library: Dear ImGui core + cimgui C API + Ara_imgui runner shim
# ---------------------------------------------------------------------------
add_library(ara_imgui SHARED
    shim.cpp
    "${ARA_VENDOR}/cimgui/cimgui.cpp"
    "${ARA_VENDOR}/imgui/imgui.cpp"
    "${ARA_VENDOR}/imgui/imgui_demo.cpp"
    "${ARA_VENDOR}/imgui/imgui_draw.cpp"
    "${ARA_VENDOR}/imgui/imgui_tables.cpp"
    "${ARA_VENDOR}/imgui/imgui_widgets.cpp"
)

target_compile_features(ara_imgui PRIVATE cxx_std_17)

# ``-I ${ARA_VENDOR}`` resolves the includes that cimgui.cpp/cimgui.h perform
# relative to their own directory ("./imgui/imgui.h",
# "./imgui/misc/freetype/imgui_freetype.h"): they fall back to the include path
# and land on ``vendor/imgui/...``. That avoids copying or symlinking the
# vendored imgui tree into ``vendor/cimgui/imgui`` (an empty git submodule).
target_include_directories(ara_imgui PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}"
    "${ARA_VENDOR}"
    "${ARA_VENDOR}/imgui"
    "${ARA_VENDOR}/cimgui"
)

# Same option cimgui's own CMakeLists.txt uses. The public Ara_imgui surface
# does not rely on obsolete Dear ImGui entry points.
target_compile_definitions(ara_imgui PRIVATE
    IMGUI_DISABLE_OBSOLETE_FUNCTIONS=1
    IMGUI_USER_CONFIG="${CMAKE_CURRENT_SOURCE_DIR}/imconfig.h"
)

set_target_properties(ara_imgui PROPERTIES
    PREFIX ""
    OUTPUT_NAME "ara_imgui"
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN ON
)

# All configurations write next to the Python package so ``_binding.py`` can
# load the freshly built library without an install step.
foreach(config "" _DEBUG _RELEASE _RELWITHDEBINFO _MINSIZEREL)
    set_target_properties(ara_imgui PROPERTIES
        RUNTIME_OUTPUT_DIRECTORY${config} "${ARA_OUTPUT_DIR}"
        LIBRARY_OUTPUT_DIRECTORY${config} "${ARA_OUTPUT_DIR}"
    )
endforeach()

if(MSVC)
    # Static CRT: the wheel must not depend on vcruntime/msvcp runtimes that
    # may be missing on a target machine. Mirrors the MinGW
    # ``-static-libstdc++ -static-libgcc`` requirement.
    set_property(TARGET ara_imgui PROPERTY
        MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

    target_compile_options(ara_imgui PRIVATE /EHsc /utf-8)

    # Warnings are only enforced on Ara_imgui's own code; vendored sources are
    # built with the toolchain defaults.
    set_source_files_properties(shim.cpp PROPERTIES
        COMPILE_OPTIONS "/W4;/WX")
else()
    set_source_files_properties(shim.cpp PROPERTIES
        COMPILE_OPTIONS "-Wall;-Wextra;-Werror")
endif()

# ---------------------------------------------------------------------------
# ABI probe: prints sizeof/offsetof for the structs exposed to Python.
# The Python tests compare the output with the generated ctypes layouts, so a
# compiler/config change that alters the ABI is caught immediately.
# ---------------------------------------------------------------------------
add_executable(ara_abi_probe abi_probe.cpp)
target_compile_features(ara_abi_probe PRIVATE cxx_std_17)
target_include_directories(ara_abi_probe PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}"
    "${ARA_VENDOR}/imgui"
)
target_compile_definitions(ara_abi_probe PRIVATE
    IMGUI_DISABLE_OBSOLETE_FUNCTIONS=1
    IMGUI_USER_CONFIG="${CMAKE_CURRENT_SOURCE_DIR}/imconfig.h"
)
if(MSVC)
    set_property(TARGET ara_abi_probe PROPERTY
        MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
    target_compile_options(ara_abi_probe PRIVATE /EHsc /utf-8)
    set_source_files_properties(abi_probe.cpp PROPERTIES COMPILE_OPTIONS "/W4;/WX")
endif()
