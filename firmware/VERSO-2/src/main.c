/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * VERSO-2 Firmware (v0.3 — RP2354A Rev1.0 Real Hardware + ADS131M04 + Flash Calibration)
 * Also remains buildable with -DVERSO2_SIM=1 for Pico RP2040 simulator compatibility.
 */

#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "hardware/clocks.h"
#include "hardware/flash.h"
#include "hardware/gpio.h"
#include "hardware/pwm.h"
#include "hardware/structs/watchdog.h"
#include "hardware/watchdog.h"
#include "pico/bootrom.h"
#include "pico/flash.h"
#include "pico/stdio_usb.h"
#include "pico/stdlib.h"

#include "ads131m04.h"

#define FW_VERSION "FW0.3"

#ifndef VERSO2_SIM
#define VERSO2_SIM 0
#endif

#if VERSO2_SIM
#define HW_VERSION "HW0"
#else
#define HW_VERSION "HW1"
#endif

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

/* VERSO-2 Rev1.0 Control / Local UX GPIOs */
#define PIN_OHM_EN       11u
#define PIN_OHM_RANGE_HI 12u
#define PIN_BUZZ_P       14u
#define PIN_BUZZ_N       15u
#define PIN_LED_STAT     16u
#define PIN_LED_ALERT    17u

/* Nominal BOM Divider / Reference Constants */
#define K_DIV_PATH_A       100.8      /* (499k + 499k + 10.0k) / 10.0k */
#define R_DIV_DEFAULT_OHM  1008000.0  /* 1.008 MOhm */
#define K_DIV_CH12         3.0        /* (20.0k + 10.0k) / 10.0k */
#define R_REF_LO_DEFAULT   1006.0     /* 1.00 kOhm 0.1% + ~6 Ohm SN74LVC1G3157 R_ON */
#define R_REF_HI_DEFAULT   300006.0   /* 300 kOhm 0.1% + ~6 Ohm SN74LVC1G3157 R_ON */
#define G2_GAIN_DEFAULT    1.0108     /* Theoretical ADS131M04 Gain=2 Zin compensation */
#define OHM_OV_LIMIT_V     3.5        /* Live over-voltage cutoff in OHM/CONT/DIODE */

/* Watchdog Auto-BOOTSEL Safety Net */
#define WDT_MAGIC        0x56324253u /* "V2BS" */
#define WDT_TIMEOUT_MS   4000u
#define WDT_CRASH_LIMIT  2u

/* Non-volatile Calibration Storage (last 4 KB sector of RP2354A 2MB Flash) */
#define CAL_MAGIC          0x56324341u /* "V2CA" */
#define CAL_SCHEMA_VER     1u
#define CAL_FLASH_OFFSET   (PICO_FLASH_SIZE_BYTES - FLASH_SECTOR_SIZE)

enum {
    CAL_BIT_ZERO   = (1u << 0),
    CAL_BIT_DCV_LO = (1u << 1),
    CAL_BIT_DCV_HI = (1u << 2),
    CAL_BIT_OHM_LO = (1u << 3),
    CAL_BIT_OHM_HI = (1u << 4)
};

typedef struct {
    uint32_t magic;
    uint16_t version;
    uint16_t cal_mask;
    double   off_g16_v;
    double   gain_g16;
    double   off_g2_v;
    double   gain_g2;
    double   ch1_to_ch2;
    double   r_ref_lo_ohm;
    double   r_ref_hi_ohm;
    double   r_div_ohm;
    uint32_t crc32;
} verso2_cal_t;

typedef enum {
    MODE_DCV = 0,
    MODE_ACV,
    MODE_OHM,
    MODE_CONT,
    MODE_DIODE
} verso_mode_t;

typedef enum {
    BUZZ_AUTO = 0,
    BUZZ_ON,
    BUZZ_OFF
} buzz_mode_t;

enum {
    FLAG_OL   = (1u << 0),
    FLAG_OV   = (1u << 1),
    FLAG_CONT = (1u << 2),
    FLAG_SIM  = (1u << 3)
};

static verso_mode_t g_mode = MODE_DCV;
static buzz_mode_t g_buzz_mode = BUZZ_AUTO;
static uint32_t g_rate_hz = 20;
static bool g_stream_enabled = true;
static float g_cont_threshold_ohm = 50.0f;

/* Active calibration record */
static verso2_cal_t g_cal;
static bool g_cal_loaded_from_flash = false;
static bool g_cal_dirty = false;

/* Hardware & diagnostics state */
static ads131m04_state_t g_adc;
static bool g_wdt_boot_flag = false;
static uint32_t g_wdt_crash_count = 0;
static bool g_ohm_en_state = false;
static bool g_ohm_range_hi_state = false;
static bool g_ohm_manual_override = false;
static bool g_led_manual_override = false;
static bool g_buzzer_on = false;
static uint32_t g_beep_until_ms = 0;

/* ---------------- Calibration Flash Storage (CRC32) ---------------- */

static uint32_t calc_crc32(const void *data, size_t len) {
    const uint8_t *p = (const uint8_t *)data;
    uint32_t crc = 0xFFFFFFFFu;
    for (size_t i = 0; i < len; i++) {
        crc ^= p[i];
        for (int b = 0; b < 8; b++) {
            uint32_t mask = -(crc & 1u);
            crc = (crc >> 1) ^ (0xEDB88320u & mask);
        }
    }
    return ~crc;
}

static uint32_t cal_compute_crc(const verso2_cal_t *c) {
    return calc_crc32(c, offsetof(verso2_cal_t, crc32));
}

static void cal_set_defaults(verso2_cal_t *c) {
    memset(c, 0, sizeof(*c));
    c->magic        = CAL_MAGIC;
    c->version      = CAL_SCHEMA_VER;
    c->cal_mask     = 0u;
    c->off_g16_v    = 0.0;
    c->gain_g16     = 1.0;
    c->off_g2_v     = 0.0;
    c->gain_g2      = G2_GAIN_DEFAULT;
    c->ch1_to_ch2   = 1.0;
    c->r_ref_lo_ohm = R_REF_LO_DEFAULT;
    c->r_ref_hi_ohm = R_REF_HI_DEFAULT;
    c->r_div_ohm    = R_DIV_DEFAULT_OHM;
    c->crc32        = cal_compute_crc(c);
}

