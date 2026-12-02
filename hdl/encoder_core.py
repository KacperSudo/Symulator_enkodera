"""Rdzeń generatora enkodera (MyHDL).

Wariant 0: dzielnik całkowity (krok co FREQ taktów).
Ulepszenie: NCO – 32-bitowy akumulator fazy, krok przy przeniesieniu (f = f_clk * FREQ / 2^32).
Wyjścia A, B, Z są rejestrowane (bez szpilek na pinach).
"""
from myhdl import block, always_seq, always_comb, Signal, intbv


@block
def encoder_core(clk, rst, enable, direction, mode, freq, ppr, pos_clr,
                 a, b, z, pos, step):
    acc = Signal(intbv(0)[32:])
    cnt = Signal(intbv(0)[32:])
    tick = Signal(bool(0))
    q = Signal(intbv(0)[2:])
    rev = Signal(intbv(0)[26:])
    revmax = Signal(intbv(0)[26:])
    posr = Signal(intbv(0, min=-2**31, max=2**31))

    @always_seq(clk.posedge, reset=rst)
    def gen_steps():
        nxt = intbv(0)[33:]
        tick.next = 0
        if not enable:
            acc.next = 0
            cnt.next = 0
        elif mode:
            nxt[:] = acc + freq
            tick.next = nxt[32]
            acc.next = nxt[32:]
        else:
            if freq == 0:
                cnt.next = 0
            elif cnt >= freq - 1:
                tick.next = 1
                cnt.next = 0
            else:
                cnt.next = cnt + 1

    @always_seq(clk.posedge, reset=rst)
    def calc_revmax():
        if ppr == 0:
            revmax.next = 0
        else:
            revmax.next = (ppr << 2) - 1

    @always_seq(clk.posedge, reset=rst)
    def quadrature():
        qn = intbv(0)[2:]
        rn = intbv(0)[26:]
        if pos_clr:
            q.next = 0
            a.next = 0
            b.next = 0
            posr.next = 0
            rev.next = 0
            z.next = ppr != 0
        elif tick:
            if direction == 0:
                if q == 3:
                    qn[:] = 0
                else:
                    qn[:] = q + 1
                if posr == 2**31 - 1:
                    posr.next = -2**31
                else:
                    posr.next = posr + 1
                if rev >= revmax:
                    rn[:] = 0
                else:
                    rn[:] = rev + 1
            else:
                if q == 0:
                    qn[:] = 3
                else:
                    qn[:] = q - 1
                if posr == -2**31:
                    posr.next = 2**31 - 1
                else:
                    posr.next = posr - 1
                if rev == 0:
                    rn[:] = revmax
                else:
                    rn[:] = rev - 1
            q.next = qn
            rev.next = rn
            a.next = (qn == 1) or (qn == 2)
            b.next = (qn == 2) or (qn == 3)
            z.next = (rn == 0) and (ppr != 0)

    @always_comb
    def outs():
        pos.next = posr
        step.next = tick

    return gen_steps, calc_revmax, quadrature, outs
