/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 (Rev 1.3) Bring-Up Test Firmware
 * Target: ATtiny1616-MNR @ 10 MHz internal (20 MHz / 2, 3.3V SOA)
 *
 * Verified peripherals:
 *   - Clock     : 20 MHz internal / 2 = 10 MHz
 *   - MCU LED   : PB4 (TCA0 WO1 Alt -> Q1401 -> LED1301 Amber)
 *   - PC UART   : PB2 (TX) / PB3 (RX) -> CH342K CH1 @ 115200 8N1
 *   - USB_COM   : PB5 input (Active-HIGH when USB-COM connected)
 *   - VDD (3V3) : ADC0 INTREF (1.1V) measured against VDD
 *   - VSENSE    : PA5 (ADC0 AIN5, 0.50 V/V)
 *   - ISENSE    : PA7 (ADC0 AIN7, 1.00 V/A)
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <util/delay.h>
#include <stdint.h>
#include <stdbool.h>

/* ---- Clock (20 MHz / 2 = 10 MHz) ---- */
static void clock_init_10mhz(void) {
    CPU_CCP = CCP_IOREG_gc;
    CLKCTRL.MCLKCTRLB = CLKCTRL_PDIV_2X_gc | CLKCTRL_PEN_bm;
}

/* ---- USART0 (CH1: PB2 TX / PB3 RX, 115200 8N1) ---- */
static void uart_init(void) {
    PORTMUX.CTRLB &= ~PORTMUX_USART0_bm; /* Default pins: PB2 TX, PB3 RX */
    PORTB.OUTSET = PIN2_bm;
    PORTB.DIRSET = PIN2_bm;
    PORTB.DIRCLR = PIN3_bm;

    /* BAUD = (64 * F_CPU) / (16 * 115200) = 347.22 -> 347 (+0.06%) */
    USART0.BAUD = 347;
    USART0.CTRLC = USART_CHSIZE_8BIT_gc;
    USART0.CTRLB = USART_TXEN_bm | USART_RXEN_bm;
}

static void uart_putc(char c) {
    while (!(USART0.STATUS & USART_DREIF_bm)) {
        /* wait */
    }
    USART0.TXDATAL = (uint8_t)c;
}

static void uart_puts(const char *s) {
    while (*s) {
        uart_putc(*s++);
    }
}

static void uart_put_u32(uint32_t v) {
    char buf[11];
    uint8_t i = 0;
    if (v == 0) {
        uart_putc('0');
        return;
    }
    while (v > 0 && i < sizeof(buf)) {
        buf[i++] = (char)('0' + (v % 10UL));
        v /= 10UL;
    }
    while (i > 0) {
        uart_putc(buf[--i]);
    }
}

static void uart_put_hex8(uint8_t v) {
    static const char hex[] = "0123456789ABCDEF";
    uart_putc(hex[(v >> 4) & 0x0F]);
    uart_putc(hex[v & 0x0F]);
}

/* ---- MCU LED PWM (PB4: TCA0 WO1 Alt) ---- */
static void led_pwm_init(void) {
    PORTB.DIRSET = PIN4_bm;
    PORTMUX.CTRLC |= PORTMUX_TCA01_bm; /* Route TCA0 WO1 to PB4 */
    TCA0.SINGLE.PER = 255;
    TCA0.SINGLE.CMP1 = 0;
    TCA0.SINGLE.CTRLB = TCA_SINGLE_CMP1EN_bm | TCA_SINGLE_WGMODE_SINGLESLOPE_gc;
    /* 10 MHz / 64 / 256 ~= 610 Hz PWM */
    TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV64_gc | TCA_SINGLE_ENABLE_bm;
}

static void led_set_duty(uint8_t duty) {
    TCA0.SINGLE.CMP1 = duty;
}

/* ---- USB-COM Detect (PB5, Active-HIGH) ---- */
static void usb_com_det_init(void) {
    PORTB.DIRCLR = PIN5_bm;
}

static bool usb_com_connected(void) {
    return (PORTB.IN & PIN5_bm) != 0;
}

