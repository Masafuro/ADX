cmake_minimum_required(VERSION 3.13)

if(NOT DEFINED ENV{PICO_SDK_PATH} AND NOT DEFINED PICO_SDK_PATH)
    set(PICO_SDK_PATH "/home/ubuntu/pico-sdk")
endif()

include(${PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(verso2_fw C CXX ASM)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

pico_sdk_init()

option(VERSO2_SIM "Build with simulated measurement source (for Pico bring-up)" ON)

add_executable(verso2_fw
    src/main.c
)

target_link_libraries(verso2_fw
    pico_stdlib
    hardware_pwm
    pico_bootrom
    m
)

if(VERSO2_SIM)
    target_compile_definitions(verso2_fw PRIVATE VERSO2_SIM=1)
else()
    target_compile_definitions(verso2_fw PRIVATE VERSO2_SIM=0)
endif()

# USB CDC-ACM primary interface (disable UART stdio to keep GPIO0/1 free for debug pads)
pico_enable_stdio_usb(verso2_fw 1)
pico_enable_stdio_uart(verso2_fw 0)

pico_add_extra_outputs(verso2_fw)
