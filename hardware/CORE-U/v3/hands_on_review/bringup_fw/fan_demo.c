/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 + Waveshare FAN-4020-PWM-5V (25kHz PWM + RPM Tach + Live IBUS)
 * Target: ATtiny1616-MNR @ 10 MHz internal (TCD0 @ 20 MHz -> 25.000 kHz PWM)
 *
 * Wiring (4 jumpers):
 *   Fan Black  (GND) -> CN1001 Pin 1  (GND)
 *   Fan Red    (5V)  -> CN1001 Pin 17 (5V)
 *   Fan Yellow (PWM) -> CN1001 Pin 6  (DE  / PA4 = TCD0 WOA, 25 kHz PWM)
 *   Fan Blue   (FG)  -> CN1001 Pin 4  (CLK / PA3, internal 3.3V pull-up, open-drain tach)
 *   (Note: some batches swap Yellow & Blue; if speed doesn't change / RPM stays 0, swap them!)
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/delay.h>
#include <stdint.h>
#include <stdbool.h>

static volatile uint16_t g_fg_pulses = 0;
static volatile uint16_t g_ms_ticks  = 0;

/* FG tachometer falling-edge counter on PA3 (CN1001 Pin 4) */
ISR(PORTA_PORT_vect) {
    if (PORTA.INTFLAGS & PIN3_bm) {
        PORTA.INTFLAGS = PIN3_bm;
        g_fg_pulses++;
    }
}

/* Accurate 1.000 ms tick on TCB0 (10 MHz / 2 / 5000 = 1000 Hz) */
ISR(TCB0_INT_vect) {
    TCB0.INTFLAGS = TCB_CAPT_bm;
    g_ms_ticks++;
}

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

static void uart_put_u32_pad(uint32_t v, uint8_t width) {
    char buf[11];
    uint8_t i = 0;
    if (v == 0) {
        buf[i++] = '0';
    } else {
        while (v > 0 && i < sizeof(buf)) {
            buf[i++] = (char)('0' + (v % 10UL));
            v /= 10UL;
        }
    }
    while (i < width) {
        uart_putc(' ');
        width--;
    }
    while (i > 0) uart_putc(buf[--i]);
}

static void led_pwm_init(void) {
    PORTB.DIRSET = PIN4_bm;
    PORTMUX.CTRLC |= PORTMUX_TCA01_bm;
    TCA0.SINGLE.PER = 255;
    TCA0.SINGLE.CMP1 = 64;
    TCA0.SINGLE.CTRLB = TCA_SINGLE_CMP1EN_bm | TCA_SINGLE_WGMODE_SINGLESLOPE_gc;
    TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV64_gc | TCA_SINGLE_ENABLE_bm;
}

static void adc_init(void) {
    PORTA.PIN5CTRL = PORT_ISC_INPUT_DISABLE_gc;
    PORTA.PIN7CTRL = PORT_ISC_INPUT_DISABLE_gc;

    VREF.CTRLA = VREF_ADC0REFSEL_1V1_gc;
    VREF.CTRLB |= VREF_ADC0REFEN_bm;

    ADC0.CTRLB = ADC_SAMPNUM_ACC1_gc;
    ADC0.CTRLC = ADC_SAMPCAP_bm | ADC_REFSEL_VDDREF_gc | ADC_PRESC_DIV16_gc;
    ADC0.CTRLD = ADC_INITDLY_DLY32_gc;
    ADC0.SAMPCTRL = 16;
    ADC0.CTRLA = ADC_ENABLE_bm;
    _delay_ms(1);
}

/* TCD0 @ 20 MHz -> 25.000 kHz hardware PWM on PA4 (WOA) */
static void fan_pwm_init(void) {
    PORTA.DIRSET = PIN4_bm;
    PORTA.OUTCLR = PIN4_bm;

    TCD0.CTRLA = 0; /* Disable before configuring */
    while (!(TCD0.STATUS & TCD_ENRDY_bm)) {}

    TCD0.CTRLB = TCD_WGMODE_ONERAMP_gc;
    TCD0.CMPBCLR = 799U; /* 20 MHz / 800 = 25.000 kHz */
    TCD0.CMPASET = 0U;
    TCD0.CMPACLR = 400U; /* Default 50% */

    CPU_CCP = CCP_IOREG_gc;
    TCD0.FAULTCTRL = TCD_CMPAEN_bm; /* Enable WOA output on PA4 */

    while (!(TCD0.STATUS & TCD_ENRDY_bm)) {}
    TCD0.CTRLA = TCD_CLKSEL_20MHZ_gc | TCD_CNTPRES_DIV1_gc | TCD_SYNCPRES_DIV1_gc | TCD_ENABLE_bm;
}

static void fan_set_duty(uint8_t pct) {
    if (pct > 100) pct = 100;

    uint16_t set_val, clr_val;
    if (pct == 0) {
        set_val = 800U; /* Never turns HIGH -> solid 0% */
        clr_val = 799U;
    } else if (pct == 100) {
        set_val = 0U;   /* Always HIGH -> solid 100% */
        clr_val = 800U;
    } else {
        set_val = 0U;
        clr_val = (uint16_t)pct * 8U; /* 8..792 out of 800 */
    }

    while (!(TCD0.STATUS & TCD_CMDRDY_bm)) {}
    TCD0.CMPASET = set_val;
    TCD0.CMPACLR = clr_val;
    TCD0.CTRLE = TCD_SYNCEOC_bm;

    /* Reflect duty on amber MCU LED */
    TCA0.SINGLE.CMP1 = (uint8_t)(8U + ((uint16_t)pct * 247U) / 100U);
}

static void fan_tach_init(void) {
    /* PA3 (CN1001 Pin 4): input with internal 3.3V pull-up, falling-edge interrupt */
    PORTA.DIRCLR = PIN3_bm;
    PORTA.INTFLAGS = PIN3_bm;
    PORTA.PIN3CTRL = PORT_PULLUPEN_bm | PORT_ISC_FALLING_gc;

    /* TCB0: 1.000 ms tick (10 MHz / 2 = 5 MHz -> 5000 ticks = 1 ms) */
    TCB0.CCMP = 4999U;
    TCB0.CTRLB = TCB_CNTMODE_INT_gc;
    TCB0.INTCTRL = TCB_CAPT_bm;
    TCB0.CTRLA = TCB_CLKSEL_CLKDIV2_gc | TCB_ENABLE_bm;
}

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

static void print_help(void) {
    uart_puts("\r\n=== ADX CORE-U v3 + FAN-4020-PWM-5V (25kHz PWM + RPM + IBUS) ===\r\n");
    uart_puts("Keys: [0]=0% [1]=10% [2]=20% .. [9]=90% [f]=100% [-/+]=step 5% [?]=help\r\n");
}

static void print_telemetry(uint8_t duty_pct, uint16_t pulses_per_sec) {
    uint32_t sum_vref = adc_read_sum16(ADC_MUXPOS_INTREF_gc);
    uint32_t sum_pa5  = adc_read_sum16(ADC_MUXPOS_AIN5_gc);
    uint32_t sum_pa7  = adc_read_sum16(ADC_MUXPOS_AIN7_gc);
    if (sum_vref == 0) sum_vref = 1;

    uint32_t vdd_mv  = (18004800UL + (sum_vref >> 1)) / sum_vref;
    uint32_t vbus_mv = (sum_pa5 * vdd_mv * 2UL + 8184UL) / 16368UL;
    uint32_t ibus_ma = (sum_pa7 * vdd_mv + 8184UL) / 16368UL;

    /* Standard 4-pin fan = 2 pulses per revolution -> RPM = Hz * 30 */
    uint32_t rpm = (uint32_t)pulses_per_sec * 30UL;

    uart_puts("[FAN] PWM=");
    uart_put_u32_pad(duty_pct, 3);
    uart_puts("% | RPM=");
    uart_put_u32_pad(rpm, 5);
    uart_puts(" (");
    uart_put_u32_pad(pulses_per_sec, 3);
    uart_puts("Hz) | VBUS=");
    uart_put_u32_pad(vbus_mv, 4);
    uart_puts("mV | IBUS=");
    uart_put_u32_pad(ibus_ma, 4);
    uart_puts("mA [");

    /* 20-char bar graph: 15 mA per '#' (0..300 mA) */
    uint8_t bars = (ibus_ma >= 300UL) ? 20 : (uint8_t)(ibus_ma / 15UL);
    for (uint8_t i = 0; i < 20; i++) {
        uart_putc(i < bars ? '#' : ' ');
    }
    uart_puts("]\r\n");
}

int main(void) {
    clock_init_10mhz();
    led_pwm_init();
    adc_init();
    uart_init();
    fan_pwm_init();
    fan_tach_init();
    sei();

    uint8_t duty = 50;
    fan_set_duty(duty);
    print_help();

    while (1) {
        if (USART0.STATUS & USART_RXCIF_bm) {
            uint8_t ch = USART0.RXDATAL;
            bool changed = false;
            if (ch >= '0' && ch <= '9') {
                duty = (uint8_t)((ch - '0') * 10U);
                changed = true;
            } else if (ch == 'f' || ch == 'F') {
                duty = 100;
                changed = true;
            } else if (ch == '-' || ch == ',') {
                duty = (duty >= 5) ? (uint8_t)(duty - 5) : 0;
                changed = true;
            } else if (ch == '+' || ch == '=' || ch == '.') {
                duty = (duty <= 95) ? (uint8_t)(duty + 5) : 100;
                changed = true;
            } else if (ch == '?') {
                print_help();
            }

            if (changed) {
                fan_set_duty(duty);
                uart_puts("[CMD] PWM -> ");
                uart_put_u32_pad(duty, 3);
                uart_puts("%\r\n");
            }
        }

        /* Every exact 1000 ms, snapshot FG pulse count and print telemetry */
        cli();
        uint16_t ms = g_ms_ticks;
        uint16_t pulses = 0;
        bool tick_1s = false;
        if (ms >= 1000U) {
            g_ms_ticks = (uint16_t)(ms - 1000U);
            pulses = g_fg_pulses;
            g_fg_pulses = 0;
            tick_1s = true;
        }
        sei();

        if (tick_1s) {
            print_telemetry(duty, pulses);
        }
    }
}