/* ---- ADC0 (VDD reference, 10-bit, 625 kHz ADC clock) ---- */
static void adc_init(void) {
    /* Disable digital input buffers on analog pins PA5 & PA7 */
    PORTA.PIN5CTRL = PORT_ISC_INPUT_DISABLE_gc;
    PORTA.PIN7CTRL = PORT_ISC_INPUT_DISABLE_gc;

    /* Enable 1.1V internal reference continuously for VDD self-check */
    VREF.CTRLA = VREF_ADC0REFSEL_1V1_gc;
    VREF.CTRLB |= VREF_ADC0REFEN_bm;

    ADC0.CTRLB = ADC_SAMPNUM_ACC1_gc;
    ADC0.CTRLC = ADC_SAMPCAP_bm | ADC_REFSEL_VDDREF_gc | ADC_PRESC_DIV16_gc;
    ADC0.CTRLD = ADC_INITDLY_DLY32_gc;
    ADC0.SAMPCTRL = 16; /* Extended sampling for 10k/10k divider & INTREF */
    ADC0.CTRLA = ADC_ENABLE_bm;

    _delay_ms(1);
}

static uint16_t adc_read_once(uint8_t muxpos) {
    ADC0.MUXPOS = muxpos;
    ADC0.INTFLAGS = ADC_RESRDY_bm;
    ADC0.COMMAND = ADC_STCONV_bm;
    while (!(ADC0.INTFLAGS & ADC_RESRDY_bm)) {
        /* wait */
    }
    return ADC0.RES;
}

/* Returns sum of 16 conversions (range 0 .. 16368) */
static uint32_t adc_read_sum16(uint8_t muxpos) {
    ADC0.MUXPOS = muxpos;
    _delay_us(120);
    (void)adc_read_once(muxpos); /* Discard first sample after mux change */
    uint32_t sum = 0;
    for (uint8_t i = 0; i < 16; i++) {
        sum += adc_read_once(muxpos);
    }
    return sum;
}

typedef enum {
    LED_MODE_BREATH = 0,
    LED_MODE_FIXED  = 1
} led_mode_t;

static void print_help(void) {
    uart_puts("\r\n=== ADX CORE-U v3 Bring-Up Test FW (ATtiny1616 @ 10MHz) ===\r\n");
    uart_puts("Commands: [b]=breath [0]=LED 0% [1]=LED 50% [2]=LED 100% [p]=print [?]=help\r\n");
    uart_puts("Any other key echoes back as [ECHO].\r\n");
}

static void print_status(uint32_t sec, led_mode_t mode, uint8_t duty) {
    uint32_t sum_vref = adc_read_sum16(ADC_MUXPOS_INTREF_gc);
    uint32_t sum_pa5  = adc_read_sum16(ADC_MUXPOS_AIN5_gc);
    uint32_t sum_pa7  = adc_read_sum16(ADC_MUXPOS_AIN7_gc);

    if (sum_vref == 0) {
        sum_vref = 1;
    }

    /* VDD [mV] = 1100 * 1023 * 16 / sum_vref */
    uint32_t vdd_mv  = (18004800UL + (sum_vref >> 1)) / sum_vref;
    /* VBUS [mV] = (sum_pa5 / (1023 * 16)) * vdd_mv * 2 */
    uint32_t vbus_mv = (sum_pa5 * vdd_mv * 2UL + 8184UL) / 16368UL;
    /* IBUS [mA] = (sum_pa7 / (1023 * 16)) * vdd_mv */
    uint32_t ibus_ma = (sum_pa7 * vdd_mv + 8184UL) / 16368UL;

    uint16_t raw_vref = (uint16_t)((sum_vref + 8UL) >> 4);
    uint16_t raw_pa5  = (uint16_t)((sum_pa5  + 8UL) >> 4);
    uint16_t raw_pa7  = (uint16_t)((sum_pa7  + 8UL) >> 4);
    uint8_t  usb_det  = usb_com_connected() ? 1 : 0;

    uart_puts("[t=");
    uart_put_u32(sec);
    uart_puts("s] VDD(3V3)=");
    uart_put_u32(vdd_mv);
    uart_puts("mV(raw=");
    uart_put_u32(raw_vref);
    uart_puts(") | VBUS(PA5)=");
    uart_put_u32(vbus_mv);
    uart_puts("mV(raw=");
    uart_put_u32(raw_pa5);
    uart_puts(") | IBUS(PA7)=");
    uart_put_u32(ibus_ma);
    uart_puts("mA(raw=");
    uart_put_u32(raw_pa7);
    uart_puts(") | USB_COM(PB5)=");
    uart_put_u32(usb_det);
    uart_puts(" | LED=");
    uart_puts(mode == LED_MODE_BREATH ? "BREATH(" : "FIXED(");
    uart_put_u32(duty);
    uart_puts(")\r\n");
}

