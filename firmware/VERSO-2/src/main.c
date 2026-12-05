/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * VERSO-2 Firmware (v0.1 — USB CDC-ACM Protocol & Simulator Bring-up)
 * Compatible with Raspberry Pi Pico (RP2040) and RP2354A (Pico SDK 2.x).
 */

#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "pico/bootrom.h"
#include "pico/stdlib.h"
#include "pico/stdio_usb.h"

#define FW_VERSION "FW0.1"
#define HW_VERSION "HW0"

#ifndef VERSO2_SIM
#define VERSO2_SIM 1
#endif

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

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

static void handle_command(char *line) {
    /* Strip leading spaces */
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

    if (strcmp(line, "BOOTSEL") == 0) {
        printf("OK,BOOTSEL\n");
        fflush(stdout);
        sleep_ms(100);
        reset_usb_boot(0, 0);
        return;
    }

    printf("ERR,UNKNOWN_CMD\n");
}

static void emit_sim_sample(uint32_t ts_ms) {
    double t = (double)ts_ms / 1000.0;
    uint32_t flags = FLAG_SIM;
    bool led_on = ((ts_ms / 500u) % 2u) == 0;

    switch (g_mode) {
        case MODE_DCV: {
            /* Simulated 3.3V rail with gentle ripple + low-frequency drift */
            double v = 3.300 + 0.18 * sin(2.0 * M_PI * 0.25 * t)
                             + 0.015 * sin(2.0 * M_PI * 2.1 * t)
                             + 0.0012 * cos(2.0 * M_PI * 7.3 * t);
            printf("D,%lu,DCV,%.4f,V,0,%lu\n",
                   (unsigned long)ts_ms, v, (unsigned long)flags);
            break;
        }
        case MODE_ACV: {
            /* Simulated 60Hz AC RMS voltage ~1.20 Vrms */
            double vrms = 1.200 + 0.035 * sin(2.0 * M_PI * 0.3 * t);
            double freq = 60.0 + 0.15 * sin(2.0 * M_PI * 0.1 * t);
            printf("D,%lu,ACV,%.4f,V_RMS,%.2f,%lu\n",
                   (unsigned long)ts_ms, vrms, freq, (unsigned long)flags);
            break;
        }
        case MODE_OHM: {
            /* Simulated 1.0kOhm precision resistor with small drift */
            double r = 1000.0 + 4.5 * sin(2.0 * M_PI * 0.2 * t)
                              + 0.3 * cos(2.0 * M_PI * 1.7 * t);
            printf("D,%lu,OHM,%.2f,OHM,0,%lu\n",
                   (unsigned long)ts_ms, r, (unsigned long)flags);
            break;
        }
        case MODE_CONT: {
            /* Alternates between open (OL, 3.0s) and continuity (1.4 Ohm, 1.5s) */
            uint32_t phase_ms = ts_ms % 4500u;
            bool shorted = (phase_ms >= 3000u);
            if (shorted) {
                double r = 1.4 + 0.15 * sin(2.0 * M_PI * 1.5 * t);
                bool buzz = (g_buzz_mode == BUZZ_ON) ||
                            (g_buzz_mode == BUZZ_AUTO && r < g_cont_threshold_ohm);
                if (r < g_cont_threshold_ohm) flags |= FLAG_CONT;
                led_on = true;
                printf("D,%lu,CONT,%.2f,OHM,%d,%lu\n",
                       (unsigned long)ts_ms, r, buzz ? 1 : 0, (unsigned long)flags);
            } else {
                bool buzz = (g_buzz_mode == BUZZ_ON);
                flags |= FLAG_OL;
                led_on = false;
                printf("D,%lu,CONT,OL,OHM,%d,%lu\n",
                       (unsigned long)ts_ms, buzz ? 1 : 0, (unsigned long)flags);
            }
            break;
        }
        case MODE_DIODE: {
            /* Simulated Silicon diode Vf ~0.618 V */
            double vf = 0.618 + 0.004 * sin(2.0 * M_PI * 0.15 * t);
            printf("D,%lu,DIODE,%.4f,V,0,%lu\n",
                   (unsigned long)ts_ms, vf, (unsigned long)flags);
            break;
        }
    }

#ifdef PICO_DEFAULT_LED_PIN
    gpio_put(PICO_DEFAULT_LED_PIN, led_on ? 1 : 0);
#endif
}

int main(void) {
    stdio_init_all();

#ifdef PICO_DEFAULT_LED_PIN
    gpio_init(PICO_DEFAULT_LED_PIN);
    gpio_set_dir(PICO_DEFAULT_LED_PIN, GPIO_OUT);
    gpio_put(PICO_DEFAULT_LED_PIN, 0);
#endif

    char rx_buf[128];
    size_t rx_pos = 0;

    uint32_t last_sample_ms = to_ms_since_boot(get_absolute_time());

    while (true) {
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
                /* Line overflow: reset buffer */
                rx_pos = 0;
            }
            ch = getchar_timeout_us(0);
        }

        /* Periodic measurement streaming */
        uint32_t now_ms = to_ms_since_boot(get_absolute_time());
        uint32_t interval_ms = 1000u / g_rate_hz;
        if (interval_ms == 0) interval_ms = 1;

        if (g_stream_enabled && stdio_usb_connected() && (now_ms - last_sample_ms >= interval_ms)) {
            last_sample_ms = now_ms;
            emit_sim_sample(now_ms);
        } else if (!stdio_usb_connected()) {
#ifdef PICO_DEFAULT_LED_PIN
            /* Slow blink when waiting for USB host */
            gpio_put(PICO_DEFAULT_LED_PIN, ((now_ms / 1000u) % 2u) == 0 ? 1 : 0);
#endif
        }

        sleep_us(500);
    }
}
