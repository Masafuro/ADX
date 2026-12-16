# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT

MCU := attiny1616
AVR_BIN_DX := $(HOME)/.arduino15/packages/DxCore/tools/avr-gcc/7.3.0-atmel3.6.1-azduino7b1/bin
AVR_CC := $(if $(wildcard $(AVR_BIN_DX)/avr-gcc),$(AVR_BIN_DX)/avr-gcc,avr-gcc)
AVR_OBJCOPY := $(if $(wildcard $(AVR_BIN_DX)/avr-objcopy),$(AVR_BIN_DX)/avr-objcopy,avr-objcopy)
AVR_SIZE := $(if $(wildcard $(AVR_BIN_DX)/avr-size),$(AVR_BIN_DX)/avr-size,avr-size)

CFLAGS := -mmcu=$(MCU) -Os -Wall -Wextra -ffunction-sections -fdata-sections -Wl,--gc-sections

FW_ELF := fw/core_u_mcp_fw.elf
FW_HEX := fw/core_u_mcp_fw.hex

SAMPLE_ELFS := samples/demo_beacon.elf samples/demo_hang_test.elf
SAMPLE_HEXS := samples/demo_beacon.hex samples/demo_hang_test.hex

.PHONY: all build samples size test clean

all: build samples size

build: $(FW_HEX)

samples: $(SAMPLE_HEXS)

%.elf: %.c
	$(AVR_CC) $(CFLAGS) $< -o $@

%.hex: %.elf
	$(AVR_OBJCOPY) -O ihex -R .eeprom $< $@

size: $(FW_ELF) $(SAMPLE_ELFS)
	$(AVR_SIZE) -C --mcu=$(MCU) $(FW_ELF)
	$(AVR_SIZE) $(SAMPLE_ELFS)

test:
	python3 server/core_u_mcp_server.py --mock --self-test
	python3 server/test_bridge_loopback.py

clean:
	rm -f $(FW_ELF) $(FW_HEX) $(SAMPLE_ELFS) $(SAMPLE_HEXS)
