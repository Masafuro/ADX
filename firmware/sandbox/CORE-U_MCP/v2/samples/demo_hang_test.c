/*
 * Copyright (c) 2026 ADX Project Contributors
 * SPDX-License-Identifier: MIT
 *
 * ADX CORE-U v3 Pattern A Demo #2: Intentional Firmware Hang (Self-Recovery Test)
 * Target: ATtiny1616-MNR @ 10 MHz internal
 *
 * Purpose:
 *   Simulates a buggy / frozen Pattern A firmware (UART completely dead, CPU trapped in
 *   an infinite loop with interrupts disabled). Visually lights the amber MCU LED solid ON
 *   while holding PA4 active-LOW so a connected 4-pin PWM fan remains safely silent.
 *   Use `core_u_updi_info` + `core_u_restore_agent_fw` over CH0 UPDI to prove zero-touch
 *   2-second autonomous self-recovery without pressing any physical button.
 */

#define F_CPU 10000000UL

#include <avr/io.h>
#include <avr/interrupt.h>

int main(void) {
    cli();

    CPU_CCP = CCP_IOREG_gc;
    CLKCTRL.MCLKCTRLB = CLKCTRL_PDIV_2X_gc | CLKCTRL_PEN_bm;

    /* Hold PA4 (CN1001 Pin 6) active-LOW so a connected 4-pin PWM fan stays silent */
    PORTA.OUTCLR = PIN4_bm;
    PORTA.DIRSET = PIN4_bm;

    /* Turn amber MCU LED solid ON to visually indicate "HUNG / FROZEN" state */
    PORTB.DIRSET = PIN4_bm;
    PORTB.OUTSET = PIN4_bm;

    /* Intentional infinite hang: USART0 never initialized, CH1 completely unresponsive */
    while (1) {
        __asm__ __volatile__("nop");
    }
}
