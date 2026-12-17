cmake_minimum_required(VERSION 3.13)

option(VERSO2_SIM "Build with simulated measurement source (for Pico RP2040 bring-up)" OFF)

if(NOT DEFINED PICO_BOARD)
    if(VERSO2_SIM)
        set(PICO_BOARD "pico" CACHE STRING "Target board")
    else()
        set(PICO_BOARD "verso2_rev1" CACHE STRING "Target board")
    endif()
endif()

set(PICO_BOARD_HEADER_DIRS "${CMAKE_CURRENT_LIST_DIR}/boards")

if(NOT DEFINED ENV{PICO_SDK_PATH} AND NOT DEFINED PICO_SDK_PATH)
    if(EXISTS "/home/ubuntu/pico-sdk-2")
        set(PICO_SDK_PATH "/home/ubuntu/pico-sdk-2")
    else()
        set(PICO_SDK_PATH "/home/ubuntu/pico-sdk")
    endif()
endif()

include(${PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(verso2_fw C CXX ASM)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

pico_sdk_init()

add_executable(verso2_fw
    src/main.c
    src/ads131m04.c
)

target_link_libraries(verso2_fw
    pico_stdlib
    pico_flash
    hardware_flash
    hardware_spi
    hardware_pwm
    hardware_watchdog
    hardware_clocks
    pico_bootrom
    m
)

if(VERSO2_SIM)
    target_compile_definitions(verso2_fw PRIVATE VERSO2_SIM=1)
else()
    target_compile_definitions(verso2_fw PRIVATE VERSO2_SIM=0)
endif()

# Enable 1200 bps touch -> automatic BOOTSEL entry for zero-touch UF2 flashing via verso2_bridge
target_compile_definitions(verso2_fw PRIVATE
    PICO_STDIO_USB_ENABLE_RESET_VIA_BAUD_RATE=1
    PICO_STDIO_USB_RESET_MAGIC_BAUD_RATE=1200
)

# USB CDC-ACM primary interface (keep GPIO0/1 free for debug pads)
pico_enable_stdio_usb(verso2_fw 1)
pico_enable_stdio_uart(verso2_fw 0)

pico_add_extra_outputs(verso2_fw)
