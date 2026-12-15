/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 + MG90S Servo & Live Torque/Current Monitor Demo
 * Target: ATtiny1616-MNR @ 10 MHz internal
 *
 * Wiring (3 jumpers):
 *   MG90S Brown  (GND) -> CN1001 Pin 1  (GND)
 *   MG90S Red    (5V)  -> CN1001 Pin 17 (5V)
 *   MG90S Orange (PWM) -> CN1001 Pin 6  (DE / PA4, 50Hz 600..2400us)
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/delay.h>
#include <stdint.h>
#include <stdbool.h>

/* Servo PWM state machine on PA4 (TCB0 @ 5 MHz = 5 ticks/us) */
static volatile uint16_t g_pulse_us = 1500; /* 600..2400 us */
static volatile bool     g_servo_en = true;
static volatile uint8_t  g_pwm_phase = 0;

ISR(TCB0_INT_vect) {
    TCB0.INTFLAGS = TCB_CAPT_bm;

    if (g_pwm_phase == 0) {
        /* Start HIGH pulse */
        uint16_t p = g_pulse_us;
        if (g_servo_en) {
            PORTA.OUTSET = PIN4_bm;
        } else {
            PORTA.OUTCLR = PIN4_bm;
        }
        TCB0.CCMP = (uint16_t)(p * 5U - 1U);
        g_pwm_phase = 1;
    } else if (g_pwm_phase == 1) {
        /* End HIGH pulse, first half of LOW period (10000 - p us) */
        PORTA.OUTCLR = PIN4_bm;
        uint16_t p = g_pulse_us;
        TCB0.CCMP = (uint16_t)((10000U - p) * 5U - 1U);
        g_pwm_phase = 2;
    } else {
        /* Second half of LOW period (10000 us) -> total 20.000 ms (50 Hz) */
        PORTA.OUTCLR = PIN4_bm;
        TCB0.CCMP = 49999U;
        g_pwm_phase = 0;
    }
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
    TCA0.SINGLE.CMP1 = 16;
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

static void servo_init(void) {
    PORTA.OUTCLR = PIN4_bm;
    PORTA.DIRSET = PIN4_bm; /* CN1001 Pin 6 (DE / PA4) */

    TCB0.CCMP = 49999U;
    TCB0.CTRLB = TCB_CNTMODE_INT_gc;
    TCB0.INTCTRL = TCB_CAPT_bm;
    TCB0.CTRLA = TCB_CLKSEL_CLKDIV2_gc | TCB_ENABLE_bm; /* 5 MHz */
}

static void servo_set_angle(uint8_t deg) {
    if (deg > 180) deg = 180;
    uint16_t us = (uint16_t)(600U + (uint16_t)deg * 10U); /* 600..2400 us */
    cli();
    g_pulse_us = us;
    g_servo_en = true;
    sei();
}

static void servo_detach(void) {
    cli();
    g_servo_en = false;
    sei();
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
    uart_puts("\r\n=== ADX CORE-U v3 + MG90S Servo & Live Torque/Current Demo ===\r\n");
    uart_puts("Keys: [1]=0deg [2]=45deg [3]=90deg [4]=135deg [5]=180deg [-/+]=step 10deg\r\n");
    uart_puts("      [s]=toggle auto sweep  [x]=detach(free)  [p]=print  [?]=help\r\n");
}

static void sample_and_print(uint8_t angle, bool en, bool sweep) {
    uint32_t sum_vref = adc_read_sum16(ADC_MUXPOS_INTREF_gc);
    uint32_t sum_pa5  = adc_read_sum16(ADC_MUXPOS_AIN5_gc);
    uint32_t sum_pa7  = adc_read_sum16(ADC_MUXPOS_AIN7_gc);
    if (sum_vref == 0) sum_vref = 1;

    uint32_t vdd_mv  = (18004800UL + (sum_vref >> 1)) / sum_vref;
    uint32_t vbus_mv = (sum_pa5 * vdd_mv * 2UL + 8184UL) / 16368UL;
    uint32_t ibus_ma = (sum_pa7 * vdd_mv + 8184UL) / 16368UL;

    /* Map IBUS (0..500 mA) to amber MCU LED brightness */
    uint32_t led = (ibus_ma > 500UL) ? 255UL : (8UL + (ibus_ma * 247UL) / 500UL);
    TCA0.SINGLE.CMP1 = (uint8_t)led;

    uart_puts("[SERVO] ");
    if (!en) {
        uart_puts("DETACHED       ");
    } else {
        uart_put_u32_pad(angle, 3);
        uart_puts("deg (");
        uart_put_u32_pad(600U + (uint16_t)angle * 10U, 4);
        uart_puts("us)");
    }
    uart_puts(sweep ? " [SWP]" : "      ");
    uart_puts(" | VBUS=");
    uart_put_u32_pad(vbus_mv, 4);
    uart_puts("mV | IBUS=");
    uart_put_u32_pad(ibus_ma, 4);
    uart_puts("mA [");

    /* 20-char bar graph: 25 mA per '#' (0..500 mA) */
    uint8_t bars = (ibus_ma >= 500UL) ? 20 : (uint8_t)(ibus_ma / 25UL);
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
    servo_init();
    sei();

    uint8_t angle = 90;
    bool servo_en = true;
    bool sweep = false;
    int8_t sweep_dir = 2;

    servo_set_angle(angle);
    print_help();
    sample_and_print(angle, servo_en, sweep);

    uint16_t ms = 0;
    while (1) {
        if (USART0.STATUS & USART_RXCIF_bm) {
            uint8_t ch = USART0.RXDATAL;
            bool changed = false;
            switch (ch) {
                case '1': sweep = false; angle = 0;   servo_en = true; changed = true; break;
                case '2': sweep = false; angle = 45;  servo_en = true; changed = true; break;
                case '3': sweep = false; angle = 90;  servo_en = true; changed = true; break;
                case '4': sweep = false; angle = 135; servo_en = true; changed = true; break;
                case '5': sweep = false; angle = 180; servo_en = true; changed = true; break;
                case '-':
                case ',':
                    sweep = false;
                    angle = (angle >= 10) ? (uint8_t)(angle - 10) : 0;
                    servo_en = true;
                    changed = true;
                    break;
                case '+':
                case '=':
                case '.':
                    sweep = false;
                    angle = (angle <= 170) ? (uint8_t)(angle + 10) : 180;
                    servo_en = true;
                    changed = true;
                    break;
                case 's':
                case 'S':
                    sweep = !sweep;
                    if (sweep) {
                        servo_en = true;
                        servo_set_angle(angle);
                    }
                    uart_puts(sweep ? "[CMD] Sweep ON\r\n" : "[CMD] Sweep OFF\r\n");
                    break;
                case 'x':
                case 'X':
                    sweep = false;
                    servo_en = false;
                    servo_detach();
                    uart_puts("[CMD] Servo DETACHED\r\n");
                    break;
                case 'p':
                case 'P':
                    sample_and_print(angle, servo_en, sweep);
                    break;
                case '?':
                    print_help();
                    break;
                default:
                    break;
            }
            if (changed) {
                servo_set_angle(angle);
                sample_and_print(angle, servo_en, sweep);
            }
        }

        _delay_ms(1);
        ms++;

        /* Smooth sweep step every 25 ms */
        if (sweep && (ms % 25U == 0)) {
            int16_t next = (int16_t)angle + sweep_dir;
            if (next >= 160) { next = 160; sweep_dir = -2; }
            if (next <= 20)  { next = 20;  sweep_dir = 2;  }
            angle = (uint8_t)next;
            servo_set_angle(angle);
        }

        /* Stream VBUS & IBUS every 400 ms */
        if (ms >= 400) {
            ms = 0;
            sample_and_print(angle, servo_en, sweep);
        }
    }
}
