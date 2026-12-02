"""Budowa i dekodowanie ramek (ten sam format co w układzie, patrz params.py)."""
import params as P


def make_request(cmd, addr, value=0):
    d = (value & 0xFFFFFFFF).to_bytes(4, "little")
    body = bytes([cmd, addr]) + d
    chk = 0
    for x in body:
        chk ^= x
    return bytes([P.REQ_SYNC]) + body + bytes([chk])


def parse_response(frame):
    """Zwraca (addr, value) albo zgłasza ValueError."""
    if len(frame) != 7 or frame[0] != P.RSP_SYNC:
        raise ValueError(f"zła ramka odpowiedzi: {frame.hex(' ')}")
    chk = 0
    for x in frame[1:6]:
        chk ^= x
    if chk != frame[6]:
        raise ValueError("błędna suma kontrolna odpowiedzi")
    return frame[1], int.from_bytes(frame[2:6], "little")


def make_response(addr, value):
    d = (value & 0xFFFFFFFF).to_bytes(4, "little")
    chk = addr
    for x in d:
        chk ^= x
    return bytes([P.RSP_SYNC, addr]) + d + bytes([chk])
