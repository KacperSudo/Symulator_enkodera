"""Aplikacja PC na wirtualnej płytce (prototyp wirtualny)."""
import time
import params as P
from app.encoder_link import EncoderLink, VIRTUAL


def test_wirtualna_plytka():
    l = EncoderLink(VIRTUAL)
    assert l.identify()
    word, real = l.configure(rpm=600, ppr=100, reverse=False, nco=True, run=True)
    assert abs(real - 600) < 0.01
    time.sleep(0.2)
    p = l.position()                       # 600 obr/min * 100 * 4 / 60 = 4000 kroków/s
    assert 600 < p < 1200
    l.configure(rpm=600, ppr=100, reverse=True, nco=False, run=True)
    l.clear_position(P.CTRL_EN | P.CTRL_DIR)
    time.sleep(0.1)
    assert l.position() < 0
