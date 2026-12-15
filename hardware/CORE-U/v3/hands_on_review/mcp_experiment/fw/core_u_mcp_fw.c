/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 Unified MCP Agent Firmware (v0.1.0)
 * Target: ATtiny1616-MNR @ 10 MHz internal (20 MHz / 2, 3.3V SOA)
 * UART:   CH1 (PB2 TX / PB3 RX) @ 115200 8N1 — Strict 1-Line ASCII Cmd -> 1-Line JSON Reply
 *
 * Dedicated Hardware Timers (zero conflicts):
 *   TCA0 : MCU LED (PB4, WO1 Alt) 8-bit PWM (~610 Hz)
 *   TCB0 : MG90S Servo 50 Hz PWM on PA4 (CN1001 Pin 6, active in MODE SERVO)
 *   TCD0 : FAN-4020 25.000 kHz PWM on PA4 (CN1001 Pin 6, active in MODE FAN)
 *   TCB1 : 1.000 ms system tick + 1.000 s FG tachometer gate on PA3 (CN1001 Pin 4)
 *
 * Commands (terminated by \n or \r):
 *   PING
 *   SENSE
 *   LED <0..255>
 *   MODE IDLE | MODE SERVO | MODE FAN
 *   SERVO <0..180> | SERVO OFF
 *   FAN <0..100>
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/delay.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef enum {
    MODE_IDLE  = 0,
    MODE_SERVO = 1,
    MODE_FAN   = 2
} ctrl_mode_t;

static ctrl_mode_t g_mode = MODE_IDLE;
static uint8_t     g_led_duty = 16;
static uint8_t     g_servo_angle = 90;
static uint8_t     g_fan_pct = 0;

/* Servo PWM state (TCB0 @ 5 MHz = 5 ticks/us) */
static volatile uint16_t g_pulse_us = 1500;
static volatile bool     g_servo_en = false;
static volatile uint8_t  g_pwm_phase = 0;

/* Tachometer & 1 ms system tick (TCB1 + PORTA PA3) */
static volatile uint16_t g_fg_pulses = 0;
static volatile uint16_t g_fg_hz = 0;
static volatile uint16_t g_ms_in_sec = 0;
static volatile uint32_t g_uptime_ms = 0;

ISR(PORTA_PORT_vect) {
    if (PORTA.INTFLAGS & PIN3_bm) {
        PORTA.INTFLAGS = PIN3_bm;
        g_fg_pulses++;
    }
}

ISR(TCB1_INT_vect) {
    TCB1.INTFLAGS = TCB_CAPT_bm;
    g_uptime_ms++;
    g_ms_in_sec++;
    if (g_ms_in_sec >= 1000U) {
        g_ms_in_sec = 0;
        g_fg_hz = g_fg_pulses;
        g_fg_pulses = 0;
    }
}

ISR(TCB0_INT_vect) {
    TCB0.INTFLAGS = TCB_CAPT_bm;

    if (g_pwm_phase == 0) {
        uint16_t p = g_pulse_us;
        if (g_servo_en) {
            PORTA.OUTSET = PIN4_bm;
        } else {
            PORTA.OUTCLR = PIN4_bm;
        }
        TCB0.CCMP = (uint16_t)(p * 5U - 1U);
        g_pwm_phase = 1;
    } else if (g_pwm_phase == 1) {
        PORTA.OUTCLR = PIN4_bm;
        uint16_t p = g_pulse_us;
        TCB0.CCMP = (uint16_t)((10000U - p) * 5U - 1U);
        g_pwm_phase = 2;
    } else {
        PORTA.OUTCLR = PIN4_bm;
        TCB0.CCMP = 49999U;
        g_pwm_phase = 0;
    }
}

/* ---- Core Init ---- */
static void clock_init_10mhz(void) {
    CPU_CCP = CCP_IOREG_gc;
    CLKCTRL.MCLKCTRLB = CLKCTRL_PDIV_2X_gc | CLKCTRL_PEN_bm;
}

static void uart_init(void) {
    PORTMUX.CTRLB &= ~PORTMUX_USART0_bm;
    PORTB.OUTSET = PIN2_bm;
    PORTB.DIRSET = PIN2_bm;
    PORTB.DIRCLR = PIN3_bm;
    USART0.BAUD = 347; /* 115200 bps @ 10 MHz */
    USART0.CTRLC = USART_CHSIZE_8BIT_gc;
    USART0.CTRLB = USART_TXEN_bm | USART_RXEN_bm;
}

static void uart_putc(char c) {
    while (!(USART0.STATUS & USART_DREIF_bm)) {}
    USART0.TXDATAL = (uint8_t)c;
}

static void uart_puts(const char *s) {
    while (*s) uart_putc(*s++);
}

