# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT

MCU := attiny1616
AVR_BIN_DX := $(HOME)/.arduino15/packages/DxCore/tools/avr-gcc/7.3.0-atmel3.6.1-azduino7b1/bin
AVR_CC := $(if $(wildcard $(AVR_BIN_DX)/avr-gcc),$(AVR_BIN_DX)/avr-gcc,avr-gcc)
AVR_OBJCOPY := $(if $(wildcard $(AVR_BIN_DX)/avr-objcopy),$(AVR_BIN_DX)/avr-objcopy,avr-objcopy)
AVR_SIZE := $(if $(wildcard $(AVR_BIN_DX)/avr-size),$(AVR_BIN_DX)/avr-size,avr-size)

CFLAGS := -mmcu=$(MCU) -Os -Wall -Wextra -ffunction-sections -fdata-sections -Wl,--gc-sections

FW_SRC := fw/core_u_mcp_fw.c
FW_ELF := fw/core_u_mcp_fw.elf
FW_HEX := fw/core_u_mcp_fw.hex

.PHONY: all build size test clean

all: build size

build: $(FW_HEX)

$(FW_ELF): $(FW_SRC)
	$(AVR_CC) $(CFLAGS) $< -o $@

$(FW_HEX): $(FW_ELF)
	$(AVR_OBJCOPY) -O ihex -R .eeprom $< $@

size: $(FW_ELF)
	$(AVR_SIZE) -C --mcu=$(MCU) $<

test:
	python3 server/core_u_mcp_server.py --mock --self-test

clean:
	rm -f $(FW_ELF) $(FW_HEX)