static bool cal_validate(const verso2_cal_t *c) {
    if (c->magic != CAL_MAGIC || c->version != CAL_SCHEMA_VER) return false;
    if (c->crc32 != cal_compute_crc(c)) return false;
    if (!(c->gain_g16 > 0.80 && c->gain_g16 < 1.20)) return false;
    if (!(c->gain_g2 > 0.80 && c->gain_g2 < 1.20)) return false;
    if (!(c->ch1_to_ch2 > 0.90 && c->ch1_to_ch2 < 1.10)) return false;
    if (!(c->r_ref_lo_ohm > 800.0 && c->r_ref_lo_ohm < 1200.0)) return false;
    if (!(c->r_ref_hi_ohm > 240000.0 && c->r_ref_hi_ohm < 360000.0)) return false;
    if (!(c->r_div_ohm > 800000.0 && c->r_div_ohm < 1200000.0)) return false;
    return true;
}

static void cal_load_from_flash(void) {
    const verso2_cal_t *stored = (const verso2_cal_t *)(XIP_BASE + CAL_FLASH_OFFSET);
    verso2_cal_t tmp;
    memcpy(&tmp, stored, sizeof(tmp));
    if (cal_validate(&tmp)) {
        g_cal = tmp;
        g_cal_loaded_from_flash = true;
        g_cal_dirty = false;
    } else {
        cal_set_defaults(&g_cal);
        g_cal_loaded_from_flash = false;
        g_cal_dirty = false;
    }
}

static void flash_cal_write_worker(void *param) {
    const uint8_t *page_buf = (const uint8_t *)param;
    flash_range_erase(CAL_FLASH_OFFSET, FLASH_SECTOR_SIZE);
    flash_range_program(CAL_FLASH_OFFSET, page_buf, FLASH_PAGE_SIZE);
}

static bool cal_save_to_flash(void) {
    g_cal.magic   = CAL_MAGIC;
    g_cal.version = CAL_SCHEMA_VER;
    g_cal.crc32   = cal_compute_crc(&g_cal);

    uint8_t page_buf[FLASH_PAGE_SIZE];
    memset(page_buf, 0xFF, sizeof(page_buf));
    memcpy(page_buf, &g_cal, sizeof(g_cal));

    watchdog_update();
    int rc = flash_safe_execute(flash_cal_write_worker, page_buf, 500u);
    watchdog_update();
    if (rc != PICO_OK) {
        return false;
    }

    /* Verify read-back */
    const verso2_cal_t *stored = (const verso2_cal_t *)(XIP_BASE + CAL_FLASH_OFFSET);
    verso2_cal_t verify;
    memcpy(&verify, stored, sizeof(verify));
    if (!cal_validate(&verify) || verify.crc32 != g_cal.crc32) {
        return false;
    }
    g_cal_loaded_from_flash = true;
    g_cal_dirty = false;
    return true;
}

static inline double convert_ch0_to_vj1(double v0_adc, uint8_t gain_code) {
    double raw_vj1 = v0_adc * K_DIV_PATH_A;
    if (gain_code <= 2u) {
        return (raw_vj1 + g_cal.off_g2_v) * g_cal.gain_g2;
    }
    return (raw_vj1 + g_cal.off_g16_v) * g_cal.gain_g16;
}

/* ---------------- Local UX: Buzzer (4 kHz Differential PWM) & LEDs ---------------- */

static void buzzer_init(void) {
    gpio_init(PIN_BUZZ_P);
    gpio_init(PIN_BUZZ_N);
    gpio_set_dir(PIN_BUZZ_P, GPIO_OUT);
    gpio_set_dir(PIN_BUZZ_N, GPIO_OUT);
    gpio_put(PIN_BUZZ_P, 0);
    gpio_put(PIN_BUZZ_N, 0);
    g_buzzer_on = false;
}

static void buzzer_set(bool on) {
    if (on == g_buzzer_on) return;
    g_buzzer_on = on;

    uint slice = pwm_gpio_to_slice_num(PIN_BUZZ_P); /* GPIO14 & GPIO15 share PWM Slice 7 */
    if (!on) {
        pwm_set_enabled(slice, false);
        gpio_set_function(PIN_BUZZ_P, GPIO_FUNC_SIO);
        gpio_set_function(PIN_BUZZ_N, GPIO_FUNC_SIO);
        gpio_set_dir(PIN_BUZZ_P, GPIO_OUT);
        gpio_set_dir(PIN_BUZZ_N, GPIO_OUT);
        gpio_put(PIN_BUZZ_P, 0);
        gpio_put(PIN_BUZZ_N, 0);
        return;
    }

    gpio_set_function(PIN_BUZZ_P, GPIO_FUNC_PWM);
    gpio_set_function(PIN_BUZZ_N, GPIO_FUNC_PWM);

    uint32_t sys_hz = clock_get_hz(clk_sys);
    float clkdiv = 10.0f;
    uint32_t wrap = (uint32_t)((double)sys_hz / ((double)clkdiv * 4000.0)) - 1u;
    if (wrap > 65535u) wrap = 65535u;

    pwm_config cfg = pwm_get_default_config();
    pwm_config_set_clkdiv(&cfg, clkdiv);
    pwm_config_set_wrap(&cfg, (uint16_t)wrap);
    pwm_init(slice, &cfg, false);
    pwm_set_output_polarity(slice, false, true);
    pwm_set_both_levels(slice, (uint16_t)(wrap / 2u), (uint16_t)(wrap / 2u));
    pwm_set_enabled(slice, true);
}

static void leds_init(void) {
    gpio_init(PIN_LED_STAT);
    gpio_set_dir(PIN_LED_STAT, GPIO_OUT);
    gpio_put(PIN_LED_STAT, 0);

    gpio_init(PIN_LED_ALERT);
    gpio_set_dir(PIN_LED_ALERT, GPIO_OUT);
    gpio_put(PIN_LED_ALERT, 0);
}

static void ohm_ctrl_init(void) {
    gpio_init(PIN_OHM_EN);
    gpio_set_dir(PIN_OHM_EN, GPIO_OUT);
    gpio_put(PIN_OHM_EN, 0);

    gpio_init(PIN_OHM_RANGE_HI);
    gpio_set_dir(PIN_OHM_RANGE_HI, GPIO_OUT);
    gpio_put(PIN_OHM_RANGE_HI, 0);

    g_ohm_en_state = false;
    g_ohm_range_hi_state = false;
}