static void uart_put_u32(uint32_t v) {
    char buf[11];
    uint8_t i = 0;
    if (v == 0) { uart_putc('0'); return; }
    while (v > 0 && i < sizeof(buf)) {
        buf[i++] = (char)('0' + (v % 10UL));
        v /= 10UL;
    }
    while (i > 0) uart_putc(buf[--i]);
}

static void led_init(void) {
    PORTB.DIRSET = PIN4_bm;
    PORTMUX.CTRLC |= PORTMUX_TCA01_bm;
    TCA0.SINGLE.PER = 255;
    TCA0.SINGLE.CMP1 = g_led_duty;
    TCA0.SINGLE.CTRLB = TCA_SINGLE_CMP1EN_bm | TCA_SINGLE_WGMODE_SINGLESLOPE_gc;
    TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV64_gc | TCA_SINGLE_ENABLE_bm;
}

static void adc_init(void) {
    PORTA.PIN5CTRL = PORT_ISC_INPUT_DISABLE_gc;
    PORTA.PIN7CTRL = PORT_ISC_INPUT_DISABLE_gc;
    PORTB.DIRCLR = PIN5_bm; /* USB-COM detect */

    VREF.CTRLA = VREF_ADC0REFSEL_1V1_gc;
    VREF.CTRLB |= VREF_ADC0REFEN_bm;

    ADC0.CTRLB = ADC_SAMPNUM_ACC1_gc;
    ADC0.CTRLC = ADC_SAMPCAP_bm | ADC_REFSEL_VDDREF_gc | ADC_PRESC_DIV16_gc;
    ADC0.CTRLD = ADC_INITDLY_DLY32_gc;
    ADC0.SAMPCTRL = 16;
    ADC0.CTRLA = ADC_ENABLE_bm;
    _delay_ms(1);
}

static void systick_and_tach_init(void) {
    /* PA3 (CN1001 Pin 4): input + internal 3.3V pull-up + falling-edge ISR */
    PORTA.DIRCLR = PIN3_bm;
    PORTA.INTFLAGS = PIN3_bm;
    PORTA.PIN3CTRL = PORT_PULLUPEN_bm | PORT_ISC_FALLING_gc;

    /* TCB1: exact 1.000 ms tick (10 MHz / 2 = 5 MHz -> 5000 ticks) */
    TCB1.CCMP = 4999U;
    TCB1.CTRLB = TCB_CNTMODE_INT_gc;
    TCB1.INTCTRL = TCB_CAPT_bm;
    TCB1.CTRLA = TCB_CLKSEL_CLKDIV2_gc | TCB_ENABLE_bm;
}

/* ---- Mode Switching on PA4 (CN1001 Pin 6) ---- */
static void stop_tcd0(void) {
    TCD0.CTRLA = 0;
    while (!(TCD0.STATUS & TCD_ENRDY_bm)) {}
    CPU_CCP = CCP_IOREG_gc;
    TCD0.FAULTCTRL = 0;
}

static void stop_tcb0(void) {
    cli();
    g_servo_en = false;
    TCB0.CTRLA = 0;
    TCB0.INTCTRL = 0;
    TCB0.INTFLAGS = TCB_CAPT_bm;
    PORTA.OUTCLR = PIN4_bm;
    sei();
}

static void set_mode_idle(void) {
    stop_tcb0();
    stop_tcd0();
    PORTA.OUTCLR = PIN4_bm;
    PORTA.DIRCLR = PIN4_bm;
    g_mode = MODE_IDLE;
}

static void set_mode_servo(void) {
    if (g_mode == MODE_SERVO) return;
    stop_tcd0();
    stop_tcb0();

    PORTA.OUTCLR = PIN4_bm;
    PORTA.DIRSET = PIN4_bm;

    cli();
    g_servo_en = false;
    g_pwm_phase = 0;
    TCB0.CNT = 0;
    TCB0.CCMP = 49999U;
    TCB0.CTRLB = TCB_CNTMODE_INT_gc;
    TCB0.INTFLAGS = TCB_CAPT_bm;
    TCB0.INTCTRL = TCB_CAPT_bm;
    TCB0.CTRLA = TCB_CLKSEL_CLKDIV2_gc | TCB_ENABLE_bm;
    sei();

    g_mode = MODE_SERVO;
}

static void fan_apply_duty(uint8_t pct) {
    if (pct > 100) pct = 100;
    g_fan_pct = pct;

    uint16_t set_val, clr_val;
    if (pct == 0) {
        set_val = 800U;
        clr_val = 799U;
    } else if (pct == 100) {
        set_val = 0U;
        clr_val = 800U;
    } else {
        set_val = 0U;
        clr_val = (uint16_t)pct * 8U;
    }

    while (!(TCD0.STATUS & TCD_CMDRDY_bm)) {}
    TCD0.CMPASET = set_val;
    TCD0.CMPACLR = clr_val;
    TCD0.CTRLE = TCD_SYNCEOC_bm;
}

