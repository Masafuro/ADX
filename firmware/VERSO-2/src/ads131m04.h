/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * TI ADS131M04 24-bit 4-ch Simultaneous Delta-Sigma ADC Driver for VERSO-2 Rev1.0
 */

#ifndef VERSO2_ADS131M04_H
#define VERSO2_ADS131M04_H

#include <stdbool.h>
#include <stdint.h>

/* VERSO-2 Rev1.0 GPIO Pin Assignments */
#define PIN_ADC_MISO    4u
#define PIN_ADC_CS_N    5u
#define PIN_ADC_SCK     6u
#define PIN_ADC_MOSI    7u
#define PIN_ADC_CLKIN   8u
#define PIN_ADC_DRDY_N  9u
#define PIN_ADC_RST_N   10u

/* ADS131M04 Register Map */
#define ADS_REG_ID      0x00u
#define ADS_REG_STATUS  0x01u
#define ADS_REG_MODE    0x02u
#define ADS_REG_CLOCK   0x03u
#define ADS_REG_GAIN    0x04u
#define ADS_REG_CFG     0x06u

/* ADS131M04 Commands */
#define ADS_CMD_NULL    0x0000u
#define ADS_CMD_RESET   0x0011u
#define ADS_CMD_STANDBY 0x0022u
#define ADS_CMD_WAKEUP  0x0033u

/* Internal Reference: 1.200 V */
#define ADS_VREF_VOLTS  1.200
#define ADS_FULL_SCALE  8388608.0 /* 2^23 */

typedef struct {
    uint16_t status;
    int32_t  ch[4];
    uint16_t crc;
    bool     valid;
} ads131m04_frame_t;

typedef struct {
    bool     initialized;
    uint16_t id_reg;
    uint16_t status_reg;
    uint16_t clock_reg;
    uint16_t gain_reg;
    uint8_t  ch0_gain_code; /* 0..7 => gain 1,2,4,8,16,32,64,128 */
    uint32_t clkin_hz;
} ads131m04_state_t;

bool ads131m04_init(ads131m04_state_t *st);
bool ads131m04_reset(ads131m04_state_t *st);
uint16_t ads131m04_read_reg(uint8_t addr);
bool ads131m04_write_reg(uint8_t addr, uint16_t val);
bool ads131m04_set_ch0_gain(ads131m04_state_t *st, uint8_t gain_code);
bool ads131m04_drdy_asserted(void);
bool ads131m04_read_frame(ads131m04_frame_t *out, uint32_t timeout_us);
double ads131m04_counts_to_volts(int32_t counts, uint8_t gain_code);
uint32_t ads131m04_measure_drdy_hz(uint32_t window_ms);

#endif /* VERSO2_ADS131M04_H */
