cmake_minimum_required(VERSION 3.24)

project(ara_imgui_native LANGUAGES C CXX)

# GLFW builds with -std=c99, which hides the POSIX declarations GLFW itself
# needs on old glibc (CentOS 7 / manylinux2014): CLOCK_REALTIME, O_CLOEXEC.
# GLFW's own _DEFAULT_SOURCE workaround is not sufficient on glibc 2.17.
if(UNIX AND NOT APPLE)
    add_compile_definitions(_GNU_SOURCE)
endif()

# The release wheel is tagged macosx_11_0_universal2. Pin the deployment
# target for every target created below (including the vendored GLFW and its
# Objective-C sources). Callers can still override it with
# -DCMAKE_OSX_DEPLOYMENT_TARGET=...
if(APPLE AND NOT CMAKE_OSX_DEPLOYMENT_TARGET)
    set(CMAKE_OSX_DEPLOYMENT_TARGET "11.0" CACHE STRING
        "Minimum supported macOS version" FORCE)
endif()

# GLFW's Cocoa backend is written in Objective-C.
if(APPLE)
    enable_language(OBJC)
endif()

# Static CRT for every target, including the vendored GLFW library. Mixing
# /MT (Ara_imgui) with GLFW's default /MD causes unresolved __imp_* symbols.
set(CMAKE_MSVC_RUNTIME_LIBRARY
    "MultiThreaded$<$<CONFIG:Debug>:Debug>" CACHE STRING "" FORCE)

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
        "${ARA_VENDOR}/cimgui/cimgui.cpp"
        "${ARA_VENDOR}/glfw/CMakeLists.txt")
    if(NOT EXISTS "${required_file}")
        message(FATAL_ERROR
            "Missing vendored dependency: ${required_file}\n"
            "See docs/BUILD_SETUP.md for the pinned versions and download URLs.")
    endif()
endforeach()

# ---------------------------------------------------------------------------
# GLFW: static library, no examples/tests/docs. Only the window, input and
# OpenGL context layer is linked into the wheel.
# ---------------------------------------------------------------------------
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
set(GLFW_LIBRARY_TYPE STATIC CACHE STRING "" FORCE)
set(GLFW_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(GLFW_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(GLFW_BUILD_DOCS OFF CACHE BOOL "" FORCE)
set(GLFW_INSTALL OFF CACHE BOOL "" FORCE)
# Linux v1 uses the X11/GLX path. The Wayland backend would add libwayland and
# xkbcommon to the wheel's system-library set for no benefit here.
set(GLFW_BUILD_X11 ON CACHE BOOL "" FORCE)
set(GLFW_BUILD_WAYLAND OFF CACHE BOOL "" FORCE)
add_subdirectory("${ARA_VENDOR}/glfw" "${CMAKE_BINARY_DIR}/glfw" EXCLUDE_FROM_ALL)

# manylinux whitelists the legacy libGL.so.1, not the GLVND libOpenGL.so.0.
# CMake's CMP0072 defaults to GLVND, so ask for the legacy GL library
# explicitly on Linux; otherwise a wheel built in the container cannot be
# loaded on a stock Ubuntu runner.
if(UNIX AND NOT APPLE)
    set(OpenGL_GL_PREFERENCE LEGACY)
endif()
find_package(OpenGL REQUIRED)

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
    "${ARA_VENDOR}/imgui/backends/imgui_impl_glfw.cpp"
    "${ARA_VENDOR}/imgui/backends/imgui_impl_opengl3.cpp"
)

target_compile_features(ara_imgui PRIVATE cxx_std_17)

target_link_libraries(ara_imgui PRIVATE glfw OpenGL::GL)

# The wheel must not depend on MinGW runtime DLLs. MSVC static CRT is set
# below; these flags do the same for the MinGW toolchain.
if(MINGW)
    target_link_options(ara_imgui PRIVATE
        -static-libgcc
        -static-libstdc++
        -static
    )
elseif(UNIX AND NOT APPLE AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    # manylinux images use GCC. The wheel must not require libstdc++ or
    # libgcc_s from the target system, both because the ABI version would vary
    # between distros and because the release contract forbids it.
    target_link_options(ara_imgui PRIVATE
        -static-libgcc
        -static-libstdc++
    )
endif()

# ``-I ${ARA_VENDOR}`` resolves the includes that cimgui.cpp/cimgui.h perform
# relative to their own directory ("./imgui/imgui.h",
# "./imgui/misc/freetype/imgui_freetype.h"): they fall back to the include path
# and land on ``vendor/imgui/...``. That avoids copying or symlinking the
# vendored imgui tree into ``vendor/cimgui/imgui`` (an empty git submodule).
target_include_directories(ara_imgui PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}"
    "${ARA_VENDOR}"
    "${ARA_VENDOR}/imgui"
    "${ARA_VENDOR}/imgui/backends"
    "${ARA_VENDOR}/cimgui"
    "${ARA_VENDOR}/glfw/include"
)

# Same option cimgui's own CMakeLists.txt uses. The public Ara_imgui surface
# does not rely on obsolete Dear ImGui entry points.
target_compile_definitions(ara_imgui PRIVATE
    IMGUI_DISABLE_OBSOLETE_FUNCTIONS=1
    IMGUI_USER_CONFIG="${CMAKE_CURRENT_SOURCE_DIR}/imconfig.h"
)

# macOS still ships OpenGL, but marks every entry point deprecated. The
# OpenGL3 backend is intentional in v1, and shim.cpp is built with -Werror, so
# silence the declarations Apple itself provides for this case.
if(APPLE)
    target_compile_definitions(ara_imgui PRIVATE GL_SILENCE_DEPRECATION)
endif()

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