static void set_mode_fan(void) {
    if (g_mode == MODE_FAN) return;
    stop_tcb0();
    stop_tcd0();

    PORTA.OUTCLR = PIN4_bm;
    PORTA.DIRSET = PIN4_bm;

    TCD0.CTRLB = TCD_WGMODE_ONERAMP_gc;
    TCD0.CMPBCLR = 799U; /* 20 MHz / 800 = 25.000 kHz */
    TCD0.CMPASET = 800U; /* Start at 0% */
    TCD0.CMPACLR = 799U;

    CPU_CCP = CCP_IOREG_gc;
    TCD0.FAULTCTRL = TCD_CMPAEN_bm;

    while (!(TCD0.STATUS & TCD_ENRDY_bm)) {}
    TCD0.CTRLA = TCD_CLKSEL_20MHZ_gc | TCD_CNTPRES_DIV1_gc | TCD_SYNCPRES_DIV1_gc | TCD_ENABLE_bm;

    g_fan_pct = 0;
    g_mode = MODE_FAN;
}

/* ---- ADC Sampling ---- */
static uint16_t adc_read_once(uint8_t muxpos) {
    ADC0.MUXPOS = muxpos;
    ADC0.INTFLAGS = ADC_RESRDY_bm;
    ADC0.COMMAND = ADC_STCONV_bm;
    while (!(ADC0.INTFLAGS & ADC_RESRDY_bm)) {}
    return ADC0.RES;
}

static uint32_t adc_read_sum16(uint8_t muxpos) {
    ADC0.MUXPOS = muxpos;
    _delay_us(120);
    (void)adc_read_once(muxpos);
    uint32_t sum = 0;
    for (uint8_t i = 0; i < 16; i++) sum += adc_read_once(muxpos);
    return sum;
}

static const char *mode_str(ctrl_mode_t m) {
    if (m == MODE_SERVO) return "servo";
    if (m == MODE_FAN)   return "fan";
    return "idle";
}

static void reply_sense(void) {
    uint32_t sum_vref = adc_read_sum16(ADC_MUXPOS_INTREF_gc);
    uint32_t sum_pa5  = adc_read_sum16(ADC_MUXPOS_AIN5_gc);
    uint32_t sum_pa7  = adc_read_sum16(ADC_MUXPOS_AIN7_gc);
    if (sum_vref == 0) sum_vref = 1;

    uint32_t vdd_mv  = (18004800UL + (sum_vref >> 1)) / sum_vref;
    uint32_t vbus_mv = (sum_pa5 * vdd_mv * 2UL + 8184UL) / 16368UL;
    uint32_t ibus_ma = (sum_pa7 * vdd_mv + 8184UL) / 16368UL;

    cli();
    uint16_t fg_hz = g_fg_hz;
    uint32_t up_ms = g_uptime_ms;
    bool s_en = g_servo_en;
    sei();

    uint32_t rpm = (uint32_t)fg_hz * 30UL;
    uint8_t usb_com = (PORTB.IN & PIN5_bm) ? 1 : 0;
    uint8_t pa3 = (PORTA.IN & PIN3_bm) ? 1 : 0;
    uint8_t pa4 = (PORTA.IN & PIN4_bm) ? 1 : 0;

    uart_puts("{\"ok\":true,\"uptime_ms\":");
    uart_put_u32(up_ms);
    uart_puts(",\"vdd_mv\":");
    uart_put_u32(vdd_mv);
    uart_puts(",\"vbus_mv\":");
    uart_put_u32(vbus_mv);
    uart_puts(",\"ibus_ma\":");
    uart_put_u32(ibus_ma);
    uart_puts(",\"usb_com\":");
    uart_put_u32(usb_com);
    uart_puts(",\"led\":");
    uart_put_u32(g_led_duty);
    uart_puts(",\"mode\":\"");
    uart_puts(mode_str(g_mode));
    uart_puts("\",\"servo_en\":");
    uart_puts(s_en ? "true" : "false");
    uart_puts(",\"servo_deg\":");
    uart_put_u32(g_servo_angle);
    uart_puts(",\"fan_pct\":");
    uart_put_u32(g_fan_pct);
    uart_puts(",\"fg_hz\":");
    uart_put_u32(fg_hz);
    uart_puts(",\"rpm\":");
    uart_put_u32(rpm);
    uart_puts(",\"pa3\":");
    uart_put_u32(pa3);
    uart_puts(",\"pa4\":");
    uart_put_u32(pa4);
    uart_puts("}\n");
}

