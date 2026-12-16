/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 Pattern A Demo #1: Standalone Beacon Firmware
 * Target: ATtiny1616-MNR @ 10 MHz internal
 *
 * Purpose:
 *   Demonstrates Pattern B -> Pattern A flashing over CH0 (SerialUPDI)
 *   and live raw UART log observation over CH1 (115200 8N1) via core_u_serial_read.
 *   Holds PA4 (CN1001 Pin 6) active-LOW so any connected 4-pin PWM fan stays quietly at 0 RPM.
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <util/delay.h>
#include <stdint.h>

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

static uint16_t adc_read_once(uint8_t muxpos) {
    ADC0.MUXPOS = muxpos;
    ADC0.INTFLAGS = ADC_RESRDY_bm;
    ADC0.COMMAND = ADC_STCONV_bm;
    while (!(ADC0.INTFLAGS & ADC_RESRDY_bm)) {}
    return ADC0.RES;
}

static uint32_t adc_read_sum8(uint8_t muxpos) {
    ADC0.MUXPOS = muxpos;
    _delay_us(120);
    (void)adc_read_once(muxpos);
    uint32_t sum = 0;
    for (uint8_t i = 0; i < 8; i++) sum += adc_read_once(muxpos);
    return sum;
}

int main(void) {
    clock_init_10mhz();
    uart_init();
    adc_init();

    /* Keep PA4 (CN1001 Pin 6) active-LOW so a connected 4-pin PWM fan stays silent at 0 RPM */
    PORTA.OUTCLR = PIN4_bm;
    PORTA.DIRSET = PIN4_bm;

    /* Amber MCU LED on PB4 */
    PORTB.DIRSET = PIN4_bm;

    /* M5 Button on PC3 (CN1001 Pin 12) */
    PORTC.DIRCLR = PIN3_bm;
    PORTC.PIN3CTRL = PORT_PULLUPEN_bm;

    uart_puts("[DEMO_BEACON] Pattern A firmware booted (ATtiny1616 @ 10MHz, PA4=LOW silent)\n");

    uint32_t seq = 0;
    while (1) {
        /* Double-blink heartbeat on amber LED */
        PORTB.OUTSET = PIN4_bm; _delay_ms(60);
        PORTB.OUTCLR = PIN4_bm; _delay_ms(80);
        PORTB.OUTSET = PIN4_bm; _delay_ms(60);
        PORTB.OUTCLR = PIN4_bm; _delay_ms(300);

        uint32_t sv = adc_read_sum8(ADC_MUXPOS_INTREF_gc);
        uint32_t sp = adc_read_sum8(ADC_MUXPOS_AIN5_gc);
        uint32_t si = adc_read_sum8(ADC_MUXPOS_AIN7_gc);
        if (sv == 0) sv = 1;
        uint32_t vdd_mv  = (9002400UL + (sv >> 1)) / sv;
        uint32_t vbus_mv = (sp * vdd_mv * 2UL + 4092UL) / 8184UL;
        uint32_t ibus_ma = (si * vdd_mv + 4092UL) / 8184UL;
        uint8_t btn = (PORTC.IN & PIN3_bm) ? 0 : 1;

        uart_puts("[DEMO_BEACON] seq=");
        uart_put_u32(seq++);
        uart_puts(" vdd_mv=");
        uart_put_u32(vdd_mv);
        uart_puts(" vbus_mv=");
        uart_put_u32(vbus_mv);
        uart_puts(" ibus_ma=");
        uart_put_u32(ibus_ma);
        uart_puts(" btn=");
        uart_put_u32(btn);
        uart_puts("\n");
    }
}
