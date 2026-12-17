/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * TI ADS131M04 Driver (SPI Mode 1: CPOL=0, CPHA=1; 24-bit words, 6-word frames)
 */

#include "ads131m04.h"

#include <string.h>
#include "hardware/clocks.h"
#include "hardware/gpio.h"
#include "hardware/pwm.h"
#include "hardware/spi.h"
#include "pico/stdlib.h"

#define ADS_SPI_INST    spi0
#define ADS_SPI_BAUD_HZ 4000000u  /* 4 MHz SCLK (well within 25 MHz spec) */
#define ADS_FRAME_BYTES 18u       /* 6 words * 3 bytes (24-bit default word length) */

static inline int32_t sign_extend_24(uint32_t u24) {
    if (u24 & 0x800000u) {
        return (int32_t)(u24 | 0xFF000000u);
    }
    return (int32_t)(u24 & 0x00FFFFFFu);
}

static uint32_t start_clkin_pwm(uint32_t target_hz) {
    gpio_set_function(PIN_ADC_CLKIN, GPIO_FUNC_PWM);
    uint slice = pwm_gpio_to_slice_num(PIN_ADC_CLKIN);
    uint chan  = pwm_gpio_to_channel(PIN_ADC_CLKIN);

    uint32_t sys_hz = clock_get_hz(clk_sys);
    /* Aim for ~50% duty cycle with integer divider */
    uint32_t period = (sys_hz + (target_hz / 2u)) / target_hz;
    if (period < 2u) period = 2u;

    pwm_config cfg = pwm_get_default_config();
    pwm_config_set_clkdiv(&cfg, 1.0f);
    pwm_config_set_wrap(&cfg, (uint16_t)(period - 1u));
    pwm_init(slice, &cfg, false);
    pwm_set_chan_level(slice, chan, (uint16_t)(period / 2u));
    pwm_set_enabled(slice, true);

    return sys_hz / period;
}

static void spi_xfer_frame(const uint8_t tx[ADS_FRAME_BYTES], uint8_t rx[ADS_FRAME_BYTES]) {
    gpio_put(PIN_ADC_CS_N, 0);
    sleep_us(1);
    spi_write_read_blocking(ADS_SPI_INST, tx, rx, ADS_FRAME_BYTES);
    sleep_us(1);
    gpio_put(PIN_ADC_CS_N, 1);
    sleep_us(1);
}

static void pack_word16_msb(uint8_t *dst, uint16_t w) {
    dst[0] = (uint8_t)(w >> 8);
    dst[1] = (uint8_t)(w & 0xFFu);
    dst[2] = 0x00u;
}

static uint16_t unpack_word16_msb(const uint8_t *src) {
    return (uint16_t)(((uint16_t)src[0] << 8) | src[1]);
}

static int32_t unpack_ch24(const uint8_t *src) {
    uint32_t raw = ((uint32_t)src[0] << 16) | ((uint32_t)src[1] << 8) | (uint32_t)src[2];
    return sign_extend_24(raw);
}

uint16_t ads131m04_read_reg(uint8_t addr) {
    uint8_t tx[ADS_FRAME_BYTES];
    uint8_t rx[ADS_FRAME_BYTES];
    memset(tx, 0, sizeof(tx));

    /* RREG single register: 101a aaaa a000 0000 */
    uint16_t cmd = (uint16_t)(0xA000u | (((uint16_t)(addr & 0x3Fu)) << 7));
    pack_word16_msb(&tx[0], cmd);
    spi_xfer_frame(tx, rx);

    /* Response arrives in Word 0 of the following frame */
    memset(tx, 0, sizeof(tx));
    spi_xfer_frame(tx, rx);
    return unpack_word16_msb(&rx[0]);
}

bool ads131m04_write_reg(uint8_t addr, uint16_t val) {
    uint8_t tx[ADS_FRAME_BYTES];
    uint8_t rx[ADS_FRAME_BYTES];
    memset(tx, 0, sizeof(tx));

    /* WREG single register: 011a aaaa a000 0000, data in Word 1 */
    uint16_t cmd = (uint16_t)(0x6000u | (((uint16_t)(addr & 0x3Fu)) << 7));
    pack_word16_msb(&tx[0], cmd);
    pack_word16_msb(&tx[3], val);
    spi_xfer_frame(tx, rx);

    /* Read ACK in next frame: expected 010a aaaa a000 0000 */
    memset(tx, 0, sizeof(tx));
    spi_xfer_frame(tx, rx);
    uint16_t ack = unpack_word16_msb(&rx[0]);
    uint16_t expected = (uint16_t)(0x4000u | (((uint16_t)(addr & 0x3Fu)) << 7));
    return (ack == expected);
}

bool ads131m04_reset(ads131m04_state_t *st) {
    /* Hardware reset pulse: >= 2048 t_CLKIN (~1.0 ms @ 2.048 MHz) */
    gpio_put(PIN_ADC_RST_N, 0);
    sleep_ms(3);
    gpio_put(PIN_ADC_RST_N, 1);
    sleep_ms(5);

    /* Also send SPI RESET command and check 0xFF24 ack */
    uint8_t tx[ADS_FRAME_BYTES];
    uint8_t rx[ADS_FRAME_BYTES];
    memset(tx, 0, sizeof(tx));
    pack_word16_msb(&tx[0], ADS_CMD_RESET);
    spi_xfer_frame(tx, rx);
    sleep_ms(2);

    memset(tx, 0, sizeof(tx));
    spi_xfer_frame(tx, rx);

    st->id_reg     = ads131m04_read_reg(ADS_REG_ID);
    st->status_reg = ads131m04_read_reg(ADS_REG_STATUS);
    st->clock_reg  = ads131m04_read_reg(ADS_REG_CLOCK);
    st->gain_reg   = ads131m04_read_reg(ADS_REG_GAIN);
    st->ch0_gain_code = (uint8_t)(st->gain_reg & 0x07u);

    /* ADS131M04 ID upper byte must be 0x24 (CHANCNT = 4) */
    st->initialized = ((st->id_reg & 0xFF00u) == 0x2400u);
    return st->initialized;
}

