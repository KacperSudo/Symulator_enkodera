"""Rejestry i protokół ramek UART (MyHDL).

Zapytanie (8 B): A5, CMD('W'/'R'), ADDR, D0, D1, D2, D3, CHK=XOR(bajty 1..6)
Odpowiedź (7 B): 5A, ADDR, D0, D1, D2, D3, CHK=XOR(bajty 1..5)  – wartość rejestru po operacji.
Ramka z błędną sumą jest odrzucana; przerwa > ~40 ms w środku ramki zeruje odbiór.
"""
from myhdl import block, always_seq, Signal, intbv, concat
import params as P


@block
def regs(clk, rst, rx_data, rx_valid, tx_data, tx_start, tx_busy,
         enable, direction, mode, freq, ppr, pos_clr, pos, timeout_bits=20):
    idx = Signal(intbv(0)[3:])          # numer odbieranego bajtu ramki
    cmd = Signal(intbv(0)[8:])
    addr = Signal(intbv(0)[8:])
    dat = Signal(intbv(0)[32:])
    chk = Signal(intbv(0)[8:])
    tmo = Signal(intbv(0)[timeout_bits:])
    exe = Signal(bool(0))
    ctrl = Signal(intbv(0)[3:])
    freq_r = Signal(intbv(0)[32:])
    ppr_r = Signal(intbv(0)[24:])
    rsp = Signal(intbv(0)[32:])
    rsp_addr = Signal(intbv(0)[8:])
    rsp_chk = Signal(intbv(0)[8:])
    tx_i = Signal(intbv(0)[3:])
    tx_act = Signal(bool(0))
    TMO_MAX = 2**timeout_bits - 1

    @always_seq(clk.posedge, reset=rst)
    def rx_frame():
        exe.next = 0
        if rx_valid:
            tmo.next = 0
            if idx == 0:
                if rx_data == P.REQ_SYNC:
                    idx.next = 1
                    chk.next = 0
            else:
                if idx == 7:
                    idx.next = 0
                    if rx_data == chk:
                        exe.next = 1
                else:
                    chk.next = chk ^ rx_data
                    idx.next = idx + 1
                    if idx == 1:
                        cmd.next = rx_data
                    elif idx == 2:
                        addr.next = rx_data
                    else:
                        dat.next = concat(rx_data, dat[32:8])   # od najmłodszego bajtu
        elif idx != 0:
            if tmo == TMO_MAX:
                idx.next = 0
            else:
                tmo.next = tmo + 1

    @always_seq(clk.posedge, reset=rst)
    def regfile():
        val = intbv(0)[32:]
        pos_clr.next = 0
        tx_start.next = 0
        if exe and not tx_act:
            if cmd == P.CMD_WRITE:
                if addr == P.REG_CTRL:
                    ctrl.next = dat[3:0]
                    pos_clr.next = dat[3]
                elif addr == P.REG_FREQ:
                    freq_r.next = dat
                elif addr == P.REG_PPR:
                    ppr_r.next = dat[24:0]
            # wartość do odpowiedzi (po zapisie)
            if addr == P.REG_CTRL:
                if cmd == P.CMD_WRITE:
                    val[:] = dat[3:0]
                else:
                    val[:] = ctrl
            elif addr == P.REG_FREQ:
                if cmd == P.CMD_WRITE:
                    val[:] = dat
                else:
                    val[:] = freq_r
            elif addr == P.REG_PPR:
                if cmd == P.CMD_WRITE:
                    val[:] = dat[24:0]
                else:
                    val[:] = ppr_r
            elif addr == P.REG_POS:
                val[:] = pos[32:0]
            elif addr == P.REG_ID:
                val[:] = P.DEVICE_ID
            else:
                val[:] = 0
            rsp.next = val
            rsp_addr.next = addr
            rsp_chk.next = addr ^ val[8:0] ^ val[16:8] ^ val[24:16] ^ val[32:24]
            tx_act.next = 1
            tx_i.next = 0
        elif tx_act and not tx_busy and not tx_start:
            tx_start.next = 1
            if tx_i == 0:
                tx_data.next = P.RSP_SYNC
            elif tx_i == 1:
                tx_data.next = rsp_addr
            elif tx_i == 2:
                tx_data.next = rsp[8:0]
            elif tx_i == 3:
                tx_data.next = rsp[16:8]
            elif tx_i == 4:
                tx_data.next = rsp[24:16]
            elif tx_i == 5:
                tx_data.next = rsp[32:24]
            else:
                tx_data.next = rsp_chk
            if tx_i == 6:
                tx_act.next = 0
            else:
                tx_i.next = tx_i + 1

    @always_seq(clk.posedge, reset=rst)
    def outs():
        enable.next = ctrl[0]
        direction.next = ctrl[1]
        mode.next = ctrl[2]
        freq.next = freq_r
        ppr.next = ppr_r

    return rx_frame, regfile, outs
