"""Połączenie z symulatorem enkodera: prawdziwa płytka (port szeregowy) albo wirtualna płytka."""
import time
import params as P
from app.protocol import make_request, parse_response, make_response
from model.enc_model import EncoderModel, edge_rate, freq_word, actual_rate

VIRTUAL = "WIRTUALNA PŁYTKA"


class SerialTransport:
    def __init__(self, port, baud=P.BAUD):
        import serial                      # pip install pyserial
        self.s = serial.Serial(port, baud, timeout=0.3)

    def transact(self, frame):
        self.s.reset_input_buffer()
        self.s.write(frame)
        return self.s.read(7)

    def close(self):
        self.s.close()


class VirtualTransport:
    """Prototyp wirtualny: rejestry i model w Pythonie, czas liczony z zegara PC."""
    def __init__(self, clk_hz=P.CLK_HZ):
        self.clk_hz = clk_hz
        self.m = EncoderModel()
        self.ctrl = 0
        self.t = time.monotonic()
        self.frac = 0.0

    def _advance(self):
        now = time.monotonic()
        dt, self.t = now - self.t, now
        if self.m.enable:
            steps = actual_rate(self.m.freq, self.m.mode, self.clk_hz) * dt + self.frac
            n = int(steps)
            self.frac = steps - n
            self.m.pos += -n if self.m.direction else n

    def transact(self, frame):
        if len(frame) != 8 or frame[0] != P.REQ_SYNC:
            return b""
        chk = 0
        for x in frame[1:7]:
            chk ^= x
        if chk != frame[7]:
            return b""
        self._advance()
        cmd, addr, val = frame[1], frame[2], int.from_bytes(frame[3:7], "little")
        m = self.m
        if cmd == P.CMD_WRITE:
            if addr == P.REG_CTRL:
                self.ctrl = val & 7
                m.enable, m.direction, m.mode = bool(val & 1), (val >> 1) & 1, (val >> 2) & 1
                if val & P.CTRL_CLR:
                    m.pos, self.frac = 0, 0.0
            elif addr == P.REG_FREQ:
                m.freq = val
            elif addr == P.REG_PPR:
                m.ppr = val & 0xFFFFFF
        regs = {P.REG_CTRL: self.ctrl, P.REG_FREQ: m.freq, P.REG_PPR: m.ppr,
                P.REG_POS: m.pos & 0xFFFFFFFF, P.REG_ID: P.DEVICE_ID}
        return make_response(addr, regs.get(addr, 0))

    def close(self):
        pass


class EncoderLink:
    def __init__(self, port):
        self.t = VirtualTransport() if port == VIRTUAL else SerialTransport(port)
        self.clk_hz = P.CLK_HZ

    def close(self):
        self.t.close()

    def _xfer(self, cmd, reg, val=0, retries=2):
        for i in range(retries + 1):
            try:
                addr, v = parse_response(self.t.transact(make_request(cmd, reg, val)))
                if addr == reg:
                    return v
            except ValueError:
                if i == retries:
                    raise
        raise ValueError("brak odpowiedzi")

    def write(self, reg, val):
        return self._xfer(P.CMD_WRITE, reg, val)

    def read(self, reg):
        return self._xfer(P.CMD_READ, reg)

    def identify(self):
        return self.read(P.REG_ID) == P.DEVICE_ID

    def position(self):
        v = self.read(P.REG_POS)
        return v - (1 << 32) if v & 0x80000000 else v

    def configure(self, rpm, ppr, reverse, nco, run):
        """Ustawia ruch; zwraca (słowo FREQ, rzeczywiste obroty/min)."""
        mode = 1 if nco else 0
        word = freq_word(edge_rate(rpm, ppr), mode, self.clk_hz) if ppr else 0
        self.write(P.REG_PPR, ppr)
        self.write(P.REG_FREQ, word)
        ctrl = (P.CTRL_EN if run else 0) | (P.CTRL_DIR if reverse else 0) | (P.CTRL_MODE if nco else 0)
        self.write(P.REG_CTRL, ctrl)
        real_rpm = actual_rate(word, mode, self.clk_hz) * 60 / (4 * ppr) if ppr else 0.0
        return word, real_rpm

    def clear_position(self, keep_ctrl):
        self.write(P.REG_CTRL, keep_ctrl | P.CTRL_CLR)
