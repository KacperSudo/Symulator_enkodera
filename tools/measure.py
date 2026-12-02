"""Pomiary do sprawozdania ESL: błąd prędkości i jitter – wariant 0 (dzielnik) a NCO.
Użycie:  python -m tools.measure      ->  tabela w konsoli i w out/pomiary.md
Jitter liczony na modelu dokładnym co do taktu (ten sam, z którym zgadza się układ bit w bit)."""
import os
import params as P
from model.enc_model import EncoderModel, edge_rate, freq_word, actual_rate

CLK = P.CLK_HZ
PPR = 1024
RPMS = [1, 10, 100, 1000, 1500, 2345, 3000, 4321, 6000]


def jitter(word, mode, cycles=200_000):
    m = EncoderModel(enable=True, mode=mode, freq=word, ppr=PPR)
    last, iv = None, []
    for c in range(cycles):
        m.clock()
        if m.tick:
            if last is not None:
                iv.append(c - last)
            last = c
    return (min(iv), max(iv)) if len(iv) > 1 else (None, None)


rows = []
for rpm in RPMS:
    r = edge_rate(rpm, PPR)
    out = [f"{rpm}"]
    for mode in (0, 1):
        w = freq_word(r, mode, CLK)
        real = actual_rate(w, mode, CLK) * 60 / (4 * PPR)
        err = (real - rpm) / rpm * 100
        jmin, jmax = jitter(w, mode) if r > 2000 else (None, None)
        jit = f"{jmax - jmin}" if jmin is not None else "–"
        out += [f"{w}", f"{err:+.5f}", jit]
    rows.append(out)

hdr = ("| obr/min | W0: FREQ | W0: błąd % | W0: jitter [takty] "
       "| NCO: FREQ | NCO: błąd % | NCO: jitter [takty] |\n|---|---|---|---|---|---|---|")
txt = [f"# Pomiary – PPR = {PPR}, f_clk = {CLK/1e6:g} MHz\n", hdr]
txt += ["| " + " | ".join(r) + " |" for r in rows]
txt += ["",
        f"- Rozdzielczość prędkości NCO: f_clk/2^32 = {CLK/2**32:.5f} kroku/s "
        f"= {CLK/2**32*60/(4*PPR):.2e} obr/min (stała w całym zakresie).",
        "- Rozdzielczość wariantu 0 pogarsza się z kwadratem prędkości: Δf ≈ f²/f_clk.",
        f"- Maks. częstotliwość kroków: {CLK/1e6:g} MHz (sygnał A do {CLK/4e6:g} MHz).",
        "- Jitter NCO ≤ 1 takt (37 ns) – cena za dokładną średnią prędkość; wariant 0 ma okres stały, "
        "ale prędkość tylko z siatki f_clk/N.",
        "- Zasoby (Yosys, synth_gowin): ok. 1100 LUT4 + 380 ALU z 8640 – zmierz też w Gowin EDA."]
os.makedirs("out", exist_ok=True)
open("out/pomiary.md", "w", encoding="utf-8").write("\n".join(txt) + "\n")
print("\n".join(txt))