static void ohm_set_hardware(bool en, bool range_hi) {
    g_ohm_en_state = en;
    g_ohm_range_hi_state = range_hi;
    gpio_put(PIN_OHM_EN, en ? 1 : 0);
    gpio_put(PIN_OHM_RANGE_HI, range_hi ? 1 : 0);
}

/* ---------------- Utility & Protocol Helpers ---------------- */

static const char *mode_to_str(verso_mode_t m) {
    switch (m) {
        case MODE_DCV:   return "DCV";
        case MODE_ACV:   return "ACV";
        case MODE_OHM:   return "OHM";
        case MODE_CONT:  return "CONT";
        case MODE_DIODE: return "DIODE";
        default:         return "DCV";
    }
}

static const char *buzz_to_str(buzz_mode_t b) {
    switch (b) {
        case BUZZ_AUTO: return "AUTO";
        case BUZZ_ON:   return "ON";
        case BUZZ_OFF:  return "OFF";
        default:        return "AUTO";
    }
}

static void str_to_upper(char *s) {
    for (; *s; ++s) {
        *s = (char)toupper((unsigned char)*s);
    }
}

static void apply_mode_afe(verso_mode_t m) {
    g_ohm_manual_override = false;
    buzzer_set(false);
    if (!g_led_manual_override) {
        gpio_put(PIN_LED_ALERT, 0);
    }
#if !VERSO2_SIM
    switch (m) {
        case MODE_DCV:
        case MODE_ACV:
            ohm_set_hardware(false, false);
            if (g_adc.initialized) {
                ads131m04_set_ch0_gain(&g_adc, 1u); /* Gain=2 (±60V) */
            }
            break;
        case MODE_OHM:
        case MODE_CONT:
            ohm_set_hardware(true, false); /* Start on R_REF_LO (1k) */
            if (g_adc.initialized) {
                ads131m04_set_ch0_gain(&g_adc, 4u); /* Gain=16 (±7.5V) */
            }
            break;
        case MODE_DIODE:
            ohm_set_hardware(true, false);
            if (g_adc.initialized) {
                ads131m04_set_ch0_gain(&g_adc, 4u);
            }
            break;
    }
    sleep_ms(3);
#else
    (void)m;
#endif
}

static void print_cal(void) {
    printf("OK,CAL,SRC=%s,DIRTY=%d,MASK=0x%02X,OFF16=%.6f,G16=%.6f,OFF2=%.6f,G2=%.6f,CH12=%.6f,RLO=%.2f,RHI=%.2f,RDIV=%.1f\n",
           g_cal_loaded_from_flash ? "FLASH" : "DEFAULT",
           g_cal_dirty ? 1 : 0,
           (unsigned)g_cal.cal_mask,
           g_cal.off_g16_v, g_cal.gain_g16,
           g_cal.off_g2_v, g_cal.gain_g2,
           g_cal.ch1_to_ch2,
           g_cal.r_ref_lo_ohm, g_cal.r_ref_hi_ohm, g_cal.r_div_ohm);
}

#if !VERSO2_SIM
static bool read_raw_avg_adc(int n_discard, int n_avg, double *v0, double *v1, double *v2) {
    ads131m04_frame_t fr;
    for (int i = 0; i < n_discard; i++) {
        ads131m04_read_frame(&fr, 5000);
    }
    double s0 = 0.0, s1 = 0.0, s2 = 0.0;
    for (int i = 0; i < n_avg; i++) {
        if (!ads131m04_read_frame(&fr, 5000)) return false;
        s0 += ads131m04_counts_to_volts(fr.ch[0], g_adc.ch0_gain_code);
        s1 += ads131m04_counts_to_volts(fr.ch[1], 0u);
        s2 += ads131m04_counts_to_volts(fr.ch[2], 0u);
        watchdog_update();
    }
    double inv = 1.0 / (double)n_avg;
    *v0 = s0 * inv;
    *v1 = s1 * inv;
    *v2 = s2 * inv;
    return true;
}

static void handle_cal_zero(void) {
    if (!g_adc.initialized) {
        printf("ERR,ADC_NOT_READY\n");
        return;
    }
    ohm_set_hardware(false, false);
    ads131m04_set_ch0_gain(&g_adc, 4u); /* Gain=16 */
    sleep_ms(15);

    double v0_16 = 0, v1 = 0, v2 = 0;
    if (!read_raw_avg_adc(4, 32, &v0_16, &v1, &v2)) {
        apply_mode_afe(g_mode);
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }
    double raw_vj1_16 = v0_16 * K_DIV_PATH_A;
    if (fabs(raw_vj1_16) > 0.20) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_NOT_SHORTED,VJ1=%.4f\n", raw_vj1_16);
        return;
    }

    ads131m04_set_ch0_gain(&g_adc, 1u); /* Gain=2 */
    sleep_ms(15);
    double v0_2 = 0, v1_b = 0, v2_b = 0;
    if (!read_raw_avg_adc(4, 32, &v0_2, &v1_b, &v2_b)) {
        apply_mode_afe(g_mode);
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }
    double raw_vj1_2 = v0_2 * K_DIV_PATH_A;
    if (fabs(raw_vj1_2) > 0.30) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_OUT_OF_RANGE,RAW2=%.4f\n", raw_vj1_2);
        return;
    }

    double ratio = (v1 > 0.5 && v2 > 0.5) ? (v2 / v1) : 1.0;
    if (ratio < 0.95 || ratio > 1.05) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_CH12_RANGE,RATIO=%.6f\n", ratio);
        return;
    }

    g_cal.off_g16_v  = -raw_vj1_16;
    g_cal.off_g2_v   = -raw_vj1_2;
    g_cal.ch1_to_ch2 = ratio;
    g_cal.cal_mask  |= CAL_BIT_ZERO;
    g_cal_dirty      = true;

    apply_mode_afe(g_mode);
    printf("OK,CAL_ZERO,OFF16=%.6f,OFF2=%.6f,CH12=%.6f\n",
           g_cal.off_g16_v, g_cal.off_g2_v, g_cal.ch1_to_ch2);
}

