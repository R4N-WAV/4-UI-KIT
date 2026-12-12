# Headless snapshot app for the four_ui JUCE module: renders reference/juce_compare/cases.json to PNG + JSON boxes.
# cmake -B build -DFOUR_JUCE_DIR=<JUCE 8.0.8 checkout>   (without it, JUCE 8.0.8 is fetched from GitHub)
cmake_minimum_required (VERSION 3.22)
project (four_ui_snapshot VERSION 1.0.0)
set (CMAKE_CXX_STANDARD 17)

if (FOUR_JUCE_DIR)
    add_subdirectory (${FOUR_JUCE_DIR} juce_build)
else ()
    include (FetchContent)
    FetchContent_Declare (JUCE GIT_REPOSITORY https://github.com/juce-framework/JUCE.git GIT_TAG 8.0.8 GIT_SHALLOW ON)
    FetchContent_MakeAvailable (JUCE)
endif ()

juce_add_module (${CMAKE_CURRENT_SOURCE_DIR}/../four_ui)

juce_add_console_app (four_ui_snapshot PRODUCT_NAME "four_ui_snapshot")
target_sources (four_ui_snapshot PRIVATE Main.cpp Behaviour.cpp)
target_compile_definitions (four_ui_snapshot PRIVATE JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0 JUCE_PLUGINHOST_VST3=0 JUCE_PLUGINHOST_LADSPA=0 JUCE_MODAL_LOOPS_PERMITTED=1)
target_link_libraries (four_ui_snapshot PRIVATE four_ui juce::juce_gui_basics juce::juce_audio_processors
                       PUBLIC juce::juce_recommended_config_flags juce::juce_recommended_warning_flags)
