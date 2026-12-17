/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * VERSO-2 Firmware (v0.2 — RP2354A Rev1.0 Real Hardware + ADS131M04 + WDT Auto-BOOTSEL)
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
#include "hardware/gpio.h"
#include "hardware/pwm.h"
#include "hardware/structs/watchdog.h"
#include "hardware/watchdog.h"
#include "pico/bootrom.h"
#include "pico/stdio_usb.h"
#include "pico/stdlib.h"

#include "ads131m04.h"

#define FW_VERSION "FW0.2"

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

/* Exact BOM Divider / Reference Constants */
#define K_DIV_PATH_A     100.8      /* (499k + 499k + 10.0k) / 10.0k */
#define R_DIV_PATH_A     1008000.0  /* 1.008 MOhm */
#define K_DIV_CH12       3.0        /* (20.0k + 10.0k) / 10.0k */
#define R_REF_LO_OHM     1006.0     /* 1.00 kOhm 0.1% + ~6 Ohm SN74LVC1G3157 R_ON */
#define R_REF_HI_OHM     300006.0   /* 300 kOhm 0.1% + ~6 Ohm SN74LVC1G3157 R_ON */
#define OHM_OV_LIMIT_V   3.5        /* Live over-voltage cutoff in OHM/CONT/DIODE */

/* Per-Gain Calibration (SN-02 Rev1.0 verified +/-24V & +/-5V) */
#define CAL_G2_GAIN_DEFAULT   1.010746  /* Compensates ADS131M04 Gain=2 Zin (-1.06%) */
#define CAL_G2_OFF_DEFAULT    0.112750  /* Gain=2 zero offset before gain scale (V) */
#define CAL_G16_GAIN_DEFAULT  0.999665  /* Gain=16 precharge buffer scale */
#define CAL_G16_OFF_DEFAULT   0.018460  /* Gain=16 zero offset before gain scale (V) */
#define CAL_CH1_TO_CH2_RATIO  0.998315  /* Equalizes VCLMP/VEX divider & ADC channel gain */

/* Watchdog Auto-BOOTSEL Safety Net */
#define WDT_MAGIC        0x56324253u /* "V2BS" */
#define WDT_TIMEOUT_MS   4000u
#define WDT_CRASH_LIMIT  2u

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

/* Calibration (per-gain defaults baked in; runtime trimmable via CAL_DCV) */
static double g_dcv_gain_cal = 1.0;
static double g_dcv_offset_v = 0.0;

static inline double convert_ch0_to_vj1(double v0_adc, uint8_t gain_code) {
    double raw_vj1 = v0_adc * K_DIV_PATH_A;
    double cal_vj1;
    if (gain_code <= 2u) {
        /* Gain = 1, 2, 4 (switched-capacitor Zin mode) */
        cal_vj1 = (raw_vj1 + CAL_G2_OFF_DEFAULT) * CAL_G2_GAIN_DEFAULT;
    } else {
        /* Gain = 8..128 (high-Z precharge buffer mode) */
        cal_vj1 = (raw_vj1 + CAL_G16_OFF_DEFAULT) * CAL_G16_GAIN_DEFAULT;
    }
    return cal_vj1 * g_dcv_gain_cal + g_dcv_offset_v;
}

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
    /* 4.0 kHz resonant frequency for PKLCS1212E4001-R1 */
    float clkdiv = 10.0f;
    uint32_t wrap = (uint32_t)((double)sys_hz / ((double)clkdiv * 4000.0)) - 1u;
    if (wrap > 65535u) wrap = 65535u;

    pwm_config cfg = pwm_get_default_config();
    pwm_config_set_clkdiv(&cfg, clkdiv);
    pwm_config_set_wrap(&cfg, (uint16_t)wrap);
    pwm_init(slice, &cfg, false);
    /* Invert channel B (GPIO15) for 180-deg differential 6.6 Vpp drive */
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
    gpio_put(PIN_OHM_EN, 0); /* Safe default: PhotoMOS OFF (1.008 MOhm High-Z) */

    gpio_init(PIN_OHM_RANGE_HI);
    gpio_set_dir(PIN_OHM_RANGE_HI, GPIO_OUT);
    gpio_put(PIN_OHM_RANGE_HI, 0); /* Safe default: R_REF_LO (1.00 kOhm) */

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
                ads131m04_set_ch0_gain(&g_adc, 4u); /* Gain=16 (±7.5V -> 0.1mV res) */
            }
            break;
        case MODE_DIODE:
            ohm_set_hardware(true, false); /* 1k + 4k = 5k -> ~0.50mA short current */
            if (g_adc.initialized) {
                ads131m04_set_ch0_gain(&g_adc, 4u); /* Gain=16 */
            }
            break;
    }
    sleep_ms(3); /* PhotoMOS & AAF settling */
#else
    (void)m;
