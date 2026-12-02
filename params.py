"""Wspólne stałe: używa ich model, układ (MyHDL), aplikacja PC i testy."""
CLK_HZ = 27_000_000          # zegar Tang Nano 9K (kwarc 27 MHz, bez PLL)
BAUD = 115_200

# Ramka: SYNC, CMD, ADDR, D0, D1, D2, D3, CHK   (D0 = najmłodszy bajt)
# CHK = XOR bajtów 1..6 (zapytanie) / XOR bajtów 1..5 (odpowiedź, bajt 6 = CHK)
REQ_SYNC = 0xA5
RSP_SYNC = 0x5A
CMD_WRITE = ord("W")
CMD_READ = ord("R")

# Rejestry
REG_CTRL = 0x00   # bit0 = włączony, bit1 = kierunek (1 = wstecz, B wyprzedza A),
                  # bit2 = tryb (0 = wariant 0: dzielnik, 1 = NCO), bit3 = zeruj pozycję (impuls)
REG_FREQ = 0x01   # wariant 0: dzielnik N (krok co N taktów); NCO: przyrost fazy (krok = f_clk*FREQ/2^32)
REG_PPR = 0x02    # impulsy (linie) na obrót, 24 bity; 0 = brak sygnału Z
REG_POS = 0x03    # pozycja w krokach kwadratury (x4), ze znakiem, tylko odczyt
REG_ID = 0x04     # stała 'ENC1', tylko odczyt
DEVICE_ID = 0x454E4331

CTRL_EN, CTRL_DIR, CTRL_MODE, CTRL_CLR = 1, 2, 4, 8
