# Copyright (c) 2027 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
adx_qtpy.py — CircuitPython pin-mapping helper for ADX Carrier for QT Py (v1.0).

Conforms to ADX-BUS-SPEC-v5.0 & 8858 Form Factor v0.2.
Compatible with Adafruit QT Py series (RP2040, ESP32-S3, ESP32-S2, SAMD21, etc.).

Example:
    import adx_qtpy
    i2c = adx_qtpy.create_i2c()
    spi = adx_qtpy.create_spi()
    uart = adx_qtpy.create_uart(baudrate=115200)
"""

import board
import busio

# ADX-BUS v5.0 Logical Pin Definitions (P01 .. P11) -> Adafruit QT Py Pins
P01_AIN  = board.A0    # CN0101.2  / J0401.2  — Analog / GPIO
P02_CLK  = board.A1    # CN0101.4  / J0401.3  — Clock / GPIO
P03_DE   = board.A2    # CN0101.6  / J0401.4  — RS-485 DE / GPIO
P04_TX   = board.TX    # CN0101.7  / J0401.5  — UART TX
P05_RX   = board.RX    # CN0101.8  / J0401.6  — UART RX
P06_SCL  = board.SCL   # CN0101.9  / J0401.7  / J0301.4 (STEMMA QT) — I2C SCL
P07_SDA  = board.SDA   # CN0101.10 / J0401.8  / J0301.3 (STEMMA QT) — I2C SDA
P08_CS   = board.A3    # CN0101.12 / J0401.10 — SPI Chip Select
P09_MOSI = board.MOSI  # CN0101.13 / J0401.11 — SPI MOSI
P10_MISO = board.MISO  # CN0101.14 / J0401.12 — SPI MISO
P11_SCK  = board.SCK   # CN0101.15 / J0401.13 — SPI SCK

# Hardware Power Specifications (Informational Constants)
VBUS_PTC_HOLD_MA = 750
VBUS_USB_MAX_MA  = 500
VBUS_BUS_MAX_MA  = 350
LOGIC_VOLTAGE_V  = 3.3


def create_i2c(frequency: int = 400_000) -> busio.I2C:
    """Initialize ADX-BUS + Front STEMMA QT shared I2C bus (3.3V logic)."""
    return busio.I2C(P06_SCL, P07_SDA, frequency=frequency)


def create_spi() -> busio.SPI:
    """Initialize ADX-BUS SPI master bus (SCK=P11, MOSI=P09, MISO=P10)."""
    return busio.SPI(P11_SCK, MOSI=P09_MOSI, MISO=P10_MISO)


def create_uart(baudrate: int = 115_200, timeout: float = 0.1) -> busio.UART:
    """Initialize ADX-BUS UART (TX=P04, RX=P05)."""
    return busio.UART(P04_TX, P05_RX, baudrate=baudrate, timeout=timeout)
