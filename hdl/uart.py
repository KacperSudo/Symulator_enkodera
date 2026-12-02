"""UART 8N1 (MyHDL): odbiornik z próbkowaniem w połowie bitu i nadajnik."""
from myhdl import block, always_seq, Signal, intbv, concat


@block
def uart_rx(clk, rst, rx, data, valid, clk_hz, baud):
    DIV = clk_hz // baud
    s1 = Signal(bool(1))
    s2 = Signal(bool(1))
    st = Signal(intbv(0)[2:])
    cnt = Signal(intbv(0, min=0, max=DIV + 1))
    bitn = Signal(intbv(0)[3:])
    sh = Signal(intbv(0)[8:])

    @always_seq(clk.posedge, reset=rst)
    def logic():
        s1.next = rx
        s2.next = s1
        valid.next = 0
        if st == 0:
            if not s2:
                st.next = 1
                cnt.next = DIV // 2
        elif st == 1:
            if cnt == 0:
                if not s2:
                    st.next = 2
                    cnt.next = DIV - 1
                    bitn.next = 0
                else:
                    st.next = 0
            else:
                cnt.next = cnt - 1
        elif st == 2:
            if cnt == 0:
                sh.next = concat(s2, sh[8:1])
                cnt.next = DIV - 1
                if bitn == 7:
                    st.next = 3
                else:
                    bitn.next = bitn + 1
            else:
                cnt.next = cnt - 1
        else:
            if cnt == 0:
                st.next = 0
                if s2:
                    data.next = sh
                    valid.next = 1
            else:
                cnt.next = cnt - 1

    return logic


@block
def uart_tx(clk, rst, data, start, busy, tx, clk_hz, baud):
    DIV = clk_hz // baud
    sh = Signal(intbv(0x3FF)[10:])
    n = Signal(intbv(0)[4:])
    cnt = Signal(intbv(0, min=0, max=DIV + 1))

    @always_seq(clk.posedge, reset=rst)
    def logic():
        if n == 0:
            busy.next = 0
            tx.next = 1
            if start:
                sh.next = concat(True, data, False)
                n.next = 11
                cnt.next = 0
                busy.next = 1
        elif cnt == 0:
            if n != 1:
                tx.next = sh[0]
                sh.next = concat(True, sh[10:1])
                cnt.next = DIV - 1
            n.next = n - 1
        else:
            cnt.next = cnt - 1

    return logic
