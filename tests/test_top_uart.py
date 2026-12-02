"""Cały układ (UART + rejestry + rdzeń) sterowany ramkami jak z aplikacji PC."""
from myhdl import block, instance, always, Signal, intbv, delay, StopSimulation
import params as P
from hdl.top import top_encoder
from app.protocol import make_request, parse_response

CLK_HZ, BAUD = 1_000_000, 100_000          # w symulacji: 10 taktów na bit
BIT = CLK_HZ // BAUD * 2                    # okres zegara = 2 jednostki czasu


def run(script):
    clk = Signal(bool(0))
    rx = Signal(bool(1))
    tx = Signal(bool(1))
    a, b, z, step = (Signal(bool(0)) for _ in range(4))
    led = Signal(intbv(0)[6:])
    log = {"rsp": [], "a_rises": 0}

    @block
    def bench():
        dut = top_encoder(clk, rx, tx, a, b, z, step, led, clk_hz=CLK_HZ, baud=BAUD, timeout_bits=10)

        @always(delay(1))
        def clkgen():
            clk.next = not clk

        prev_a = [0]

        @always(clk.posedge)
        def count_a():
            if a and not prev_a[0]:
                log["a_rises"] += 1
            prev_a[0] = int(a)

        def send(data):
            for byte in data:
                for bit in [0] + [(byte >> i) & 1 for i in range(8)] + [1]:
                    rx.next = bit
                    yield delay(BIT)

        def recv(n, timeout_bits=400):
            out = bytearray()
            for _ in range(n):
                waited = 0
                while tx == 1:
                    yield delay(1)
                    waited += 1
                    if waited > timeout_bits * BIT:
                        return bytes(out)
                yield delay(BIT + BIT // 2)
                v = 0
                for i in range(8):
                    v |= int(tx) << i
                    yield delay(BIT)
                out.append(v)
            return bytes(out)

        @instance
        def stim():
            yield delay(600)
            for step_ in script:
                kind = step_[0]
                if kind == "req":
                    yield from send(make_request(*step_[1:]))
                    r = yield from recv(7)
                    log["rsp"].append(r)
                elif kind == "raw":
                    yield from send(step_[1])
                elif kind == "wait":
                    yield delay(step_[1])
            raise StopSimulation
        return dut, clkgen, count_a, stim

    bench().run_sim(quiet=True)
    return log


def test_id_zapis_odczyt_i_ruch():
    W, R = P.CMD_WRITE, P.CMD_READ
    log = run([
        ("req", R, P.REG_ID, 0),
        ("req", W, P.REG_PPR, 4),
        ("req", W, P.REG_FREQ, 3),                       # wariant 0: krok co 3 takty
        ("req", W, P.REG_CTRL, P.CTRL_EN),
        ("wait", 2 * 3000),
        ("req", W, P.REG_CTRL, 0),                       # stop
        ("req", R, P.REG_POS, 0),
        ("req", W, P.REG_CTRL, P.CTRL_CLR),
        ("req", R, P.REG_POS, 0),
    ])
    rs = [parse_response(r) for r in log["rsp"]]
    assert rs[0] == (P.REG_ID, P.DEVICE_ID)
    assert rs[1] == (P.REG_PPR, 4) and rs[2] == (P.REG_FREQ, 3)
    pos = rs[5][1]
    assert pos > 900                                    # ok. 3000 taktów / 3 + czas ramek
    assert abs(log["a_rises"] - pos / 4) <= 1           # 4 kroki na jeden impuls A
    assert rs[7] == (P.REG_POS, 0)


def test_nco_wstecz_pozycja_ujemna():
    W, R = P.CMD_WRITE, P.CMD_READ
    log = run([
        ("req", W, P.REG_FREQ, 2**30),                   # krok co 4 takty
        ("req", W, P.REG_CTRL, P.CTRL_EN | P.CTRL_MODE | P.CTRL_DIR),
        ("wait", 2 * 2000),
        ("req", W, P.REG_CTRL, P.CTRL_MODE),
        ("req", R, P.REG_POS, 0),
    ])
    pos = parse_response(log["rsp"][-1])[1]
    pos = pos - 2**32 if pos >= 2**31 else pos
    assert pos < -400


def test_zla_suma_i_przerwana_ramka_sa_ignorowane():
    W, R = P.CMD_WRITE, P.CMD_READ
    bad = bytearray(make_request(W, P.REG_FREQ, 77)); bad[-1] ^= 0xFF
    log = run([
        ("raw", bytes(bad)),
        ("raw", make_request(W, P.REG_FREQ, 55)[:4]),    # urwana ramka
        ("wait", 2 * 1500),                              # dłużej niż timeout odbioru
        ("req", R, P.REG_FREQ, 0),
    ])
    assert len(log["rsp"]) == 1                          # odpowiedź tylko na poprawne zapytanie
    assert parse_response(log["rsp"][0]) == (P.REG_FREQ, 0)
