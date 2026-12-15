/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 + M5StickC SPK HAT (PAM8303) DAC Audio & IBUS Demo
 * Target: ATtiny1616-MNR @ 10 MHz internal
 *
 * Wiring (4 jumpers, SPK HAT speaker grille facing you, pins pointing down):
 *   SPK Pin 1 (leftmost, GND)  -> CN1001 Pin 1  (GND)
 *   SPK Pin 2 (5VO)            -> CN1001 Pin 17 (5V)
 *   SPK Pin 3 (G26 / IN-)      -> CN1001 Pin 2  (AIN / PA6 = DAC0 OUT)
 *   SPK Pin 5 (G0  / SD)       -> CN1001 Pin 4  (CLK / PA3 = Amp Enable)
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/pgmspace.h>
#include <util/delay.h>
#include <stdint.h>
#include <stdbool.h>

/* 64-entry quarter-to-full sine wave (signed -127..+127) */
static const int8_t SINE64[64] PROGMEM = {
      0,  12,  25,  37,  49,  60,  71,  81,
     90,  98, 106, 112, 117, 122, 125, 126,
    127, 126, 125, 122, 117, 112, 106,  98,
     90,  81,  71,  60,  49,  37,  25,  12,
      0, -12, -25, -37, -49, -60, -71, -81,
    -90, -98,-106,-112,-117,-122,-125,-126,
   -127,-126,-125,-122,-117,-112,-106, -98,
    -90, -81, -71, -60, -49, -37, -25, -12
};

/* DDS synth state (16 kHz sample rate) */
static volatile uint16_t g_phase = 0;
static volatile uint16_t g_phase_inc = 0;
static volatile uint16_t g_tone_ticks = 0; /* in 16 kHz ticks */
static volatile uint8_t  g_vol_shift = 2;  /* 2=LOW(1/4), 1=MID(1/2), 0=HIGH(1/1) */