static void handle_cal_v(double ref_v) {
    if (!g_adc.initialized) {
        printf("ERR,ADC_NOT_READY\n");
        return;
    }
    double aref = fabs(ref_v);
    if (aref < 1.0 || aref > 55.0) {
        printf("ERR,BAD_REF_V\n");
        return;
    }

    bool is_hi = (aref >= 7.0);
    ohm_set_hardware(false, false);
    ads131m04_set_ch0_gain(&g_adc, is_hi ? 1u : 4u);
    sleep_ms(15);

    double v0 = 0, v1 = 0, v2 = 0;
    if (!read_raw_avg_adc(4, 32, &v0, &v1, &v2)) {
        apply_mode_afe(g_mode);
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }

    double base = v0 * K_DIV_PATH_A + (is_hi ? g_cal.off_g2_v : g_cal.off_g16_v);
    if (fabs(base) < 0.5 || (base * ref_v) < 0.0) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_POLARITY_OR_OPEN,MEAS=%.4f\n", base);
        return;
    }

    double new_gain = ref_v / base;
    if (new_gain < 0.85 || new_gain > 1.15) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_OUT_OF_RANGE,GAIN=%.6f,MEAS=%.4f\n", new_gain, base);
        return;
    }

    if (is_hi) {
        g_cal.gain_g2   = new_gain;
        g_cal.cal_mask |= CAL_BIT_DCV_HI;
    } else {
        g_cal.gain_g16  = new_gain;
        g_cal.cal_mask |= CAL_BIT_DCV_LO;
    }
    g_cal_dirty = true;

    apply_mode_afe(g_mode);
    printf("OK,CAL_V,%s,REF=%.4f,GAIN=%.6f\n", is_hi ? "HI" : "LO", ref_v, new_gain);
}

static void handle_cal_r(double ref_ohm) {
    if (!g_adc.initialized) {
        printf("ERR,ADC_NOT_READY\n");
        return;
    }
    if (ref_ohm < 50.0 || ref_ohm > 2000000.0) {
        printf("ERR,BAD_REF_R\n");
        return;
    }

    /* Live voltage safety interlock before enabling PhotoMOS */
    ohm_set_hardware(false, false);
    ads131m04_set_ch0_gain(&g_adc, 4u);
    sleep_ms(8);
    double v0_chk = 0, v1_chk = 0, v2_chk = 0;
    if (!read_raw_avg_adc(2, 8, &v0_chk, &v1_chk, &v2_chk)) {
        apply_mode_afe(g_mode);
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }
    double vj1_chk = convert_ch0_to_vj1(v0_chk, 4u);
    if (fabs(vj1_chk) > 0.5) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_LIVE_VOLTAGE,VJ1=%.4f\n", vj1_chk);
        return;
    }

    bool is_hi = (ref_ohm >= 25000.0);
    ohm_set_hardware(true, is_hi);
    sleep_ms(30);

    double v0 = 0, v1 = 0, v2 = 0;
    if (!read_raw_avg_adc(4, 32, &v0, &v1, &v2)) {
        apply_mode_afe(g_mode);
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }

    double vj1   = convert_ch0_to_vj1(v0, 4u);
    double vclmp = v1 * K_DIV_CH12 * g_cal.ch1_to_ch2;
    double vex   = v2 * K_DIV_CH12;
    double dv    = vex - vclmp;

    if (fabs(vj1) > OHM_OV_LIMIT_V) {
        ohm_set_hardware(false, false);
        apply_mode_afe(g_mode);
        printf("ERR,CAL_LIVE_VOLTAGE,VJ1=%.4f\n", vj1);
        return;
    }
    if (vj1 <= 0.005 || dv <= 0.01) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_OPEN_OR_SHORT,VJ1=%.4f,DV=%.4f\n", vj1, dv);
        return;
    }

    /* I_ref = I_dut + I_div = vj1/ref_ohm + vj1/r_div => R_ref_eff = (vex - vclmp) / I_ref */
    double i_ref = (vj1 / ref_ohm) + (vj1 / g_cal.r_div_ohm);
    double new_r_ref = dv / i_ref;

    double lo_lim = is_hi ? 255000.0 : 850.0;
    double hi_lim = is_hi ? 345000.0 : 1150.0;
    if (new_r_ref < lo_lim || new_r_ref > hi_lim) {
        apply_mode_afe(g_mode);
        printf("ERR,CAL_OUT_OF_RANGE,RREF=%.2f\n", new_r_ref);
        return;
    }

    if (is_hi) {
        g_cal.r_ref_hi_ohm = new_r_ref;
        g_cal.cal_mask    |= CAL_BIT_OHM_HI;
    } else {
        g_cal.r_ref_lo_ohm = new_r_ref;
        g_cal.cal_mask    |= CAL_BIT_OHM_LO;
    }
    g_cal_dirty = true;

    apply_mode_afe(g_mode);
    printf("OK,CAL_R,%s,REF=%.2f,RREF=%.2f\n", is_hi ? "HI" : "LO", ref_ohm, new_r_ref);
}
#endif

static void print_diag(void) {
#if VERSO2_SIM
    printf("OK,DIAG,SIM=1,WDT_RST=%d,WDT_CNT=%lu\n",
           g_wdt_boot_flag ? 1 : 0, (unsigned long)g_wdt_crash_count);
#else
    uint16_t id = ads131m04_read_reg(ADS_REG_ID);
    uint16_t st = ads131m04_read_reg(ADS_REG_STATUS);
    uint16_t ck = ads131m04_read_reg(ADS_REG_CLOCK);
    uint16_t gn = ads131m04_read_reg(ADS_REG_GAIN);
    uint32_t drdy_hz = ads131m04_measure_drdy_hz(50);
    g_adc.id_reg = id;
    g_adc.status_reg = st;
    g_adc.clock_reg = ck;
    g_adc.gain_reg = gn;
    g_adc.initialized = ((id & 0xFF00u) == 0x2400u);

    printf("OK,DIAG,ADC_OK=%d,ID=0x%04X,STATUS=0x%04X,CLOCK=0x%04X,GAIN=0x%04X,CLKIN_HZ=%lu,DRDY_HZ=%lu,OHM_EN=%d,OHM_HI=%d,CAL_SRC=%s,WDT_RST=%d,WDT_CNT=%lu\n",
           g_adc.initialized ? 1 : 0,
           (unsigned)id, (unsigned)st, (unsigned)ck, (unsigned)gn,
           (unsigned long)g_adc.clkin_hz, (unsigned long)drdy_hz,
           g_ohm_en_state ? 1 : 0, g_ohm_range_hi_state ? 1 : 0,
           g_cal_loaded_from_flash ? "FLASH" : "DEFAULT",
           g_wdt_boot_flag ? 1 : 0, (unsigned long)g_wdt_crash_count);
#endif
}

