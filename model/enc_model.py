"""Model referencyjny generatora enkodera, dokładny co do taktu i bitu.

Odwzorowuje rejestry układu dokładnie tak jak HDL:
  zbocze k:   licznik/akumulator -> rejestr `tick`
  zbocze k+1: jeśli tick -> nowy stan kwadratury (A, B), pozycja, licznik obrotu, Z
Używany w testach (porównanie bit w bit) i w wirtualnej płytce aplikacji.
"""
from dataclasses import dataclass

MASK32 = (1 << 32) - 1


@dataclass
class EncoderModel:
    enable: bool = False
    direction: int = 0      # 0 = naprzód (A wyprzedza B)
    mode: int = 0           # 0 = dzielnik, 1 = NCO
    freq: int = 0
    ppr: int = 0
    # stan (rejestry)
    acc: int = 0
    cnt: int = 0
    tick: int = 0
    q: int = 0
    a: int = 0
    b: int = 0
    z: int = 0
    pos: int = 0
    rev: int = 0
    pos_clr: int = 0
    revmax_r: int = 0       # rejestr 4*PPR-1 (w układzie liczony z opóźnieniem 1 taktu)

    @staticmethod
    def ab_of(q):
        return int(q in (1, 2)), int(q in (2, 3))

    def revmax(self):
        return 4 * self.ppr - 1 if self.ppr else 0

    def clock(self):
        """Jedno zbocze zegara: oblicza nowe wartości ze starych (jak w logice synchronicznej)."""
        # --- generator kroków ---
        n_tick, n_acc, n_cnt = 0, self.acc, self.cnt
        if not self.enable:
            n_acc, n_cnt = 0, 0
        elif self.mode == 1:
            s = self.acc + self.freq
            n_tick, n_acc = s >> 32, s & MASK32
        else:
            if self.freq == 0:
                n_cnt = 0
            elif self.cnt >= self.freq - 1:
                n_tick, n_cnt = 1, 0
            else:
                n_cnt = self.cnt + 1
        # --- kwadratura / pozycja (na podstawie STAREGO tick) ---
        n_q, n_pos, n_rev, n_z = self.q, self.pos, self.rev, self.z
        rm = self.revmax_r
        if self.pos_clr:
            n_q, n_pos, n_rev = 0, 0, 0
            n_z = int(self.ppr != 0)
        elif self.tick:
            if self.direction == 0:
                n_q = (self.q + 1) & 3
                n_pos = self.pos + 1
                n_rev = 0 if self.rev >= rm else self.rev + 1
            else:
                n_q = (self.q - 1) & 3
                n_pos = self.pos - 1
                n_rev = rm if self.rev == 0 else self.rev - 1
            n_z = int(n_rev == 0 and self.ppr != 0)
        n_pos = ((n_pos + (1 << 31)) & MASK32) - (1 << 31)
        self.tick, self.acc, self.cnt = n_tick, n_acc, n_cnt
        self.revmax_r = self.revmax()
        self.q, self.pos, self.rev, self.z = n_q, n_pos, n_rev, n_z
        self.a, self.b = self.ab_of(n_q)


# ---------- przeliczenia prędkości (używa aplikacja i narzędzie pomiarowe) ----------
def edge_rate(rpm, ppr):
    """Liczba kroków kwadratury na sekundę (4 kroki na impuls)."""
    return 4 * ppr * rpm / 60.0


def freq_word(rate, mode, clk_hz):
    """Wartość rejestru FREQ dla zadanej liczby kroków/s."""
    if rate <= 0:
        return 0
    if mode == 1:
        return min(MASK32, round(rate * (1 << 32) / clk_hz))
    return max(1, round(clk_hz / rate))


def actual_rate(word, mode, clk_hz):
    """Średnia liczba kroków/s, którą faktycznie wygeneruje układ."""
    if word == 0:
        return 0.0
    if mode == 1:
        return clk_hz * word / (1 << 32)
    return clk_hz / word
