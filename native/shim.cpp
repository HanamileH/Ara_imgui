// Ara_imgui C shim.
//
// This translation unit owns everything that must be expressed in C++ but is
// exposed to Python through a plain C ABI: the context lifecycle, the error
// channel, and (later) the GLFW/OpenGL runner. cimgui already exports the
// widget API as ``extern "C"``; those functions are compiled into this same
// library, so Python only ever loads one binary.
//
// Rules enforced here:
//   * no C++ type, exception or std::string crosses the ABI boundary;
//   * failures are reported with a ``false``/``nullptr`` result plus a
//     human-readable message from ``ara_last_error()``.

#include "imgui.h"

#include <exception>
#include <string>

#if defined(_WIN32)
#    define ARA_API extern "C" __declspec(dllexport)
#else
#    define ARA_API extern "C" __attribute__((visibility("default")))
#endif

namespace {

thread_local std::string g_last_error;

void set_error(const char* message) {
    try {
        g_last_error = message != nullptr ? message : "";
    } catch (...) {
        // A failing string allocation must not escape the ABI boundary. The
        // old message is dropped; the caller still gets a failure result.
        g_last_error.clear();
    }
}

void clear_error() {
    g_last_error.clear();
}

bool require_context() {
    if (ImGui::GetCurrentContext() == nullptr) {
        set_error("no Dear ImGui context is current; call ara_create_context() first");
        return false;
    }
    return true;
}

}  // namespace

ARA_API const char* ara_version(void) {
    return ImGui::GetVersion();
}

ARA_API const char* ara_last_error(void) {
    return g_last_error.c_str();
}

ARA_API void ara_clear_error(void) {
    g_last_error.clear();
}

ARA_API void* ara_create_context(void) {
    try {
        ImGuiContext* context = ImGui::CreateContext();
        if (context == nullptr) {
            set_error("ImGui::CreateContext() returned null");
            return nullptr;
        }

        // Headless tests and embedded runs must not write imgui.ini into the
        // current directory. The windowed runner installs its own settings.
        ImGui::GetIO().IniFilename = nullptr;

        clear_error();
        return context;
    } catch (const std::exception& error) {
        set_error(error.what());
        return nullptr;
    } catch (...) {
        set_error("unknown exception in ara_create_context()");
        return nullptr;
    }
}

ARA_API void ara_destroy_context(void* context) {
    if (context == nullptr) {
        return;
    }

    try {
        ImGui::DestroyContext(static_cast<ImGuiContext*>(context));
        clear_error();
    } catch (const std::exception& error) {
        set_error(error.what());
    } catch (...) {
        set_error("unknown exception in ara_destroy_context()");
    }
}

ARA_API bool ara_new_frame_headless(float width, float height, float delta_time) {
    if (!require_context()) {
        return false;
    }

    if (!(width > 0.0f) || !(height > 0.0f)) {
        set_error("ara_new_frame_headless() requires a positive display size");
        return false;
    }

    if (!(delta_time > 0.0f)) {
        set_error("ara_new_frame_headless() requires a positive delta time");
        return false;
    }

    ImGuiIO& io = ImGui::GetIO();
    io.DisplaySize = ImVec2(width, height);
    io.DeltaTime = delta_time;

    // Headless mode has no renderer backend. Declaring texture support keeps
    // Dear ImGui from rejecting the frame ("font atlas is not built") and
    // makes it own the font texture data instead of waiting for a backend
    // upload. The draw data is never submitted anywhere.
    io.BackendFlags |= ImGuiBackendFlags_RendererHasTextures;

    try {
        ImGui::NewFrame();
        clear_error();
        return true;
    } catch (const std::exception& error) {
        set_error(error.what());
        return false;
    } catch (...) {
        set_error("unknown exception in ara_new_frame_headless()");
        return false;
    }
}

ARA_API bool ara_render(void) {
    if (!require_context()) {
        return false;
    }

    try {
        ImGui::Render();
        clear_error();
        return true;
    } catch (const std::exception& error) {
        set_error(error.what());
        return false;
    } catch (...) {
        set_error("unknown exception in ara_render()");
        return false;
    }
}

ARA_API int ara_draw_list_count(void) {
    if (!require_context()) {
        return -1;
    }

    const ImDrawData* draw_data = ImGui::GetDrawData();
    if (draw_data == nullptr || !draw_data->Valid) {
        set_error("ara_draw_list_count() requires a rendered frame");
        return -1;
    }
    return draw_data->CmdLists.Size;
}