#endif
}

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

    printf("OK,DIAG,ADC_OK=%d,ID=0x%04X,STATUS=0x%04X,CLOCK=0x%04X,GAIN=0x%04X,CLKIN_HZ=%lu,DRDY_HZ=%lu,OHM_EN=%d,OHM_HI=%d,WDT_RST=%d,WDT_CNT=%lu\n",
           g_adc.initialized ? 1 : 0,
           (unsigned)id, (unsigned)st, (unsigned)ck, (unsigned)gn,
           (unsigned long)g_adc.clkin_hz, (unsigned long)drdy_hz,
           g_ohm_en_state ? 1 : 0, g_ohm_range_hi_state ? 1 : 0,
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
    /* Discard 1 stale frame and read fresh */
    ads131m04_read_frame(&fr, 5000);
    if (!ads131m04_read_frame(&fr, 5000)) {
        printf("ERR,ADC_TIMEOUT\n");
        return;
    }
    double v0 = ads131m04_counts_to_volts(fr.ch[0], g_adc.ch0_gain_code);
    double v1 = ads131m04_counts_to_volts(fr.ch[1], 0u);
    double v2 = ads131m04_counts_to_volts(fr.ch[2], 0u);
    double vj1 = convert_ch0_to_vj1(v0, g_adc.ch0_gain_code);
    double vclmp = v1 * K_DIV_CH12 * CAL_CH1_TO_CH2_RATIO;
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

    if (strcmp(line, "CAL?") == 0) {
        printf("OK,CAL,DCV_GAIN=%.6f,DCV_OFF=%.6f\n", g_dcv_gain_cal, g_dcv_offset_v);
        return;
    }

    if (strncmp(line, "CAL_DCV ", 8) == 0) {
        double g = 1.0, o = 0.0;
        if (sscanf(line + 8, "%lf %lf", &g, &o) == 2 && g > 0.5 && g < 1.5) {
            g_dcv_gain_cal = g;
            g_dcv_offset_v = o;
            printf("OK,CAL,DCV_GAIN=%.6f,DCV_OFF=%.6f\n", g_dcv_gain_cal, g_dcv_offset_v);
            return;
        }
        printf("ERR,BAD_CAL\n");
        return;
    }

    if (strcmp(line, "BOOTSEL") == 0) {
        printf("OK,BOOTSEL\n");
        fflush(stdout);
        /* Clear WDT crash counter before intentional BOOTSEL */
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
    *out_vclmp = (sum_v1 * inv) * K_DIV_CH12 * CAL_CH1_TO_CH2_RATIO;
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
            /* Auto-range CH0 PGA: Gain=2 (±60V) vs Gain=16 (±7.5V) */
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
            /* Capture 40 samples @ ~1 kSPS (~40 ms window) for True-RMS + freq estimate */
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
                double v = ads131m04_counts_to_volts(fr.ch[0], g_adc.ch0_gain_code) * K_DIV_PATH_A * g_dcv_gain_cal;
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
            /* Live Over-Voltage Failsafe (< 2 ms cutoff on external voltage) */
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

            double r_ref = g_ohm_range_hi_state ? R_REF_HI_OHM : R_REF_LO_OHM;
            double i_ref = (vex - vclmp) / r_ref;
            double i_dut = i_ref - (vj1 / R_DIV_PATH_A);

            bool is_ol = (i_dut <= 1e-8) || (vj1 > 0.98 * vex);
            double r_dut = is_ol ? 1e9 : (vj1 / i_dut);
            if (r_dut < 0.0) r_dut = 0.0;

            /* Auto-switch R_REF_LO (1k) <-> R_REF_HI (300k) in OHM mode */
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
    /* 1. WDT Auto-BOOTSEL Safety Net: 2 consecutive WDT resets => drop into UF2 bootloader */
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

    /* 2. Safe hardware defaults immediately */
    ohm_ctrl_init();
    leds_init();
    buzzer_init();

    /* Brief power-on blink on STAT LED so hardware boot is immediately visible */
    gpio_put(PIN_LED_STAT, 1);
    stdio_init_all();

#if !VERSO2_SIM
    ads131m04_init(&g_adc);
    apply_mode_afe(g_mode);
#endif

    /* Enable 4s hardware watchdog (paused during SWD debug) */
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

        /* Non-blocking USB CDC command polling */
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

        /* Periodic measurement streaming */
        uint32_t interval_ms = 1000u / g_rate_hz;
        if (interval_ms == 0) interval_ms = 1;

        if (g_stream_enabled && stdio_usb_connected() && (now_ms - last_sample_ms >= interval_ms)) {
            last_sample_ms = now_ms;
            emit_sample(now_ms);
        } else if (!stdio_usb_connected()) {
            /* Safe idle when USB CDC host disconnects: silence buzzer & clear alert */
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
