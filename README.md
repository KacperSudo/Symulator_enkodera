Projekt realizuje sprzętowy generator sygnałów kwadraturowych **A, B, Z** w układzie FPGA (Tang Nano 9K) sterowany z komputera przez interfejs **UART (USB)** za pomocą aplikacji w Pythonie[cite: 3].

## Struktura projektu
* **`hdl/`** – opis układu w MyHDL (generator sygnałów, UART, mapa rejestrów)[cite: 3]
* **`model/`** – model referencyjny w Pythonie[cite: 3]
* **`app/`** – aplikacja okienkowa oraz obsługa komunikacji z płytką (i tryb symulacji)[cite: 3]
* **`tests/`** – testy automatyczne w `pytest` oraz weryfikacja wygenerowanego kodu Verilog[cite: 3]
* **`board/`** – przypisanie pinów i ograniczenia czasowe dla Tang Nano 9K[cite: 3]
* **`tools/`** – skrypty pomocnicze do pomiarów dokładności częstotliwości[cite: 3]
* **`out/`** – wygenerowany kod Verilog oraz wyniki symulacji[cite: 3]