static void print_raw(void) {
#if VERSO2_SIM
    printf("ERR,SIM_MODE\n");
#else
    if (!g_adc.initialized) {
        ads131m04_reset(&g_adc);
    }
    ads131m04_frame_t fr;
    ads131m04_read_frame(&fr, 5000);
    if (!ads131m04_read_frame(&fr, 5000)) {
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }
    double v0 = ads131m04_counts_to_volts(fr.ch[0], g_adc.ch0_gain_code);
    double v1 = ads131m04_counts_to_volts(fr.ch[1], 0u);
    double v2 = ads131m04_counts_to_volts(fr.ch[2], 0u);
    double vj1 = convert_ch0_to_vj1(v0, g_adc.ch0_gain_code);
    double vclmp = v1 * K_DIV_CH12 * g_cal.ch1_to_ch2;
    double vex = v2 * K_DIV_CH12;

    printf("OK,RAW,CH0=%ld,CH1=%ld,CH2=%ld,CH3=%ld,V0_MV=%.4f,V1_MV=%.4f,V2_MV=%.4f,VJ1=%.5f,VCLMP=%.5f,VEX=%.5f,G0=%u\n",
           (long)fr.ch[0], (long)fr.ch[1], (long)fr.ch[2], (long)fr.ch[3],
           v0 * 1000.0, v1 * 1000.0, v2 * 1000.0,
           vj1, vclmp, vex, (unsigned)(1u << g_adc.ch0_gain_code));
#endif
}

static void handle_command(char *line) {
    while (*line == ' ' || *line == '\t') line++;
    size_t len = strlen(line);
    while (len > 0 && (line[len - 1] == '\r' || line[len - 1] == '\n' || line[len - 1] == ' ')) {
        line[--len] = '\0';
    }
    if (len == 0) return;

    str_to_upper(line);

    if (strcmp(line, "ID?") == 0) {
        printf("OK,ID,VERSO-2,%s,%s,%s\n", HW_VERSION, FW_VERSION, VERSO2_SIM ? "SIM" : "REAL");
        return;
    }

    if (strcmp(line, "DIAG") == 0) {
        print_diag();
        return;
    }

    if (strcmp(line, "RAW") == 0) {
        print_raw();
        return;
    }

    if (strcmp(line, "CAL?") == 0) {
        print_cal();
        return;
    }

    if (strcmp(line, "CAL_SAVE") == 0) {
        if (cal_save_to_flash()) {
            printf("OK,CAL_SAVE,CRC=0x%08lX,MASK=0x%02X\n",
                   (unsigned long)g_cal.crc32, (unsigned)g_cal.cal_mask);
        } else {
            printf("ERR,FLASH_WRITE_FAILED\n");
        }
        return;
    }

    if (strcmp(line, "CAL_RESET") == 0 || strncmp(line, "CAL_RESET ", 10) == 0) {
        const char *arg = (strlen(line) > 10) ? (line + 10) : "ALL";
        while (*arg == ' ') arg++;
        if (strcmp(arg, "ALL") == 0 || *arg == '\0') {
            cal_set_defaults(&g_cal);
            g_cal_dirty = true;
            printf("OK,CAL_RESET,ALL\n");
            return;
        } else if (strcmp(arg, "ZERO") == 0) {
            g_cal.off_g16_v = 0.0;
            g_cal.off_g2_v  = 0.0;
            g_cal.ch1_to_ch2 = 1.0;
            g_cal.cal_mask &= (uint16_t)~CAL_BIT_ZERO;
            g_cal_dirty = true;
            printf("OK,CAL_RESET,ZERO\n");
            return;
        } else if (strcmp(arg, "DCV_LO") == 0) {
            g_cal.gain_g16 = 1.0;
            g_cal.cal_mask &= (uint16_t)~CAL_BIT_DCV_LO;
            g_cal_dirty = true;
            printf("OK,CAL_RESET,DCV_LO\n");
            return;
        } else if (strcmp(arg, "DCV_HI") == 0) {
            g_cal.gain_g2 = G2_GAIN_DEFAULT;
            g_cal.cal_mask &= (uint16_t)~CAL_BIT_DCV_HI;
            g_cal_dirty = true;
            printf("OK,CAL_RESET,DCV_HI\n");
            return;
        } else if (strcmp(arg, "OHM_LO") == 0) {
            g_cal.r_ref_lo_ohm = R_REF_LO_DEFAULT;
            g_cal.cal_mask &= (uint16_t)~CAL_BIT_OHM_LO;
            g_cal_dirty = true;
            printf("OK,CAL_RESET,OHM_LO\n");
            return;
        } else if (strcmp(arg, "OHM_HI") == 0) {
            g_cal.r_ref_hi_ohm = R_REF_HI_DEFAULT;
            g_cal.cal_mask &= (uint16_t)~CAL_BIT_OHM_HI;
            g_cal_dirty = true;
            printf("OK,CAL_RESET,OHM_HI\n");
            return;
        }
        printf("ERR,BAD_CAL_RESET\n");
        return;
    }

#if !VERSO2_SIM
    if (strcmp(line, "CAL_ZERO") == 0) {
        handle_cal_zero();
        return;
    }

    if (strncmp(line, "CAL_V ", 6) == 0) {
        double ref_v = strtod(line + 6, NULL);
        handle_cal_v(ref_v);
        return;
    }

    if (strncmp(line, "CAL_R ", 6) == 0) {
        double ref_r = strtod(line + 6, NULL);
        handle_cal_r(ref_r);
        return;
    }
#endif

    if (strncmp(line, "MODE ", 5) == 0) {
        const char *arg = line + 5;
        while (*arg == ' ') arg++;
        if (strcmp(arg, "DCV") == 0) {
            g_mode = MODE_DCV;
        } else if (strcmp(arg, "ACV") == 0) {
            g_mode = MODE_ACV;
        } else if (strcmp(arg, "OHM") == 0) {
            g_mode = MODE_OHM;
        } else if (strcmp(arg, "CONT") == 0) {
            g_mode = MODE_CONT;
        } else if (strcmp(arg, "DIODE") == 0) {
            g_mode = MODE_DIODE;
        } else {
            printf("ERR,BAD_MODE\n");
            return;
        }
        apply_mode_afe(g_mode);
        printf("OK,MODE,%s\n", mode_to_str(g_mode));
        return;
    }

    if (strncmp(line, "RATE ", 5) == 0) {
        int val = atoi(line + 5);
        if (val < 1 || val > 200) {
            printf("ERR,BAD_RATE\n");
            return;
        }
        g_rate_hz = (uint32_t)val;
        printf("OK,RATE,%lu\n", (unsigned long)g_rate_hz);
        return;
    }

    if (strncmp(line, "STREAM ", 7) == 0) {
        int val = atoi(line + 7);
        g_stream_enabled = (val != 0);
        printf("OK,STREAM,%d\n", g_stream_enabled ? 1 : 0);
        return;
    }

    if (strncmp(line, "BUZZ ", 5) == 0) {
        const char *arg = line + 5;
        while (*arg == ' ') arg++;
        if (strcmp(arg, "AUTO") == 0) {
            g_buzz_mode = BUZZ_AUTO;
        } else if (strcmp(arg, "ON") == 0) {
            g_buzz_mode = BUZZ_ON;
        } else if (strcmp(arg, "OFF") == 0) {
            g_buzz_mode = BUZZ_OFF;
            buzzer_set(false);
        } else {
            printf("ERR,BAD_BUZZ\n");
            return;
        }
        printf("OK,BUZZ,%s\n", buzz_to_str(g_buzz_mode));
        return;
    }

    if (strncmp(line, "CONT_TH ", 8) == 0) {
        float th = strtof(line + 8, NULL);
        if (th < 1.0f || th > 1000.0f) {
            printf("ERR,BAD_CONT_TH\n");
            return;
        }
        g_cont_threshold_ohm = th;
        printf("OK,CONT_TH,%.1f\n", g_cont_threshold_ohm);
        return;
    }

    if (strncmp(line, "BEEP ", 5) == 0) {
        int ms = atoi(line + 5);
        if (ms < 1 || ms > 2000) {
            printf("ERR,BAD_BEEP\n");
            return;
        }
        uint32_t now_ms = to_ms_since_boot(get_absolute_time());
        g_beep_until_ms = now_ms + (uint32_t)ms;
        buzzer_set(true);
        printf("OK,BEEP,%d\n", ms);
        return;
    }

    if (strncmp(line, "LED ", 4) == 0) {
        const char *arg = line + 4;
        while (*arg == ' ') arg++;
        if (strcmp(arg, "AUTO") == 0) {
            g_led_manual_override = false;
            printf("OK,LED,AUTO\n");
            return;
        }
        int s = 0, a = 0;
        if (sscanf(arg, "%d %d", &s, &a) == 2) {
            g_led_manual_override = true;
            gpio_put(PIN_LED_STAT, s ? 1 : 0);
            gpio_put(PIN_LED_ALERT, a ? 1 : 0);
            printf("OK,LED,%d,%d\n", s ? 1 : 0, a ? 1 : 0);
            return;
        }
        printf("ERR,BAD_LED\n");
        return;
    }

    if (strncmp(line, "OHM_CTRL ", 9) == 0) {
        int en = 0, hi = 0;
        if (sscanf(line + 9, "%d %d", &en, &hi) == 2) {
            g_ohm_manual_override = true;
            ohm_set_hardware(en != 0, hi != 0);
            printf("OK,OHM_CTRL,%d,%d\n", en ? 1 : 0, hi ? 1 : 0);
            return;
        }
        printf("ERR,BAD_OHM_CTRL\n");
        return;
    }

    if (strcmp(line, "BOOTSEL") == 0) {
        printf("OK,BOOTSEL\n");
        fflush(stdout);
        watchdog_hw->scratch[0] = 0;
        watchdog_hw->scratch[1] = 0;
        buzzer_set(false);
        ohm_set_hardware(false, false);
        sleep_ms(100);
        reset_usb_boot(0, 0);
        return;
    }

    printf("ERR,UNKNOWN_CMD\n");
}

