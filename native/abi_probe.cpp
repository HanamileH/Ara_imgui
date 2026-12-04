// ABI probe for the Python ctypes tests.
//
// It prints the real C++ layout of the structs Ara_imgui exposes to Python as
// JSON on stdout. tests/test_generated_abi.py compares the values with the
// generated ``_generated/structs.py`` classes, so any mismatch between the
// compiler configuration and the generated ctypes definitions fails loudly.
//
// The field list is intentionally explicit: it is the documented ABI surface
// (ImVec2, ImGuiIO, ImGuiStyle, ImDrawData, ImDrawList, ImGuiViewport,
// ImGuiInputTextCallbackData). Extend it when a new struct becomes public.

#include "imgui.h"

#include <cstddef>
#include <cstdio>
#include <initializer_list>
#include <string>
#include <vector>

namespace {

struct FieldProbe {
    const char* name;
    size_t offset;
};

struct StructProbe {
    const char* name;
    size_t size;
    size_t align;
    std::initializer_list<FieldProbe> fields;
};

std::string render(const StructProbe& probe) {
    std::string out = "  \"";
    out += probe.name;
    out += "\": {\"size\": " + std::to_string(probe.size);
    out += ", \"align\": " + std::to_string(probe.align);
    out += ", \"offsets\": {";

    bool first = true;
    for (const FieldProbe& field : probe.fields) {
        if (!first) {
            out += ", ";
        }
        first = false;
        out += "\"";
        out += field.name;
        out += "\": " + std::to_string(field.offset);
    }

    out += "}}";
    return out;
}

}  // namespace

#define ARA_FIELD(struct_type, member) \
    FieldProbe { #member, offsetof(struct_type, member) }

int main() {
    const StructProbe probes[] = {
        {"ImVec2", sizeof(ImVec2), alignof(ImVec2),
         {ARA_FIELD(ImVec2, x), ARA_FIELD(ImVec2, y)}},

        {"ImGuiStyle", sizeof(ImGuiStyle), alignof(ImGuiStyle),
         {ARA_FIELD(ImGuiStyle, Alpha),
          ARA_FIELD(ImGuiStyle, WindowPadding),
          ARA_FIELD(ImGuiStyle, WindowRounding),
          ARA_FIELD(ImGuiStyle, FramePadding),
          ARA_FIELD(ImGuiStyle, ItemSpacing),
          ARA_FIELD(ImGuiStyle, ScrollbarSize),
          ARA_FIELD(ImGuiStyle, GrabMinSize),
          ARA_FIELD(ImGuiStyle, WindowMenuButtonPosition),
          ARA_FIELD(ImGuiStyle, Colors)}},

        {"ImGuiIO", sizeof(ImGuiIO), alignof(ImGuiIO),
         {ARA_FIELD(ImGuiIO, ConfigFlags),
          ARA_FIELD(ImGuiIO, BackendFlags),
          ARA_FIELD(ImGuiIO, DisplaySize),
          ARA_FIELD(ImGuiIO, DeltaTime),
          ARA_FIELD(ImGuiIO, IniFilename),
          ARA_FIELD(ImGuiIO, Fonts),
          ARA_FIELD(ImGuiIO, FontDefault),
          ARA_FIELD(ImGuiIO, MousePos),
          ARA_FIELD(ImGuiIO, WantCaptureMouse),
          ARA_FIELD(ImGuiIO, KeysData),
          ARA_FIELD(ImGuiIO, InputQueueCharacters)}},

        {"ImDrawData", sizeof(ImDrawData), alignof(ImDrawData),
         {ARA_FIELD(ImDrawData, Valid),
          ARA_FIELD(ImDrawData, CmdLists),
          ARA_FIELD(ImDrawData, DisplayPos),
          ARA_FIELD(ImDrawData, DisplaySize)}},

        {"ImDrawList", sizeof(ImDrawList), alignof(ImDrawList),
         {ARA_FIELD(ImDrawList, CmdBuffer),
          ARA_FIELD(ImDrawList, IdxBuffer),
          ARA_FIELD(ImDrawList, VtxBuffer),
          ARA_FIELD(ImDrawList, Flags)}},

        {"ImGuiViewport", sizeof(ImGuiViewport), alignof(ImGuiViewport),
         {ARA_FIELD(ImGuiViewport, ID),
          ARA_FIELD(ImGuiViewport, Pos),
          ARA_FIELD(ImGuiViewport, Size),
          ARA_FIELD(ImGuiViewport, DpiScale)}},

        {"ImGuiInputTextCallbackData", sizeof(ImGuiInputTextCallbackData),
         alignof(ImGuiInputTextCallbackData),
         {ARA_FIELD(ImGuiInputTextCallbackData, EventFlag),
          ARA_FIELD(ImGuiInputTextCallbackData, Buf),
          ARA_FIELD(ImGuiInputTextCallbackData, BufTextLen),
          ARA_FIELD(ImGuiInputTextCallbackData, SelectionStart)}},
    };

    std::string output = "{\n";
    bool first = true;
    for (const StructProbe& probe : probes) {
        if (!first) {
            output += ",\n";
        }
        first = false;
        output += render(probe);
    }
    output += "\n}\n";

    std::fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
