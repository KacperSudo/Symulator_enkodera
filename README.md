Projekt realizuje sprzętowy generator sygnałów kwadraturowych A, B, Z w układzie FPGA (Tang Nano 9K) sterowany z komputera przez interfejs UART (USB) za pomocą aplikacji w Pythonie
## Struktura projektu
* **`hdl/`** – opis układu w MyHDL (generator sygnałów, UART, mapa rejestrów)
* **`model/`** – model referencyjny w Pythonie
* **`app/`** – aplikacja okienkowa oraz obsługa komunikacji z płytką (i tryb symulacji)
* **`tests/`** – testy automatyczne w `pytest` oraz weryfikacja wygenerowanego kodu Verilog
* **`board/`** – przypisanie pinów i ograniczenia czasowe dla Tang Nano 9K
* **`tools/`** – skrypty pomocnicze do pomiarów dokładności częstotliwości
* **`out/`** – wygenerowany kod Verilog oraz wyniki symulacji