static bool parse_u16(const char *s, uint16_t *out) {
    while (*s == ' ') s++;
    if (*s < '0' || *s > '9') return false;
    uint32_t v = 0;
    while (*s >= '0' && *s <= '9') {
        v = v * 10UL + (uint32_t)(*s - '0');
        if (v > 65535UL) return false;
        s++;
    }
    *out = (uint16_t)v;
    return true;
}

static void handle_line(char *line) {
    /* Uppercase in-place for convenience */
    for (char *p = line; *p; p++) {
        if (*p >= 'a' && *p <= 'z') *p = (char)(*p - 'a' + 'A');
    }

    if (strcmp(line, "PING") == 0) {
        uart_puts("{\"ok\":true,\"fw\":\"core-u-v3-mcp\",\"ver\":\"0.1.0\",\"mcu\":\"attiny1616\",\"mhz\":10}\n");
        return;
    }

    if (strcmp(line, "SENSE") == 0) {
        reply_sense();
        return;
    }

    if (strncmp(line, "LED ", 4) == 0) {
        uint16_t v = 0;
        if (!parse_u16(line + 4, &v) || v > 255U) {
            uart_puts("{\"ok\":false,\"err\":\"led_range_0_255\"}\n");
            return;
        }
        g_led_duty = (uint8_t)v;
        TCA0.SINGLE.CMP1 = g_led_duty;
        uart_puts("{\"ok\":true,\"led\":");
        uart_put_u32(g_led_duty);
        uart_puts("}\n");
        return;
    }

    if (strcmp(line, "MODE IDLE") == 0) {
        set_mode_idle();
        uart_puts("{\"ok\":true,\"mode\":\"idle\"}\n");
        return;
    }
    if (strcmp(line, "MODE SERVO") == 0) {
        set_mode_servo();
        uart_puts("{\"ok\":true,\"mode\":\"servo\"}\n");
        return;
    }
    if (strcmp(line, "MODE FAN") == 0) {
        set_mode_fan();
        uart_puts("{\"ok\":true,\"mode\":\"fan\"}\n");
        return;
    }

    if (strcmp(line, "SERVO OFF") == 0) {
        set_mode_servo();
        cli();
        g_servo_en = false;
        sei();
        uart_puts("{\"ok\":true,\"mode\":\"servo\",\"servo_en\":false}\n");
        return;
    }
    if (strncmp(line, "SERVO ", 6) == 0) {
        uint16_t deg = 0;
        if (!parse_u16(line + 6, &deg) || deg > 180U) {
            uart_puts("{\"ok\":false,\"err\":\"servo_range_0_180\"}\n");
            return;
        }
        set_mode_servo();
        g_servo_angle = (uint8_t)deg;
        uint16_t us = (uint16_t)(600U + deg * 10U);
        cli();
        g_pulse_us = us;
        g_servo_en = true;
        sei();
        uart_puts("{\"ok\":true,\"mode\":\"servo\",\"servo_en\":true,\"servo_deg\":");
        uart_put_u32(g_servo_angle);
        uart_puts(",\"pulse_us\":");
        uart_put_u32(us);
        uart_puts("}\n");
        return;
    }

    if (strncmp(line, "FAN ", 4) == 0) {
        uint16_t pct = 0;
        if (!parse_u16(line + 4, &pct) || pct > 100U) {
            uart_puts("{\"ok\":false,\"err\":\"fan_range_0_100\"}\n");
            return;
        }
        set_mode_fan();
        fan_apply_duty((uint8_t)pct);
        uart_puts("{\"ok\":true,\"mode\":\"fan\",\"fan_pct\":");
        uart_put_u32(g_fan_pct);
        uart_puts("}\n");
        return;
    }

    uart_puts("{\"ok\":false,\"err\":\"unknown_cmd\"}\n");
}

int main(void) {
    clock_init_10mhz();
    led_init();
    adc_init();
    systick_and_tach_init();
    uart_init();
    set_mode_idle();
    sei();

    /* Brief boot blink on amber MCU LED so power-on is visually obvious */
    TCA0.SINGLE.CMP1 = 180;
    _delay_ms(120);
    TCA0.SINGLE.CMP1 = g_led_duty;

    char buf[64];
    uint8_t idx = 0;

    while (1) {
        if (USART0.STATUS & USART_RXCIF_bm) {
            uint8_t ch = USART0.RXDATAL;
            if (ch == '\r' || ch == '\n') {
                if (idx > 0) {
                    buf[idx] = '\0';
                    handle_line(buf);
                    idx = 0;
                }
            } else if (idx < (sizeof(buf) - 1U)) {
                buf[idx++] = (char)ch;
            }
        }
    }
}
