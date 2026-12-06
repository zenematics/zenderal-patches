# Zenderal rebuild of Skyrim Vanity System (PenguinToast, GPL-3.0) at v1.4.10 = 9f9514f = Nexus 1.4.10,
# against CommonLibSSE-NG 11.0.0 for SE 1.5.97 + AE incl. 1.7.104 (Address Library v5).
# Mirrors ../xmake.lua; only the CommonLib source, runtime flags and Address Library declaration differ.
cmake_minimum_required(VERSION 3.21)
project(SkyrimVanitySystem VERSION 1.4.10 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

set(ENABLE_SKYRIM_SE ON CACHE BOOL "" FORCE)
set(ENABLE_SKYRIM_AE ON CACHE BOOL "" FORCE)
set(ENABLE_SKYRIM_VR OFF CACHE BOOL "" FORCE)
set(BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(SKSE_SUPPORT_XBYAK ON CACHE BOOL "" FORCE)
set(SKSE_SUPPORT_PATCH_SAFETY OFF CACHE BOOL "" FORCE)
add_subdirectory("${CMAKE_CURRENT_SOURCE_DIR}/../../../CommonLibNG" CommonLibNG EXCLUDE_FROM_ALL)
include("${CMAKE_CURRENT_SOURCE_DIR}/../../../CommonLibNG/cmake/CommonLibSSE.cmake")

set(IMGUI ../lib/imgui)
file(GLOB_RECURSE sources CONFIGURE_DEPENDS ../src/*.cpp ../src/*.h)
list(APPEND sources ${IMGUI}/imgui.cpp ${IMGUI}/imgui_draw.cpp ${IMGUI}/imgui_tables.cpp ${IMGUI}/imgui_widgets.cpp
  ${IMGUI}/backends/imgui_impl_dx11.cpp ${IMGUI}/backends/imgui_impl_win32.cpp)

add_commonlibsse_plugin(${PROJECT_NAME} NAME "Skyrim Vanity System" AUTHOR "PenguinToast" USE_ADDRESS_LIBRARY SOURCES ${sources})
target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_23)
target_include_directories(${PROJECT_NAME} PRIVATE ../src ${IMGUI} ${IMGUI}/backends)
target_precompile_headers(${PROJECT_NAME} PRIVATE ../src/pch.h)
set_source_files_properties(${IMGUI}/imgui.cpp ${IMGUI}/imgui_draw.cpp ${IMGUI}/imgui_tables.cpp ${IMGUI}/imgui_widgets.cpp
  ${IMGUI}/backends/imgui_impl_dx11.cpp ${IMGUI}/backends/imgui_impl_win32.cpp PROPERTIES SKIP_PRECOMPILE_HEADERS ON)
target_compile_definitions(${PROJECT_NAME} PRIVATE NOMINMAX
  SVS_VERSION_MAJOR=1 SVS_VERSION_MINOR=4 SVS_VERSION_PATCH=10 SVS_VERSION_STRING="1.4.10")
target_link_libraries(${PROJECT_NAME} PRIVATE CommonLibSSE::CommonLibSSE d3d11 dxgi)

find_package(nlohmann_json CONFIG REQUIRED)
target_link_libraries(${PROJECT_NAME} PRIVATE nlohmann_json::nlohmann_json)