/* ---------------- Measurement Emission (SIM & REAL) ---------------- */

#if VERSO2_SIM
static void emit_sample(uint32_t ts_ms) {
    double t = (double)ts_ms / 1000.0;
    uint32_t flags = FLAG_SIM;
    bool led_stat = ((ts_ms / 500u) % 2u) == 0;
    bool led_alert = false;

    switch (g_mode) {
        case MODE_DCV: {
            double v = 3.300 + 0.18 * sin(2.0 * M_PI * 0.25 * t)
                             + 0.015 * sin(2.0 * M_PI * 2.1 * t);
            printf("D,%lu,DCV,%.4f,V,0,%lu\n", (unsigned long)ts_ms, v, (unsigned long)flags);
            break;
        }
        case MODE_ACV: {
            double vrms = 1.200 + 0.035 * sin(2.0 * M_PI * 0.3 * t);
            double freq = 60.0 + 0.15 * sin(2.0 * M_PI * 0.1 * t);
            printf("D,%lu,ACV,%.4f,V_RMS,%.2f,%lu\n", (unsigned long)ts_ms, vrms, freq, (unsigned long)flags);
            break;
        }
        case MODE_OHM: {
            double r = 1000.0 + 4.5 * sin(2.0 * M_PI * 0.2 * t);
            printf("D,%lu,OHM,%.2f,OHM,0,%lu\n", (unsigned long)ts_ms, r, (unsigned long)flags);
            break;
        }
        case MODE_CONT: {
            bool shorted = ((ts_ms % 4500u) >= 3000u);
            if (shorted) {
                double r = 1.4 + 0.15 * sin(2.0 * M_PI * 1.5 * t);
                bool buzz = (g_buzz_mode == BUZZ_ON) || (g_buzz_mode == BUZZ_AUTO && r < g_cont_threshold_ohm);
                if (r < g_cont_threshold_ohm) flags |= FLAG_CONT;
                led_alert = true;
                printf("D,%lu,CONT,%.2f,OHM,%d,%lu\n", (unsigned long)ts_ms, r, buzz ? 1 : 0, (unsigned long)flags);
            } else {
                bool buzz = (g_buzz_mode == BUZZ_ON);
                flags |= FLAG_OL;
                printf("D,%lu,CONT,OL,OHM,%d,%lu\n", (unsigned long)ts_ms, buzz ? 1 : 0, (unsigned long)flags);
            }
            break;
        }
        case MODE_DIODE: {
            double vf = 0.618 + 0.004 * sin(2.0 * M_PI * 0.15 * t);
            printf("D,%lu,DIODE,%.4f,V,0,%lu\n", (unsigned long)ts_ms, vf, (unsigned long)flags);
            break;
        }
    }

    if (!g_led_manual_override) {
        gpio_put(PIN_LED_STAT, led_stat ? 1 : 0);
        gpio_put(PIN_LED_ALERT, led_alert ? 1 : 0);
    }
}
#else
static bool read_averaged_voltages(int n_avg, double *out_vj1, double *out_vclmp, double *out_vex) {
    double sum_v0 = 0.0, sum_v1 = 0.0, sum_v2 = 0.0;
    ads131m04_frame_t fr;
    for (int i = 0; i < n_avg; i++) {
        if (!ads131m04_read_frame(&fr, 5000)) {
            return false;
        }
        sum_v0 += ads131m04_counts_to_volts(fr.ch[0], g_adc.ch0_gain_code);
        sum_v1 += ads131m04_counts_to_volts(fr.ch[1], 0u);
        sum_v2 += ads131m04_counts_to_volts(fr.ch[2], 0u);
    }
    double inv = 1.0 / (double)n_avg;
    *out_vj1   = convert_ch0_to_vj1(sum_v0 * inv, g_adc.ch0_gain_code);
    *out_vclmp = (sum_v1 * inv) * K_DIV_CH12 * g_cal.ch1_to_ch2;
    *out_vex   = (sum_v2 * inv) * K_DIV_CH12;
    return true;
}

