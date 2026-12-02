"""Konwersja MyHDL -> Verilog dla Tang Nano 9K.  Użycie:  python convert.py   ->  out/top_encoder.v"""
import os
from myhdl import Signal, intbv
from hdl.top import top_encoder

os.makedirs("out", exist_ok=True)
clk = Signal(bool(0))
uart_rx = Signal(bool(1))
uart_tx = Signal(bool(1))
enc_a, enc_b, enc_z, enc_step = (Signal(bool(0)) for _ in range(4))
led = Signal(intbv(0x3F)[6:])

inst = top_encoder(clk, uart_rx, uart_tx, enc_a, enc_b, enc_z, enc_step, led)
inst.convert(hdl="Verilog", path="out", name="top_encoder", initial_values=True)
print("Zapisano out/top_encoder.v")