bool ads131m04_init(ads131m04_state_t *st) {
    memset(st, 0, sizeof(*st));

    /* 1. Configure CS_N, RST_N, DRDY_N */
    gpio_init(PIN_ADC_CS_N);
    gpio_set_dir(PIN_ADC_CS_N, GPIO_OUT);
    gpio_put(PIN_ADC_CS_N, 1);

    gpio_init(PIN_ADC_RST_N);
    gpio_set_dir(PIN_ADC_RST_N, GPIO_OUT);
    gpio_put(PIN_ADC_RST_N, 1);

    gpio_init(PIN_ADC_DRDY_N);
    gpio_set_dir(PIN_ADC_DRDY_N, GPIO_IN);
    gpio_pull_up(PIN_ADC_DRDY_N);

    /* 2. Start 2.048 MHz CLKIN on GPIO8 */
    st->clkin_hz = start_clkin_pwm(2048000u);
    sleep_ms(2);

    /* 3. Configure SPI0 in Mode 1 (CPOL=0, CPHA=1) */
    spi_init(ADS_SPI_INST, ADS_SPI_BAUD_HZ);
    spi_set_format(ADS_SPI_INST, 8, SPI_CPOL_0, SPI_CPHA_1, SPI_MSB_FIRST);
    gpio_set_function(PIN_ADC_MISO, GPIO_FUNC_SPI);
    gpio_set_function(PIN_ADC_SCK,  GPIO_FUNC_SPI);
    gpio_set_function(PIN_ADC_MOSI, GPIO_FUNC_SPI);

    /* 4. Reset and verify ID */
    if (!ads131m04_reset(st)) {
        return false;
    }

    /*
     * Configure CLOCK register (0x03):
     *   CH0..CH2 enabled, CH3 disabled (or all 4 enabled: 0x0Fxx)
     *   OSR = 1024 (bits 4:2 = 011b -> 1000 SPS @ 2.048 MHz CLKIN)
     *   PWR = High-Resolution (bits 1:0 = 10b)
     *   => 0x0F0E (default reset value)
     */
    ads131m04_write_reg(ADS_REG_CLOCK, 0x0F0Eu);
    /* Default CH0 Gain = 2 (±600 mV FSR => ±60.48 V), CH1/CH2 Gain = 1 (±1.200 V FSR) */
    ads131m04_set_ch0_gain(st, 1u);

    st->clock_reg = ads131m04_read_reg(ADS_REG_CLOCK);
    st->gain_reg  = ads131m04_read_reg(ADS_REG_GAIN);
    return st->initialized;
}

bool ads131m04_set_ch0_gain(ads131m04_state_t *st, uint8_t gain_code) {
    if (gain_code > 7u) gain_code = 7u;
    uint16_t val = (uint16_t)(gain_code & 0x07u); /* CH1=1x, CH2=1x, CH3=1x */
    bool ok = ads131m04_write_reg(ADS_REG_GAIN, val);
    if (ok) {
        st->ch0_gain_code = gain_code;
        st->gain_reg = val;
    }
    return ok;
}

bool ads131m04_drdy_asserted(void) {
    return (gpio_get(PIN_ADC_DRDY_N) == 0);
}

bool ads131m04_read_frame(ads131m04_frame_t *out, uint32_t timeout_us) {
    memset(out, 0, sizeof(*out));

    absolute_time_t deadline = make_timeout_time_us(timeout_us);
    /* Wait for DRDY_N low */
    while (gpio_get(PIN_ADC_DRDY_N) != 0) {
        if (time_reached(deadline)) {
            return false;
        }
        tight_loop_contents();
    }

    uint8_t tx[ADS_FRAME_BYTES];
    uint8_t rx[ADS_FRAME_BYTES];
    memset(tx, 0, sizeof(tx));
    spi_xfer_frame(tx, rx);

    out->status = unpack_word16_msb(&rx[0]);
    out->ch[0]  = unpack_ch24(&rx[3]);
    out->ch[1]  = unpack_ch24(&rx[6]);
    out->ch[2]  = unpack_ch24(&rx[9]);
    out->ch[3]  = unpack_ch24(&rx[12]);
    out->crc    = unpack_word16_msb(&rx[15]);
    out->valid  = true;
    return true;
}

double ads131m04_counts_to_volts(int32_t counts, uint8_t gain_code) {
    double gain = (double)(1u << (gain_code & 0x07u));
    return ((double)counts / ADS_FULL_SCALE) * (ADS_VREF_VOLTS / gain);
}

uint32_t ads131m04_measure_drdy_hz(uint32_t window_ms) {
    if (window_ms == 0) return 0;
    uint32_t edges = 0;
    bool prev = gpio_get(PIN_ADC_DRDY_N);
    absolute_time_t end = make_timeout_time_ms(window_ms);
    while (!time_reached(end)) {
        bool cur = gpio_get(PIN_ADC_DRDY_N);
        if (prev && !cur) {
            edges++;
        }
        prev = cur;
    }
    return (edges * 1000u) / window_ms;
}