static void emit_sample(uint32_t ts_ms) {
    uint32_t flags = 0;
    bool led_stat = ((ts_ms / 400u) % 2u) == 0;
    bool led_alert = false;
    bool want_buzz = (g_buzz_mode == BUZZ_ON);

    if (!g_adc.initialized) {
        printf("D,%lu,%s,OL,V,0,%lu\n", (unsigned long)ts_ms, mode_to_str(g_mode), (unsigned long)FLAG_OL);
        if (!g_led_manual_override) {
            gpio_put(PIN_LED_STAT, led_stat ? 1 : 0);
            gpio_put(PIN_LED_ALERT, 1);
        }
        return;
    }

    switch (g_mode) {
        case MODE_DCV: {
            double vj1 = 0, vclmp = 0, vex = 0;
            if (!read_averaged_voltages(4, &vj1, &vclmp, &vex)) {
                flags |= FLAG_OL;
                printf("D,%lu,DCV,OL,V,0,%lu\n", (unsigned long)ts_ms, (unsigned long)flags);
                break;
            }
            if (g_adc.ch0_gain_code == 1u && fabs(vj1) < 6.0) {
                ads131m04_set_ch0_gain(&g_adc, 4u);
            } else if (g_adc.ch0_gain_code == 4u && fabs(vj1) > 7.0) {
                ads131m04_set_ch0_gain(&g_adc, 1u);
            }
            if (fabs(vj1) > 60.5) {
                flags |= FLAG_OV;
                led_alert = true;
            }
            printf("D,%lu,DCV,%.4f,V,0,%lu\n", (unsigned long)ts_ms, vj1, (unsigned long)flags);
            break;
        }

        case MODE_ACV: {
            const int N = 40;
            double vals[40];
            double mean = 0.0;
            ads131m04_frame_t fr;
            bool ok = true;
            for (int i = 0; i < N; i++) {
                if (!ads131m04_read_frame(&fr, 3000)) {
                    ok = false;
                    break;
                }
                double v = convert_ch0_to_vj1(ads131m04_counts_to_volts(fr.ch[0], g_adc.ch0_gain_code),
                                              g_adc.ch0_gain_code);
                vals[i] = v;
                mean += v;
            }
            if (!ok) {
                flags |= FLAG_OL;
                printf("D,%lu,ACV,OL,V_RMS,0,%lu\n", (unsigned long)ts_ms, (unsigned long)flags);
                break;
            }
            mean /= (double)N;
            double sq_sum = 0.0;
            int rising_cross = 0;
            for (int i = 0; i < N; i++) {
                double ac = vals[i] - mean;
                sq_sum += ac * ac;
                if (i > 0 && (vals[i - 1] - mean) <= 0.0 && ac > 0.0) {
                    rising_cross++;
                }
            }
            double vrms = sqrt(sq_sum / (double)N);
            double freq = (vrms > 0.05) ? ((double)rising_cross * 1000.0 / (double)N) : 0.0;
            printf("D,%lu,ACV,%.4f,V_RMS,%.2f,%lu\n", (unsigned long)ts_ms, vrms, freq, (unsigned long)flags);
            break;
        }

        case MODE_OHM:
        case MODE_CONT: {
            double vj1 = 0, vclmp = 0, vex = 0;
            if (!read_averaged_voltages(4, &vj1, &vclmp, &vex)) {
                flags |= FLAG_OL;
                printf("D,%lu,%s,OL,OHM,0,%lu\n", (unsigned long)ts_ms, mode_to_str(g_mode), (unsigned long)flags);
                break;
            }
            if (fabs(vj1) > OHM_OV_LIMIT_V) {
                if (!g_ohm_manual_override) {
                    ohm_set_hardware(false, false);
                }
                flags |= (FLAG_OV | FLAG_OL);
                led_alert = true;
                printf("D,%lu,%s,OL,OHM,0,%lu\n", (unsigned long)ts_ms, mode_to_str(g_mode), (unsigned long)flags);
                break;
            }
            if (!g_ohm_manual_override && !g_ohm_en_state) {
                ohm_set_hardware(true, g_ohm_range_hi_state);
            }

            double r_ref = g_ohm_range_hi_state ? g_cal.r_ref_hi_ohm : g_cal.r_ref_lo_ohm;
            double i_ref = (vex - vclmp) / r_ref;
            double i_dut = i_ref - (vj1 / g_cal.r_div_ohm);

            bool is_ol = (i_dut <= 1e-8) || (vj1 > 0.98 * vex);
            double r_dut = is_ol ? 1e9 : (vj1 / i_dut);
            if (r_dut < 0.0) r_dut = 0.0;

            if (g_mode == MODE_OHM && !g_ohm_manual_override) {
                if (!g_ohm_range_hi_state && (is_ol || r_dut > 25000.0)) {
                    ohm_set_hardware(true, true);
                } else if (g_ohm_range_hi_state && !is_ol && r_dut < 15000.0) {
                    ohm_set_hardware(true, false);
                }
            }

            if (g_mode == MODE_CONT) {
                bool cont = (!is_ol && r_dut < (double)g_cont_threshold_ohm);
                if (cont) {
                    flags |= FLAG_CONT;
                    led_alert = true;
                    if (g_buzz_mode == BUZZ_AUTO) want_buzz = true;
                }
                if (is_ol || r_dut > 20000.0) {
                    flags |= FLAG_OL;
                    printf("D,%lu,CONT,OL,OHM,%d,%lu\n", (unsigned long)ts_ms, want_buzz ? 1 : 0, (unsigned long)flags);
                } else {
                    printf("D,%lu,CONT,%.2f,OHM,%d,%lu\n", (unsigned long)ts_ms, r_dut, want_buzz ? 1 : 0, (unsigned long)flags);
                }
            } else {
                if (is_ol || r_dut > 5.0e6) {
                    flags |= FLAG_OL;
                    printf("D,%lu,OHM,OL,OHM,0,%lu\n", (unsigned long)ts_ms, (unsigned long)flags);
                } else {
                    printf("D,%lu,OHM,%.2f,OHM,0,%lu\n", (unsigned long)ts_ms, r_dut, (unsigned long)flags);
                }
            }
            break;
        }

        case MODE_DIODE: {
            double vj1 = 0, vclmp = 0, vex = 0;
            if (!read_averaged_voltages(4, &vj1, &vclmp, &vex)) {
                flags |= FLAG_OL;
                printf("D,%lu,DIODE,OL,V,0,%lu\n", (unsigned long)ts_ms, (unsigned long)flags);
                break;
            }
            if (fabs(vj1) > OHM_OV_LIMIT_V) {
                if (!g_ohm_manual_override) ohm_set_hardware(false, false);
                flags |= (FLAG_OV | FLAG_OL);
                led_alert = true;
                printf("D,%lu,DIODE,OL,V,0,%lu\n", (unsigned long)ts_ms, (unsigned long)flags);
                break;
            }
            if (vj1 > 0.96 * vex || vj1 < -0.1) {
                flags |= FLAG_OL;
                printf("D,%lu,DIODE,OL,V,0,%lu\n", (unsigned long)ts_ms, (unsigned long)flags);
            } else {
                printf("D,%lu,DIODE,%.4f,V,0,%lu\n", (unsigned long)ts_ms, vj1, (unsigned long)flags);
            }
            break;
        }
    }

    if (ts_ms >= g_beep_until_ms) {
        buzzer_set(want_buzz);
    }

    if (!g_led_manual_override) {
        gpio_put(PIN_LED_STAT, led_stat ? 1 : 0);
        gpio_put(PIN_LED_ALERT, led_alert ? 1 : 0);
    }
}
#endif

