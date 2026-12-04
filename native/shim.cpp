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
#include <GLFW/glfw3.h>
#include "imgui_impl_glfw.h"
#include "imgui_impl_opengl3.h"

#include <cstdio>
#include <exception>
#include <fstream>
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

void glfw_error_callback(int error_code, const char* description) {
    try {
        g_last_error = "GLFW error " + std::to_string(error_code) + ": " +
                       (description != nullptr ? description : "unknown error");
    } catch (...) {
        g_last_error.clear();
    }
}

bool font_file_exists(const char* path) {
    if (path == nullptr || *path == '\0') {
        return true;
    }

    std::ifstream file(path, std::ios::binary);
    return file.good();
}

bool setup_font(const char* font_path, float font_size) {
    ImGuiIO& io = ImGui::GetIO();
    const float base_size = font_size > 0.0f ? font_size : 18.0f;

    if (font_path != nullptr && *font_path != '\0') {
        if (!font_file_exists(font_path)) {
            set_error("font file does not exist or cannot be read");
            return false;
        }

        if (io.Fonts->AddFontFromFileTTF(font_path, base_size) == nullptr) {
            set_error("could not load the requested font file");
            return false;
        }
    } else {
        io.Fonts->AddFontDefault();
    }

    // In 1.92 the base size lives on the style; global DPI scaling is applied
    // separately through FontScaleDpi by ara_run().
    ImGui::GetStyle().FontSizeBase = base_size;
    return true;
}

struct RunnerResources {
    GLFWwindow* window = nullptr;
    bool glfw_initialized = false;
    bool imgui_context_created = false;
    bool glfw_backend_initialized = false;
    bool opengl_backend_initialized = false;

    ~RunnerResources() {
        if (opengl_backend_initialized) {
            ImGui_ImplOpenGL3_Shutdown();
        }
        if (glfw_backend_initialized) {
            ImGui_ImplGlfw_Shutdown();
        }
        if (imgui_context_created) {
            ImGui::DestroyContext();
        }
        if (window != nullptr) {
            glfwDestroyWindow(window);
        }
        if (glfw_initialized) {
            glfwTerminate();
        }
    }
};

}  // namespace

typedef int (*ara_frame_callback)(void* user_data);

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

        // ``ImGui::CreateContext`` leaves an existing context current, so a
        // second call would silently keep operating on the first one. Make
        // the newly created context current: ``create_context()`` is how the
        // Python side selects the context it is about to drive.
        ImGui::SetCurrentContext(context);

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

// Windowed runner.
//
// ``ara_run`` owns the GLFW window, the OpenGL context and the Dear ImGui
// context. The Python callback is invoked once per frame; a non-zero return
// value stops the loop (used both for "max frames reached" and for exception
// propagation, where the Python trampoline records the exception first).
//
// Return value: 0 on a clean shutdown, -1 on an initialization/runtime
// failure. A callback requesting stop is still a clean shutdown.
ARA_API int ara_run(
    const char* title,
    int width,
    int height,
    int visible,
    const char* font_path,
    float font_size,
    const char* ini_path,
    ara_frame_callback callback,
    void* user_data) {
    if (callback == nullptr) {
        set_error("ara_run() requires a frame callback");
        return -1;
    }
    if (width <= 0 || height <= 0) {
        set_error("ara_run() requires a positive window size");
        return -1;
    }
    if (ImGui::GetCurrentContext() != nullptr) {
        set_error(
            "ara_run() creates its own Dear ImGui context; destroy the current "
            "context first");
        return -1;
    }

    try {
        RunnerResources resources;

        glfwSetErrorCallback(glfw_error_callback);
        if (glfwInit() == GLFW_FALSE) {
            if (g_last_error.empty()) {
                set_error("glfwInit() failed");
            }
            return -1;
        }
        resources.glfw_initialized = true;

#if defined(__APPLE__)
        const char* glsl_version = "#version 150";
        glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3);
        glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 2);
        glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE);
#else
        const char* glsl_version = "#version 330";
        glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3);
        glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3);
#endif
        glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);
        glfwWindowHint(GLFW_VISIBLE, visible != 0 ? GLFW_TRUE : GLFW_FALSE);

        GLFWwindow* window = glfwCreateWindow(
            width, height, title != nullptr ? title : "Ara_imgui", nullptr,
            nullptr);
        if (window == nullptr) {
            if (g_last_error.empty()) {
                set_error("glfwCreateWindow() failed");
            }
            return -1;
        }
        resources.window = window;

        glfwMakeContextCurrent(window);
        glfwSwapInterval(1);

        ImGuiContext* context = ImGui::CreateContext();
        if (context == nullptr) {
            set_error("ImGui::CreateContext() returned null");
            return -1;
        }
        resources.imgui_context_created = true;

        ImGuiIO& io = ImGui::GetIO();
        io.IniFilename = ini_path;
        io.ConfigFlags |= ImGuiConfigFlags_DockingEnable;
        io.ConfigFlags &= ~ImGuiConfigFlags_ViewportsEnable;
        io.ConfigDpiScaleFonts = false;
        io.ConfigDpiScaleViewports = false;

        if (!setup_font(font_path, font_size)) {
            return -1;
        }

        // Scale both fonts and layout on high-DPI displays. The framebuffer
        // scale itself is handled by the GLFW backend.
        float dpi_scale = 1.0f;
        glfwGetWindowContentScale(window, &dpi_scale, nullptr);
        if (dpi_scale > 0.0f && dpi_scale != 1.0f) {
            ImGui::GetStyle().ScaleAllSizes(dpi_scale);
            ImGui::GetStyle().FontScaleDpi = dpi_scale;
        }

        if (!ImGui_ImplGlfw_InitForOpenGL(window, true)) {
            set_error("ImGui_ImplGlfw_InitForOpenGL() failed");
            return -1;
        }
        resources.glfw_backend_initialized = true;

        if (!ImGui_ImplOpenGL3_Init(glsl_version)) {
            set_error("ImGui_ImplOpenGL3_Init() failed");
            return -1;
        }
        resources.opengl_backend_initialized = true;

        while (glfwWindowShouldClose(window) == GLFW_FALSE) {
            glfwPollEvents();

            int framebuffer_width = 0;
            int framebuffer_height = 0;
            glfwGetFramebufferSize(
                window, &framebuffer_width, &framebuffer_height);
            if (framebuffer_width <= 0 || framebuffer_height <= 0) {
                glfwWaitEventsTimeout(0.1);
                continue;
            }

            ImGui_ImplOpenGL3_NewFrame();
            ImGui_ImplGlfw_NewFrame();
            ImGui::NewFrame();

            const int request = callback(user_data);

            ImGui::Render();
            glViewport(0, 0, framebuffer_width, framebuffer_height);
            glClearColor(0.12f, 0.12f, 0.12f, 1.0f);
            glClear(GL_COLOR_BUFFER_BIT);
            ImGui_ImplOpenGL3_RenderDrawData(ImGui::GetDrawData());
            glfwSwapBuffers(window);

            if (request != 0) {
                break;
            }
        }

        clear_error();
        return 0;
    } catch (const std::exception& error) {
        set_error(error.what());
        return -1;
    } catch (...) {
        set_error("unknown exception in ara_run()");
        return -1;
    }
}