int main(void) {
    clock_init_10mhz();
    led_pwm_init();
    usb_com_det_init();
    adc_init();
    uart_init();

    led_mode_t led_mode = LED_MODE_BREATH;
    uint8_t fixed_duty = 0;
    uint8_t current_duty = 0;

    uint32_t seconds = 0;
    uint16_t ms_in_sec = 0;
    uint16_t breath_phase = 0; /* 0..511 */

    print_help();
    print_status(seconds, led_mode, current_duty);

    while (1) {
        /* Poll UART RX every 1 ms */
        if (USART0.STATUS & USART_RXCIF_bm) {
            uint8_t ch = USART0.RXDATAL;
            if (ch == '0') {
                led_mode = LED_MODE_FIXED;
                fixed_duty = 0;
                current_duty = 0;
                led_set_duty(0);
                uart_puts("[CMD] LED -> FIXED 0%\r\n");
            } else if (ch == '1') {
                led_mode = LED_MODE_FIXED;
                fixed_duty = 128;
                current_duty = 128;
                led_set_duty(128);
                uart_puts("[CMD] LED -> FIXED 50%\r\n");
            } else if (ch == '2') {
                led_mode = LED_MODE_FIXED;
                fixed_duty = 255;
                current_duty = 255;
                led_set_duty(255);
                uart_puts("[CMD] LED -> FIXED 100%\r\n");
            } else if (ch == 'b' || ch == 'B') {
                led_mode = LED_MODE_BREATH;
                uart_puts("[CMD] LED -> BREATH\r\n");
            } else if (ch == 'p' || ch == 'P') {
                print_status(seconds, led_mode, current_duty);
            } else if (ch == '?') {
                print_help();
            } else if (ch != '\r' && ch != '\n') {
                uart_puts("[ECHO] '");
                if (ch >= 0x20 && ch <= 0x7E) {
                    uart_putc((char)ch);
                } else {
                    uart_putc('.');
                }
                uart_puts("' (0x");
                uart_put_hex8(ch);
                uart_puts(")\r\n");
            }
        }

        /* Update LED every 8 ms */
        if ((ms_in_sec & 0x07U) == 0) {
            if (led_mode == LED_MODE_BREATH) {
                if (usb_com_connected()) {
                    /* Smooth breathing when USB-COM is connected */
                    uint16_t v = (breath_phase < 256) ? breath_phase : (511 - breath_phase);
                    /* Gamma-like quadratic curve for nicer visual fade */
                    current_duty = (uint8_t)((v * v) >> 8);
                    breath_phase = (breath_phase + 2) & 511U;
                } else {
                    /* Double-blink pattern when USB-COM is disconnected (PB5=LOW check) */
                    bool on = (ms_in_sec < 100) || (ms_in_sec >= 200 && ms_in_sec < 300);
                    current_duty = on ? 180 : 0;
                }
                led_set_duty(current_duty);
            } else {
                current_duty = fixed_duty;
                led_set_duty(current_duty);
            }
        }

        _delay_ms(1);
        ms_in_sec++;
        if (ms_in_sec >= 1000) {
            ms_in_sec = 0;
            seconds++;
            print_status(seconds, led_mode, current_duty);
        }
    }
}