/* ---------------- Main Entry ---------------- */

int main(void) {
    /* 1. WDT Auto-BOOTSEL Safety Net */
    g_wdt_boot_flag = watchdog_caused_reboot();
    if (g_wdt_boot_flag && watchdog_hw->scratch[0] == WDT_MAGIC) {
        g_wdt_crash_count = watchdog_hw->scratch[1] + 1u;
        if (g_wdt_crash_count >= WDT_CRASH_LIMIT) {
            watchdog_hw->scratch[0] = 0;
            watchdog_hw->scratch[1] = 0;
            reset_usb_boot(0, 0);
        }
        watchdog_hw->scratch[1] = g_wdt_crash_count;
    } else {
        watchdog_hw->scratch[0] = WDT_MAGIC;
        watchdog_hw->scratch[1] = 0;
        g_wdt_crash_count = 0;
    }

    /* 2. Safe hardware defaults & load non-volatile calibration */
    ohm_ctrl_init();
    leds_init();
    buzzer_init();
    cal_load_from_flash();

    gpio_put(PIN_LED_STAT, 1);
    stdio_init_all();

#if !VERSO2_SIM
    ads131m04_init(&g_adc);
    apply_mode_afe(g_mode);
#endif

    watchdog_enable(WDT_TIMEOUT_MS, true);

    char rx_buf[128];
    size_t rx_pos = 0;
    bool stable_cleared = false;
    uint32_t last_sample_ms = to_ms_since_boot(get_absolute_time());

    while (true) {
        watchdog_update();

        uint32_t now_ms = to_ms_since_boot(get_absolute_time());
        if (!stable_cleared && now_ms > 5000u) {
            watchdog_hw->scratch[1] = 0;
            stable_cleared = true;
        }

        if (g_beep_until_ms != 0 && now_ms >= g_beep_until_ms) {
            g_beep_until_ms = 0;
            if (g_buzz_mode != BUZZ_ON) {
                buzzer_set(false);
            }
        }

        int ch = getchar_timeout_us(0);
        while (ch != PICO_ERROR_TIMEOUT) {
            if (ch == '\n' || ch == '\r') {
                if (rx_pos > 0) {
                    rx_buf[rx_pos] = '\0';
                    handle_command(rx_buf);
                    rx_pos = 0;
                }
            } else if (rx_pos < sizeof(rx_buf) - 1) {
                rx_buf[rx_pos++] = (char)ch;
            } else {
                rx_pos = 0;
            }
            ch = getchar_timeout_us(0);
        }

        uint32_t interval_ms = 1000u / g_rate_hz;
        if (interval_ms == 0) interval_ms = 1;

        if (g_stream_enabled && stdio_usb_connected() && (now_ms - last_sample_ms >= interval_ms)) {
            last_sample_ms = now_ms;
            emit_sample(now_ms);
        } else if (!stdio_usb_connected()) {
            if (g_beep_until_ms == 0) {
                buzzer_set(false);
            }
            if (!g_led_manual_override) {
                gpio_put(PIN_LED_STAT, ((now_ms / 1000u) % 2u) == 0 ? 1 : 0);
                gpio_put(PIN_LED_ALERT, 0);
            }
        }

        sleep_us(500);
    }
}