ISR(TCB0_INT_vect) {
    TCB0.INTFLAGS = TCB_CAPT_bm;

    if (g_tone_ticks > 0) {
        g_tone_ticks--;
        g_phase += g_phase_inc;
        int8_t s = (int8_t)pgm_read_byte(&SINE64[(g_phase >> 10) & 63U]);
        int16_t scaled = (int16_t)s >> g_vol_shift;
        DAC0.DATA = (uint8_t)(128 + scaled);
        if (g_tone_ticks == 0) {
            DAC0.DATA = 128;
            PORTA.OUTCLR = PIN3_bm; /* Mute PAM8303 */
            TCA0.SINGLE.CMP1 = 16;  /* Idle dim amber LED */
        }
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

static void led_pwm_init(void) {
    PORTB.DIRSET = PIN4_bm;
    PORTMUX.CTRLC |= PORTMUX_TCA01_bm;
    TCA0.SINGLE.PER = 255;
    TCA0.SINGLE.CMP1 = 16;
    TCA0.SINGLE.CTRLB = TCA_SINGLE_CMP1EN_bm | TCA_SINGLE_WGMODE_SINGLESLOPE_gc;
    TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV64_gc | TCA_SINGLE_ENABLE_bm;
}

static void adc_dac_init(void) {
    PORTA.PIN5CTRL = PORT_ISC_INPUT_DISABLE_gc;
    PORTA.PIN6CTRL = PORT_ISC_INPUT_DISABLE_gc;
    PORTA.PIN7CTRL = PORT_ISC_INPUT_DISABLE_gc;

    /* PA3 = PAM8303 SD (Enable: HIGH=ON, LOW=Mute) */
    PORTA.OUTCLR = PIN3_bm;
    PORTA.DIRSET = PIN3_bm;

    /* 1.1V VREF for both ADC INTREF and DAC0 (safe, clean audio amplitude) */
    VREF.CTRLA = VREF_ADC0REFSEL_1V1_gc | VREF_DAC0REFSEL_1V1_gc;
    VREF.CTRLB |= VREF_ADC0REFEN_bm | VREF_DAC0REFEN_bm;

    /* DAC0 on PA6 (CN1001 Pin 2) */
    DAC0.DATA = 128;
    DAC0.CTRLA = DAC_ENABLE_bm | DAC_OUTEN_bm;

    /* ADC0 */
    ADC0.CTRLB = ADC_SAMPNUM_ACC1_gc;
    ADC0.CTRLC = ADC_SAMPCAP_bm | ADC_REFSEL_VDDREF_gc | ADC_PRESC_DIV16_gc;
    ADC0.CTRLD = ADC_INITDLY_DLY32_gc;
    ADC0.SAMPCTRL = 16;
    ADC0.CTRLA = ADC_ENABLE_bm;
    _delay_ms(1);
}

static void synth_timer_init(void) {
    /* TCB0 periodic interrupt @ 16 kHz (10 MHz / 625) */
    TCB0.CCMP = 624;
    TCB0.CTRLB = TCB_CNTMODE_INT_gc;
    TCB0.INTCTRL = TCB_CAPT_bm;
    TCB0.CTRLA = TCB_ENABLE_bm;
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

static void print_power(const char *tag) {
    uint32_t sum_vref = adc_read_sum16(ADC_MUXPOS_INTREF_gc);
    uint32_t sum_pa5  = adc_read_sum16(ADC_MUXPOS_AIN5_gc);
    uint32_t sum_pa7  = adc_read_sum16(ADC_MUXPOS_AIN7_gc);
    if (sum_vref == 0) sum_vref = 1;

    uint32_t vdd_mv  = (18004800UL + (sum_vref >> 1)) / sum_vref;
    uint32_t vbus_mv = (sum_pa5 * vdd_mv * 2UL + 8184UL) / 16368UL;
    uint32_t ibus_ma = (sum_pa7 * vdd_mv + 8184UL) / 16368UL;

    uart_puts("[");
    uart_puts(tag);
    uart_puts("] VDD=");
    uart_put_u32(vdd_mv);
    uart_puts("mV | VBUS=");
    uart_put_u32(vbus_mv);
    uart_puts("mV | IBUS=");
    uart_put_u32(ibus_ma);
    uart_puts("mA\r\n");
}

static void play_tone(uint16_t freq_hz, uint16_t duration_ms) {
    uint16_t inc = (uint16_t)(((uint32_t)freq_hz * 65536UL) / 16000UL);
    uint16_t ticks = (uint16_t)(duration_ms * 16U); /* up to ~4000 ms */

    cli();
    g_phase_inc = inc;
    g_tone_ticks = ticks;
    PORTA.OUTSET = PIN3_bm; /* Enable PAM8303 */
    TCA0.SINGLE.CMP1 = 220; /* Bright amber LED while playing */
    sei();
}

static void wait_tone_done(void) {
    while (1) {
        cli();
        uint16_t rem = g_tone_ticks;
        sei();
        if (rem == 0) break;
        _delay_ms(5);
    }
}

static void play_chime(void) {
    static const uint16_t notes[] = { 523, 659, 784, 1047 }; /* C5 E5 G5 C6 */
    for (uint8_t i = 0; i < 4; i++) {
        play_tone(notes[i], (i == 3) ? 260 : 120);
        wait_tone_done();
        _delay_ms(25);
    }
}

static void print_help(void) {
    uart_puts("\r\n=== ADX CORE-U v3 + SPK HAT (PAM8303) DAC Audio Demo ===\r\n");
    uart_puts("Keys: [a s d f g h j k]=Do..Do  [t]=2s 440Hz + live IBUS  [m]=chime  [v]=volume  [p]=power  [?]=help\r\n");
}

int main(void) {
    clock_init_10mhz();
    led_pwm_init();
    adc_dac_init();
    uart_init();
    synth_timer_init();
    sei();

    print_help();
    print_power("IDLE");
    play_chime();
    print_power("AFTER_CHIME");

    while (1) {
        if (USART0.STATUS & USART_RXCIF_bm) {
            uint8_t ch = USART0.RXDATAL;
            uint16_t freq = 0;
            const char *name = 0;

            switch (ch) {
                case 'a': freq = 523;  name = "C5"; break;
                case 's': freq = 587;  name = "D5"; break;
                case 'd': freq = 659;  name = "E5"; break;
                case 'f': freq = 698;  name = "F5"; break;
                case 'g': freq = 784;  name = "G5"; break;
                case 'h': freq = 880;  name = "A5"; break;
                case 'j': freq = 988;  name = "B5"; break;
                case 'k': freq = 1047; name = "C6"; break;
                case 'm':
                    uart_puts("[CMD] Chime!\r\n");
                    play_chime();
                    print_power("IDLE");
                    break;
                case 't':
                    uart_puts("[CMD] 440Hz 2.0s test tone (watch IBUS jump!)\r\n");
                    print_power("BEFORE");
                    play_tone(440, 2000);
                    for (uint8_t i = 0; i < 8; i++) {
                        _delay_ms(220);
                        print_power("PLAYING");
                    }
                    wait_tone_done();
                    _delay_ms(100);
                    print_power("MUTED");
                    break;
                case 'v':
                    cli();
                    g_vol_shift = (g_vol_shift == 0) ? 2 : (uint8_t)(g_vol_shift - 1);
                    uint8_t vs = g_vol_shift;
                    sei();
                    uart_puts("[CMD] Volume -> ");
                    uart_puts(vs == 2 ? "LOW\r\n" : (vs == 1 ? "MID\r\n" : "HIGH\r\n"));
                    play_tone(880, 120);
                    break;
                case 'p':
                    print_power("NOW");
                    break;
                case '?':
                    print_help();
                    break;
                default:
                    break;
            }

            if (freq > 0) {
                play_tone(freq, 300);
                _delay_ms(80);
                print_power(name);
            }
        }
        _delay_ms(1);
    }
}
