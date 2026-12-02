# Pomiary – PPR = 1024, f_clk = 27 MHz

| obr/min | W0: FREQ | W0: błąd % | W0: jitter [takty] | NCO: FREQ | NCO: błąd % | NCO: jitter [takty] |
|---|---|---|---|---|---|---|
| 1 | 395508 | -0.00005 | – | 10859 | -0.00344 | – |
| 10 | 39551 | -0.00055 | – | 108594 | +0.00024 | – |
| 100 | 3955 | +0.00198 | 0 | 1085937 | -0.00004 | 1 |
| 1000 | 396 | -0.12429 | 0 | 10859374 | -0.00000 | 1 |
| 1500 | 264 | -0.12429 | 0 | 16289061 | -0.00000 | 1 |
| 2345 | 169 | -0.20116 | 0 | 25465232 | -0.00000 | 1 |
| 3000 | 132 | -0.12429 | 0 | 32578122 | -0.00000 | 1 |
| 4321 | 92 | -0.50919 | 0 | 46923355 | -0.00000 | 1 |
| 6000 | 66 | -0.12429 | 0 | 65156245 | +0.00000 | 1 |

- Rozdzielczość prędkości NCO: f_clk/2^32 = 0.00629 kroku/s = 9.21e-05 obr/min (stała w całym zakresie).
- Rozdzielczość wariantu 0 pogarsza się z kwadratem prędkości: Δf ≈ f²/f_clk.
- Maks. częstotliwość kroków: 27 MHz (sygnał A do 6.75 MHz).
- Jitter NCO ≤ 1 takt (37 ns) – cena za dokładną średnią prędkość; wariant 0 ma okres stały, ale prędkość tylko z siatki f_clk/N.
- Zasoby (Yosys, synth_gowin): ok. 1100 LUT4 + 380 ALU z 8640 – zmierz też w Gowin EDA.
