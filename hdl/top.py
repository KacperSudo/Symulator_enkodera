"""Moduł główny: UART + rejestry + rdzeń enkodera + reset po włączeniu + diody."""
from myhdl import block, always, always_comb, always_seq, Signal, ResetSignal, intbv, concat
import params as P
from hdl.uart import uart_rx, uart_tx
from hdl.regs import regs
from hdl.encoder_core import encoder_core


@block
def top_encoder(clk, uart_rx_i, uart_tx_o, enc_a, enc_b, enc_z, enc_step, led,
                clk_hz=P.CLK_HZ, baud=P.BAUD, timeout_bits=20):
    rst = ResetSignal(1, active=1, isasync=False)
    por = Signal(intbv(0)[8:])

    rx_data = Signal(intbv(0)[8:])
    rx_valid = Signal(bool(0))
    tx_data = Signal(intbv(0)[8:])
    tx_start = Signal(bool(0))
    tx_busy = Signal(bool(0))

    enable = Signal(bool(0))
    direction = Signal(bool(0))
    mode = Signal(bool(0))
    freq = Signal(intbv(0)[32:])
    ppr = Signal(intbv(0)[24:])
    pos_clr = Signal(bool(0))
    pos = Signal(intbv(0, min=-2**31, max=2**31))
    hb = Signal(intbv(0)[25:])

    @always(clk.posedge)
    def power_on_reset():
        if por != 255:
            por.next = por + 1
            rst.next = 1
        else:
            rst.next = 0

    u_rx = uart_rx(clk, rst, uart_rx_i, rx_data, rx_valid, clk_hz, baud)
    u_tx = uart_tx(clk, rst, tx_data, tx_start, tx_busy, uart_tx_o, clk_hz, baud)
    u_regs = regs(clk, rst, rx_data, rx_valid, tx_data, tx_start, tx_busy,
                  enable, direction, mode, freq, ppr, pos_clr, pos, timeout_bits)
    u_core = encoder_core(clk, rst, enable, direction, mode, freq, ppr, pos_clr,
                          enc_a, enc_b, enc_z, pos, enc_step)

    @always_seq(clk.posedge, reset=rst)
    def heartbeat():
        hb.next = hb + 1

    @always_comb
    def leds():
        # diody aktywne zerem: LED1 = włączony, LED2 = A, LED3 = B, LED4 = Z, LED5 = tryb NCO, LED6 = miga
        led.next = ~concat(hb[24], mode, enc_z, enc_b, enc_a, enable)

    return power_on_reset, u_rx, u_tx, u_regs, u_core, heartbeat, leds
