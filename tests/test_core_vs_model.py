"""Rdzeń MyHDL a model referencyjny: porównanie bit w bit w każdym takcie."""
import random
import pytest
from myhdl import block, instance, Signal, ResetSignal, intbv, delay, StopSimulation
from hdl.encoder_core import encoder_core
from model.enc_model import EncoderModel


def run_compare(program, cycles_per_step):
    """program: lista ustawień (enable, direction, mode, freq, ppr, pos_clr) zmienianych co `cycles_per_step` taktów."""
    clk = Signal(bool(0))
    rst = ResetSignal(0, active=1, isasync=False)
    en, dr, md, clr = (Signal(bool(0)) for _ in range(4))
    freq = Signal(intbv(0)[32:])
    ppr = Signal(intbv(0)[24:])
    a, b, z, step = (Signal(bool(0)) for _ in range(4))
    pos = Signal(intbv(0, min=-2**31, max=2**31))
    m = EncoderModel()
    errors = []
    stats = {"steps": 0}

    @block
    def bench():
        dut = encoder_core(clk, rst, en, dr, md, freq, ppr, clr, a, b, z, pos, step)

        @instance
        def stim():
            cyc = 0
            for (e, d, mo, f, p, c) in program:
                for k in range(cycles_per_step):
                    # wejścia zmieniane przed zboczem (jak z rejestrów konfiguracji)
                    cc = c and k == 0
                    en.next, dr.next, md.next, freq.next, ppr.next, clr.next = e, d, mo, f, p, cc
                    yield delay(1)
                    m.enable, m.direction, m.mode, m.freq, m.ppr, m.pos_clr = e, d, mo, f, p, int(cc)
                    clk.next = 1
                    yield delay(1)
                    m.clock()
                    got = (int(step), int(a), int(b), int(z), int(pos))
                    exp = (m.tick, m.a, m.b, m.z, m.pos)
                    stats["steps"] += m.tick
                    if got != exp and len(errors) < 5:
                        errors.append((cyc, got, exp))
                    clk.next = 0
                    yield delay(1)
                    cyc += 1
            raise StopSimulation
        return dut, stim

    inst = bench()
    inst.run_sim(quiet=True)
    return errors, stats["steps"]


def test_wariant0_dzielnik():
    prog = [(1, 0, 0, 5, 3, 0), (1, 1, 0, 7, 3, 0), (1, 0, 0, 1, 1, 0), (0, 0, 0, 1, 1, 0), (1, 0, 0, 3, 2, 1)]
    err, n = run_compare(prog, 300)
    assert not err, err
    assert n > 100


def test_nco():
    prog = [(1, 0, 1, int(0.137 * 2**32), 5, 0), (1, 1, 1, int(0.5 * 2**32), 5, 0),
            (1, 0, 1, 2**32 - 1, 2, 0), (1, 0, 1, 12345, 2, 1)]
    err, n = run_compare(prog, 400)
    assert not err, err
    assert n > 300


def test_losowe_zmiany_ustawien():
    random.seed(1)
    prog = []
    for _ in range(300):
        mo = random.randint(0, 1)
        f = random.randint(1, 2**32 - 1) if mo else random.randint(0, 9)
        prog.append((random.random() > 0.1, random.randint(0, 1), mo, f,
                     random.randint(0, 4), random.random() < 0.15))
    err, _ = run_compare(prog, 80)
    assert not err, err
